import math, random, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import build as B
from build import W, H, FPS, ease, lerp, camera, dark, sc, puffs, chip_time, subtitles, sprite_on

P = "/home/claude/parts/"
Lp = lambda n: Image.open(P + n + ".png").convert("RGBA")

# ---------- voice envelope for lip sync ----------
w = wave.open("/home/claude/aud/voice16_v5.wav")
a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
hop = 16000 // FPS
rms = np.array([np.sqrt((a[i:i + hop] ** 2).mean()) for i in range(0, len(a) - hop, hop)])
rms = rms / np.percentile(rms, 95)
def mouth_level(t):
    i = int((t - B.OFFSET) * FPS)
    if i < 0 or i >= len(rms): return 0
    v = rms[i]
    return 2 if v > 0.55 else (1 if v > 0.2 else 0)

def word_end(si, k):
    idx = [i for i, d in enumerate(B.disp) if d[0] == si]
    return B.en[idx[k]]
TALK0, TALK1 = B.sent_start[6], B.sent_end[6]
WALK0 = word_end(6, 2) + 0.05          # after «обход»
WALK1 = B.sent_start[7] - 0.1

# ---------- assets ----------
BG_INT = Lp("int_nocat")
BG_NIGHT = B.make_night(BG_INT)
S_D = 0.95
DP = {n: sc(Lp(n), S_D) for n in ["ded_legL", "ded_legR", "ded_armL", "ded_armR", "ded_up_m0", "ded_up_m1", "ded_up_m2", "ded_up_blink"]}
PIV = {"legL": (173, 480), "legR": (227, 480), "armL": (101, 292), "armR": (299, 292)}
PIV = {k: (x * 2 * S_D, y * 2 * S_D) for k, (x, y) in PIV.items()}
BOY = {n: sc(Lp(n), 0.88) for n in ["boy", "boy_blink"]}
BOYC = {n: ImageEnhance.Brightness(sc(Lp(n), 0.9)).enhance(0.72) for n in ["boyc", "boyc_blink"]}
CAT = {n: Lp(n) for n in ["cat_body", "cat_head", "cat_tail"]}   # 240x140, placed at (40,452)
MONP = []
for j in range(3):
    B.MON = Lp(f"mon_j{j}")
    MONP.append(B.make_monster_plate())

def blink(t, period=3.3, ph=0.0):
    return ((t + ph) % period) < 0.13

def grandpa(t, walk=0.0, mouth=0):
    """walk: 0 idle, >0 walking phase in radians"""
    cw, ch = DP["ded_up_m0"].size
    f = Image.new("RGBA", (cw, ch + 40), (0, 0, 0, 0))
    sw = math.sin(walk) if walk else 0
    bob = -abs(math.sin(walk)) * 14 if walk else math.sin(t * 1.6) * 3
    def part(name, piv, ang):
        im = DP[name]
        if ang:
            im = im.rotate(ang, resample=Image.BICUBIC, center=PIV[piv])
        f.alpha_composite(im, (0, int(20 + bob * (0.3 if "leg" in name else 1))))
    part("ded_legL", "legL", 22 * sw); part("ded_legR", "legR", -22 * sw)
    part("ded_armL", "armL", -16 * sw + (0 if walk else math.sin(t * 1.6) * 1.5))
    part("ded_armR", "armR", 16 * sw - (0 if walk else math.sin(t * 1.6) * 1.5))
    up = "ded_up_blink" if (blink(t, 3.7, 0.4) and not walk) else f"ded_up_m{mouth}"
    f.alpha_composite(DP[up], (0, int(20 + bob)))
    return f

# ---------- fire ----------
rng = np.random.default_rng(5)
PH = rng.uniform(0, 100, (12, 3))
def nz(x, k, j=0):
    p = PH[k % 12]
    return (math.sin(x * 1.7 + p[0]) + 0.6 * math.sin(x * 3.1 + p[1]) + 0.35 * math.sin(x * 7.3 + p[2])) / 1.95

FX0, FX1, FBASE = 58, 224, 1098      # fire mouth in 2x bg coords
def draw_fire(img, t, intensity=1.0):
    fw, fh = 230, 220
    L = Image.new("RGBA", (fw, fh), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rectangle((0, 0, fw, fh), fill=(20, 12, 10, 255))
    base = fh - 22
    layers = [((150, 30, 10), 1.0), ((235, 90, 20), 0.8), ((255, 170, 40), 0.58), ((255, 235, 150), 0.33)]
    for col, sh in layers:
        for k in range(9):
            cxk = 22 + k * (fw - 44) / 8 + nz(t * 2.2, k) * 6
            hh = (70 + 70 * (0.5 + 0.5 * nz(t * 3.1 + k * 0.7, k + 3))) * sh * intensity * (0.75 + 0.25 * math.sin(k * 1.3) ** 2)
            ww = 26 * (0.6 + sh * 0.6)
            sway = nz(t * 4.0 + k, k + 6) * 12 * sh
            pts = []
            for i in range(9):
                u = i / 8
                pts.append((cxk - ww * (1 - u) ** 0.8 + sway * u * u, base - hh * u))
            for i in range(8, -1, -1):
                u = i / 8
                pts.append((cxk + ww * (1 - u) ** 0.8 + sway * u * u, base - hh * u))
            d.polygon(pts, fill=col + (255,))
    L = L.filter(ImageFilter.GaussianBlur(2.2))
    d = ImageDraw.Draw(L)
    # logs + embers
    d.rounded_rectangle((20, base - 4, 120, base + 18), radius=9, fill=(70, 38, 22), outline=(43, 36, 32), width=3)
    d.rounded_rectangle((100, base - 10, 210, base + 12), radius=9, fill=(84, 46, 26), outline=(43, 36, 32), width=3)
    for k in range(10):
        x = 30 + k * 17; gl = int(150 + 100 * (0.5 + 0.5 * nz(t * 5 + k, k)))
        d.ellipse((x - 4, base + 2, x + 4, base + 8), fill=(255, gl // 2, 20, 255))
    # sparks
    for k in range(7):
        ph = (t * 0.7 + k / 7) % 1
        x = 40 + (k * 37) % 150 + nz(t + k, k) * 10; y = base - 30 - ph * 160
        if y > 5: d.ellipse((x - 2.5, y - 2.5, x + 2.5, y + 2.5), fill=(255, 220, 120, int(255 * (1 - ph))))
    # clip to arch shape of stove mouth
    M = Image.new("L", (fw, fh), 0); md = ImageDraw.Draw(M)
    ox, oy = FX0 - 14, FBASE - base - 4
    # opening in bg: x 44..236, top arch ~892..952, bottom ~1124
    md.rectangle((44 - ox, 952 - oy, 236 - ox, 1120 - oy), fill=255)
    md.chord((44 - ox, 892 - oy, 236 - ox, 1012 - oy), 180, 360, fill=255)
    img.paste(L, (ox, oy), M)

GLOW = Image.new("L", (900, 900), 0)
ImageDraw.Draw(GLOW).ellipse((0, 0, 900, 900), fill=255)
GLOW = GLOW.filter(ImageFilter.GaussianBlur(160))
def room_glow(img, t, strength=1.0):
    fl = 0.75 + 0.25 * nz(t * 6, 1) * nz(t * 2.3, 2)
    a = GLOW.point(lambda v: int(v * 0.32 * fl * strength))
    lay = Image.new("RGBA", GLOW.size, (255, 140, 50, 0)); lay.putalpha(a)
    img.alpha_composite(lay, (140 - 450, 1040 - 450))

def embers(img, t):
    d = ImageDraw.Draw(img)
    for k in range(14):
        x = 70 + k * 10; gl = 0.5 + 0.5 * nz(t * 1.5 + k, k)
        d.ellipse((x - 4, 1094 - 3, x + 4, 1094 + 3), fill=(int(140 + 100 * gl), int(40 + 30 * gl), 20, 255))

# ---------- cat ----------
def draw_cat(img, t, z=True):
    ox, oy = 40, 452
    br = math.sin(t * 2.0)
    body = CAT["cat_body"]
    bs = body.resize((body.width, int(body.height * (1 + 0.05 * br))), Image.BICUBIC)
    tail = CAT["cat_tail"].rotate(6 * math.sin(t * 0.9) if (t % 7) < 2.5 else 0, resample=Image.BICUBIC, center=(76, 96))
    img.alpha_composite(tail, (ox, oy))
    img.alpha_composite(bs, (ox, oy + body.height - bs.height))
    img.alpha_composite(CAT["cat_head"], (ox, oy + int(-2 * br)))
    if z:
        d = ImageDraw.Draw(img)
        for k in range(3):
            ph = (t * 0.35 + k / 3) % 1
            fs = int(18 + ph * 22)
            f = B.font(fs, "ExtraBold")
            d.text((ox + 150 + ph * 50 + math.sin(t * 2 + k) * 6, oy + 30 - ph * 110), "z", font=f,
                   fill=(255, 255, 255, int(230 * (1 - ph))), stroke_width=2, stroke_fill=(43, 36, 32, int(200 * (1 - ph))))

def int_plate(t, night=False):
    b = (BG_NIGHT if night else BG_INT).copy()
    if night: embers(b, t)
    else: draw_fire(b, t)
    draw_cat(b, t)
    return b

def boy_on(b, t, calm=False, x=300, y=None, extra_y=0, jitter=0):
    sp = BOYC if calm else BOY
    key = ("boyc" if calm else "boy") + ("_blink" if blink(t, 3.1) else "")
    im = sp[key]
    if y is None: y = 1760 - 1300 * (0.9 if calm else 0.88) + 40
    jx = math.sin(t * 70) * jitter
    b.alpha_composite(im, (int(x + jx), int(y + extra_y + math.sin(t * 1.4) * 3)))


# ---------- rules on paper ----------
from PIL import ImageFont
HAND = ImageFont.truetype("/home/claude/fonts/Caveat.ttf", 100)
try: HAND.set_variation_by_name("Bold")
except Exception: pass
INK = (36, 52, 140)

def sent_idx(si, skip=0):
    return [i for i, d in enumerate(B.disp) if d[0] == si][skip:]

PAPER_RULES = {
    "rule1": {"num": 1, "words": sent_idx(11, 2) + sent_idx(12), "under": sent_idx(11, 2)[2:5], "breaks": [2, 5, 8]},
    "rule2": {"num": 2, "words": sent_idx(22, 2) + sent_idx(23) + sent_idx(24), "under": sent_idx(24), "breaks": [4, 8]},
}

def make_paper(w=1000, h=800):
    p = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(p)
    # torn-ish edges
    pts = [(10, 14)]
    rr = random.Random(4)
    for x in range(40, w, 40): pts.append((x, 8 + rr.uniform(-6, 6)))
    pts += [(w - 12, 18), (w - 6, h - 16)]
    for x in range(w - 40, 0, -40): pts.append((x, h - 8 + rr.uniform(-7, 7)))
    pts.append((14, h - 12))
    d.polygon([(x + 10, y + 14) for x, y in pts], fill=(0, 0, 0, 90))
    d.polygon(pts, fill=(236, 222, 186, 255), outline=(43, 36, 32, 255))
    for k in range(5):
        y = 146 + k * 134; d.line((40, y, w - 40, y), fill=(150, 170, 200, 255), width=2)
    d.line((96, 20, 96, h - 20), fill=(210, 110, 110, 255), width=2)
    st_ = Image.new("RGBA", (w, h), (0, 0, 0, 0)); sd = ImageDraw.Draw(st_)
    for _ in range(5):
        x, y, r = rr.uniform(80, w - 80), rr.uniform(80, h - 80), rr.uniform(30, 70)
        sd.ellipse((x - r, y - r, x + r, y + r), fill=(200, 175, 120, 28))
    st_ = st_.filter(ImageFilter.GaussianBlur(10))
    pm = Image.new("L", (w, h), 0); ImageDraw.Draw(pm).polygon(pts, fill=255)
    st_.putalpha(Image.composite(st_.getchannel("A"), Image.new("L", (w, h), 0), pm))
    p.alpha_composite(st_)
    # tape
    for (tx, ty, a) in ((90, 0, -14), (w - 170, 0, 12)):
        tp = Image.new("RGBA", (150, 50), (240, 235, 200, 170))
        tp = tp.rotate(a, expand=True, resample=Image.BICUBIC)
        p.alpha_composite(tp, (int(tx), int(ty)))
    return p
PAPER = make_paper()

def layout(rule):
    cfg = PAPER_RULES[rule]
    d = ImageDraw.Draw(PAPER.copy())
    boxes = []
    x, y = 120, 42
    for k, di in enumerate(cfg["words"]):
        if k in cfg["breaks"]: x, y = 120, y + 134
        wtxt = B.disp[di][1]
        if k == 0: wtxt = wtxt[0].upper() + wtxt[1:]
        tw = d.textlength(wtxt, font=HAND)
        if x + tw > 960: x, y = 120, y + 134
        boxes.append((di, wtxt, x, y, tw))
        x += tw + d.textlength(" ", font=HAND)
    ink = Image.new("RGBA", PAPER.size, (0, 0, 0, 0)); idr = ImageDraw.Draw(ink)
    for di, wtxt, x, y, tw in boxes:
        idr.text((x, y), wtxt, font=HAND, fill=INK + (255,))
    return boxes, ink
LAYOUT = {r: layout(r) for r in PAPER_RULES}

RAYS = Image.new("RGBA", (2400, 2400), (0, 0, 0, 0))
_rd = ImageDraw.Draw(RAYS)
for i in range(24):
    a0, a1 = math.radians(i * 15), math.radians(i * 15 + 7)
    _rd.polygon([(1200, 1200), (1200 + 1700 * math.cos(a0), 1200 + 1700 * math.sin(a0)), (1200 + 1700 * math.cos(a1), 1200 + 1700 * math.sin(a1))], fill=(0, 0, 0, 60))
RBG = Image.new("RGBA", (W, H), (0, 0, 0, 255))
_g = Image.new("L", (W, H), 0); ImageDraw.Draw(_g).ellipse((-300, -200, 1380, 1300), fill=255)
_g = _g.filter(ImageFilter.GaussianBlur(220))
RBG = Image.composite(Image.new("RGBA", (W, H), (128, 38, 40, 255)), Image.new("RGBA", (W, H), (26, 10, 12, 255)), _g)

def paper_scene(rule, t, lt):
    cfg = PAPER_RULES[rule]; boxes, ink = LAYOUT[rule]
    f = RBG.copy()
    rays = RAYS.rotate(t * 6, resample=Image.BILINEAR, center=(1200, 1200))
    f.alpha_composite(rays, (W // 2 - 1200, 330 - 1200))
    gl = Image.new("L", (600, 600), 0); ImageDraw.Draw(gl).ellipse((120, 120, 480, 480), fill=int(120 + 40 * math.sin(t * 3)))
    gl = gl.filter(ImageFilter.GaussianBlur(90))
    lay = Image.new("RGBA", (600, 600), (255, 190, 90, 0)); lay.putalpha(gl); f.alpha_composite(lay, (W // 2 - 300, 330 - 300))
    d = ImageDraw.Draw(f)
    q = ease(lt / 0.3)
    ft = B.font(46, "Black"); tw = d.textlength("ПРАВИЛО", font=ft)
    d.text((W / 2 - tw / 2, 170), "ПРАВИЛО", font=ft, fill=(255, 255, 255, int(255 * q)))
    r = 74 * (0.6 + 0.4 * q) * (1 + 0.04 * math.sin(t * 4))
    d.ellipse((W / 2 - r, 330 - r, W / 2 + r, 330 + r), fill=(214, 34, 40), outline=(255, 255, 255), width=8)
    fn = B.font(int(96 * (0.6 + 0.4 * q)), "Black"); n = str(cfg["num"]); nw = d.textlength(n, font=fn)
    d.text((W / 2 - nw / 2, 330 - 62 * (0.6 + 0.4 * q)), n, font=fn, fill=(255, 255, 255))
    # ink reveal
    M = Image.new("L", PAPER.size, 0); md = ImageDraw.Draw(M)
    for di, wtxt, x, y, tw in boxes:
        a0, a1 = B.st[di] - 0.05, B.en[di]
        fr = 0 if t < a0 else (1 if t >= a1 else (t - a0) / max(a1 - a0, 0.05))
        if fr > 0: md.rectangle((x - 6, y - 10, x + tw * fr + 4, y + 132), fill=255)
    pp = PAPER.copy()
    pp.paste(ink, (0, 0), Image.composite(ink.getchannel("A"), Image.new("L", PAPER.size, 0), M))
    # red underline for key phrase once spoken
    ud = ImageDraw.Draw(pp)
    und = [b for b in boxes if b[0] in cfg["under"]]
    if und and t > B.en[und[-1][0]]:
        k = ease((t - B.en[und[-1][0]]) / 0.4)
        rows = {}
        for di, wtxt, x, y, tw in und: rows.setdefault(y, []).append((x, x + tw))
        for y, segs in rows.items():
            x0 = min(s[0] for s in segs); x1 = max(s[1] for s in segs)
            ud.line((x0, y + 114, x0 + (x1 - x0) * k, y + 110), fill=(206, 34, 40), width=7)
    ent = ease(lt / 0.45)
    pr = pp.rotate(-2.0 + (1 - ent) * 8, expand=True, resample=Image.BICUBIC)
    f.alpha_composite(pr, (int(W / 2 - pr.width / 2), int(470 + (1 - ent) * 900)))
    return f

# ---------- rule scene like reference ----------
HAND2 = ImageFont.truetype("/home/claude/fonts/Caveat.ttf", 74)
try: HAND2.set_variation_by_name("Bold")
except Exception: pass
INK2 = (72, 52, 150)
RULE_CFG = {
    "rule1": {"num": 1, "words": sent_idx(11, 2) + sent_idx(12), "under": sent_idx(11, 2)[2:5], "second": sent_idx(12)[0], "br": 5},
    "rule2": {"num": 2, "words": sent_idx(22, 2) + sent_idx(23) + sent_idx(24), "under": sent_idx(24), "second": sent_idx(23)[0], "br": 4},
}

def log_prop(w=150):
    Lg = Image.new("RGBA", (190, 70), (0, 0, 0, 0)); d = ImageDraw.Draw(Lg)
    d.rounded_rectangle((10, 12, 170, 58), radius=22, fill=(150, 98, 60), outline=(43, 36, 32), width=5)
    for i in range(4): d.line((30 + i * 30, 22, 60 + i * 30, 26), fill=(110, 70, 40), width=3)
    d.ellipse((140, 10, 186, 60), fill=(212, 160, 110), outline=(43, 36, 32), width=5)
    return Lg.rotate(28, expand=True, resample=Image.BICUBIC)

def mk_illus(kind):
    t = 5.0
    if kind == "r1bad":
        b = BG_INT.copy(); draw_fire(b, t); b.alpha_composite(BOY["boy"], (300, 616)); b.alpha_composite(log_prop(), (560, 1010))
    elif kind == "r1good":
        b = BG_NIGHT.copy(); embers(b, t); b.alpha_composite(BOYC["boyc"], (300, 610)); b.alpha_composite(B.BLANK, (480, 1095))
    elif kind == "r2bad":
        b = BG_NIGHT.copy(); embers(b, t); b.alpha_composite(BOY["boy"], (300, 616))
        r = sc(B.RADIO, 0.42); b.alpha_composite(r, (610, 800))
        dd = ImageDraw.Draw(b); dd.ellipse((640, 1090, 690, 1140), fill=(192, 57, 47), outline=(43, 36, 32), width=4)
    else:
        b = BG_NIGHT.copy(); embers(b, t); b.alpha_composite(BOYC["boyc"], (300, 610))
        r = ImageEnhance.Brightness(sc(B.RADIO, 0.42)).enhance(0.55); b.alpha_composite(r, (640, 860))
    crop = b.crop((380, 640, 940, 1330))
    return crop.resize((420, 518), Image.LANCZOS)

def mk_card(title, good, illus, chip=None):
    col = B.GREEN if good else B.RED
    c = Image.new("RGBA", (460, 640), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rounded_rectangle((0, 0, 459, 639), radius=26, fill=col, outline=(43, 36, 32), width=5)
    f = B.font(26, "ExtraBold"); d.text((18, 20), title, font=f, fill=(255, 255, 255))
    tag = "МОЖНО" if good else "НЕЛЬЗЯ"; ft = B.font(22, "ExtraBold"); tw = d.textlength(tag, font=ft)
    d.rounded_rectangle((460 - tw - 44, 16, 442, 52), radius=8, fill=(255, 255, 255)); d.text((460 - tw - 33, 20), tag, font=ft, fill=col)
    M = Image.new("L", illus.size, 0); ImageDraw.Draw(M).rounded_rectangle((0, 0, illus.width - 1, illus.height - 1), radius=16, fill=255)
    c.paste(illus, (20, 70), M)
    d.rounded_rectangle((20, 70, 20 + illus.width, 70 + illus.height), radius=16, outline=(43, 36, 32), width=4)
    if chip:
        fc = B.font(30, "ExtraBold"); cw = d.textlength(chip, font=fc)
        d.rounded_rectangle((40, 96, 40 + cw + 32, 146), radius=12, fill=(30, 30, 36) if not good else B.GREEN, outline=(43, 36, 32), width=3)
        d.text((56, 103), chip, font=fc, fill=(255, 90, 90) if not good else (255, 255, 255))
    return c

def mark(card, good, q):
    c = card.copy(); d = ImageDraw.Draw(c)
    if q <= 0: return c
    if good:
        r = 46 * q; cx, cy = 370, 540
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=B.GREEN, outline=(255, 255, 255), width=7)
        if q > 0.6: d.line((cx - 22, cy + 2, cx - 6, cy + 18, cx + 24, cy - 16), fill=(255, 255, 255), width=11, joint="curve")
    else:
        L = 62 * q; cx, cy = 330, 470
        for wdt, colr in ((30, (43, 36, 32)), (18, B.RED)):
            d.line((cx - L, cy - L, cx + L, cy + L), fill=colr, width=wdt)
            if q > 0.5: d.line((cx - L, cy + L, cx + L, cy - L), fill=colr, width=wdt)
    return c

CARDS = {
    "rule1": (mk_card("ПОДКИНУТЬ ДРОВ", False, mk_illus("r1bad"), "00:15"), mk_card("УКУТАТЬСЯ", True, mk_illus("r1good"))),
    "rule2": (mk_card("ОТВЕТИТЬ ДЕДУ", False, mk_illus("r2bad")), mk_card("ВЫКЛЮЧИТЬ", True, mk_illus("r2good"), "ВЫКЛ")),
}

def strip_layout(rule):
    cfg = RULE_CFG[rule]
    dd = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    boxes = []; x, y = 40, 22
    for k, di in enumerate(cfg["words"]):
        wtxt = B.disp[di][1]
        if k == 0: wtxt = wtxt[0].upper() + wtxt[1:]
        if k == cfg["br"]: x, y = 40, y + 92
        tw = dd.textlength(wtxt, font=HAND2)
        boxes.append((di, wtxt, x, y, tw)); x += tw + dd.textlength(" ", font=HAND2)
    h = y + 112
    w = 960
    st_ = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(st_)
    rr = random.Random(9); pts = []
    for xx in range(0, w + 1, 30): pts.append((xx, 6 + rr.uniform(-5, 5)))
    for xx in range(w, -1, -30): pts.append((xx, h - 6 + rr.uniform(-5, 5)))
    d.polygon(pts, fill=(233, 214, 170, 255))
    stn = Image.new("RGBA", (w, h), (0, 0, 0, 0)); sd = ImageDraw.Draw(stn)
    for _ in range(5):
        cx_, cy_, r = rr.uniform(0, w), rr.uniform(0, h), rr.uniform(40, 90)
        sd.ellipse((cx_ - r, cy_ - r, cx_ + r, cy_ + r), fill=(200, 170, 120, 40))
    stn = stn.filter(ImageFilter.GaussianBlur(14)); stn.putalpha(Image.composite(stn.getchannel("A"), Image.new("L", (w, h), 0), st_.getchannel("A")))
    st_.alpha_composite(stn)
    ink = Image.new("RGBA", (w, h), (0, 0, 0, 0)); idr = ImageDraw.Draw(ink)
    for di, wtxt, x0, y0, tw in boxes: idr.text((x0, y0), wtxt, font=HAND2, fill=INK2 + (255,))
    return st_, ink, boxes
STRIPS = {r: strip_layout(r) for r in RULE_CFG}

def back_out(x):
    x = min(max(x, 0), 1); c = 1.7
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

def rule_scene(rule, t, lt, a0):
    cfg = RULE_CFG[rule]; strip, ink, boxes = STRIPS[rule]
    c0 = B.st[cfg["words"][0]] - a0          # content start (local)
    tA = max(c0 - 0.45, 0.6)                  # badge flies up
    f = RBG.copy()
    m = ease((lt - tA) / 0.5)
    bx, by = 540, lerp(780, 214, m); br = lerp(150, 62, m) * (back_out(lt / 0.45) if lt < 0.45 else 1)
    rays = RAYS.rotate(t * 8, resample=Image.BILINEAR, center=(1200, 1200))
    f.alpha_composite(rays, (int(bx - 1200), int(by - 1200)))
    gs = int(br * 4)
    gl = Image.new("L", (gs * 2, gs * 2), 0); ImageDraw.Draw(gl).ellipse((gs // 2, gs // 2, gs * 3 // 2, gs * 3 // 2), fill=int(170 + 50 * math.sin(t * 4)))
    gl = gl.filter(ImageFilter.GaussianBlur(gs // 4)); lay = Image.new("RGBA", gl.size, (255, 180, 80, 0)); lay.putalpha(gl)
    f.alpha_composite(lay, (int(bx - gs), int(by - gs)))
    f.alpha_composite(PINES, (0, H - 520))
    d = ImageDraw.Draw(f)
    # ring ticks around big badge
    if m < 1:
        for k in range(36):
            an = math.radians(k * 10 + t * 30); r1, r2 = br * 1.25, br * 1.25 + (14 if k % 3 == 0 else 7)
            d.line((bx + r1 * math.cos(an), by + r1 * math.sin(an), bx + r2 * math.cos(an), by + r2 * math.sin(an)), fill=(255, 150, 120, int(200 * (1 - m))), width=3)
    flip = math.cos(m * 2 * math.pi) if 0 < m < 1 else 1.0
    sxf = shield(d, bx, by, br, flip)
    fn = B.font(max(10, int(br * 1.05 * sxf)), "Black"); n = str(cfg["num"]); nw = d.textlength(n, font=fn)
    if sxf > 0.3: d.text((bx - nw / 2, by - br * 0.62), n, font=fn, fill=(255, 255, 255))
    if sxf > 0.3: star(d, bx, by - br * 0.72, br * 0.14 * sxf, (255, 220, 120))
    fl = B.font(max(10, int(lerp(54, 34, m))), "Black"); lw = d.textlength("ПРАВИЛО", font=fl)
    if lt > 0.25: d.text((bx - lw / 2, by - br - lerp(70, 44, m)), "ПРАВИЛО", font=fl, fill=(255, 255, 255))
    # strip
    if m > 0:
        sy = 262
        Mk = Image.new("L", strip.size, 0); md = ImageDraw.Draw(Mk)
        for di, wtxt, x0, y0, tw in boxes:
            w0, w1 = B.st[di] - a0 - 0.05, B.en[di] - a0
            fr = 0 if lt < w0 else (1 if lt >= w1 else (lt - w0) / max(w1 - w0, 0.05))
            if fr > 0: md.rectangle((x0 - 4, y0 - 6, x0 + tw * fr + 4, y0 + 100), fill=255)
        sp = strip.copy(); sp.paste(ink, (0, 0), Image.composite(ink.getchannel("A"), Image.new("L", strip.size, 0), Mk))
        und = [b for b in boxes if b[0] in cfg["under"]]
        if und and lt > B.en[und[-1][0]] - a0:
            k = ease((lt - (B.en[und[-1][0]] - a0)) / 0.35); ud = ImageDraw.Draw(sp); rows = {}
            for di, wtxt, x0, y0, tw in und: rows.setdefault(y0, []).append((x0, x0 + tw))
            for y0, sg in rows.items():
                xa = min(s_[0] for s_ in sg); xb = max(s_[1] for s_ in sg)
                ud.line((xa, y0 + 84, xa + (xb - xa) * k, y0 + 82), fill=(206, 34, 40), width=6)
        sc_ = 0.6 + 0.4 * m
        pdp = ImageDraw.Draw(sp); pin(pdp, 30, 26); pin(pdp, sp.width - 30, 26)
        spr = sp.resize((int(sp.width * sc_), int(sp.height * sc_)), Image.BILINEAR)
        spr = spr.rotate(math.sin(t * 1.3) * 0.8, resample=Image.BICUBIC, expand=True)
        spr.putalpha(Image.eval(spr.getchannel("A"), lambda v: int(v * m)))
        ox_, oy_ = int(540 - spr.width / 2), int(sy)
        f.alpha_composite(spr, (ox_, oy_))
        cur = None
        for di, wtxt, x0, y0, tw in boxes:
            w0, w1 = B.st[di] - a0 - 0.05, B.en[di] - a0
            if w0 <= lt < w1 + 0.12: cur = (x0 + tw * min(1, (lt - w0) / max(w1 - w0, 0.05)), y0 + 62)
        if cur and m >= 1: pencil(f, ox_ + cur[0] * sc_, oy_ + cur[1] * sc_, t)
        # re-draw small badge on top of strip
        d = ImageDraw.Draw(f)
        sxf = shield(d, bx, by, br, flip)
        if sxf > 0.3: d.text((bx - nw / 2, by - br * 0.62), n, font=fn, fill=(255, 255, 255)); star(d, bx, by - br * 0.72, br * 0.14 * sxf, (255, 220, 120))
        d.text((bx - lw / 2, by - br - lerp(70, 44, m)), "ПРАВИЛО", font=fl, fill=(255, 255, 255))
    # cards
    bad, good = CARDS[rule]
    t_bad = c0 + 0.5; t_good = B.st[cfg["second"]] - a0
    top = 262 + strip.height + 70
    for card, td, x, gd in ((bad, t_bad, 295, False), (good, t_good, 785, True)):
        mk = ease((lt - td - 0.55) / 0.25)
        hang(f, mark(card, gd, mk), x, top, lt, td, gd)
    B.snow(f, t, 0.8)
    f.alpha_composite(FROSTL)
    return f

# ---------- v5 style additions ----------
PINES = Image.new("RGBA", (W, 520), (0, 0, 0, 0))
_pd = ImageDraw.Draw(PINES)
_rr = random.Random(11)
for i in range(16):
    x = i * 72 + _rr.uniform(-20, 20); h_ = _rr.uniform(220, 480); wd = h_ * 0.34
    for k in range(5):
        ty = 520 - h_ + k * h_ * 0.17; byy = ty + h_ * 0.32; ww = wd * (0.35 + k * 0.17)
        _pd.polygon([(x, ty), (x + ww, byy), (x - ww, byy)], fill=(22, 6, 8, 255))
PINES = PINES.filter(ImageFilter.GaussianBlur(1.2))
FROST = Image.new("L", (W, H), 0); _fd = ImageDraw.Draw(FROST)
for (cx_, cy_) in ((0, 0), (W, 0), (0, H), (W, H)):
    _fd.ellipse((cx_ - 380, cy_ - 380, cx_ + 380, cy_ + 380), fill=150)
FROST = FROST.filter(ImageFilter.GaussianBlur(120))
FROSTL = Image.new("RGBA", (W, H), (220, 235, 255, 0)); FROSTL.putalpha(FROST.point(lambda v: v // 4))

def shield(d, cx, cy, r, flip=1.0):
    sx = max(0.06, abs(flip))
    pts = []
    for u in [i / 12 for i in range(13)]:
        x = -r + 2 * r * u; pts.append((x, -r * 0.95 + 0.08 * r * math.sin(math.pi * u)))
    for k in range(13):
        a = k / 12; x = r * (1 - a); y = -r * 0.2 + (r * 1.35) * (a ** 0.8)
        pts.append((x * (1 - a * 0.0), y if k < 12 else r * 1.18))
    pts2 = [(-p[0], p[1]) for p in reversed(pts[13:])]
    poly = pts[:13] + pts[13:] + pts2[1:]
    P_ = [(cx + x * sx, cy + y) for x, y in poly]
    d.polygon(P_, fill=(200, 28, 36), outline=(255, 255, 255), width=max(4, int(r / 11)))
    inner = [(cx + x * sx * 0.8, cy + y * 0.8 - r * 0.04) for x, y in poly]
    d.polygon(inner, outline=(255, 210, 210), width=max(2, int(r / 30)))
    return sx

def star(d, cx, cy, r, col):
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5; rr_ = r if k % 2 == 0 else r * 0.45
        pts.append((cx + rr_ * math.cos(a), cy + rr_ * math.sin(a)))
    d.polygon(pts, fill=col)

def pencil(img, x, y, t):
    P_ = Image.new("RGBA", (300, 60), (0, 0, 0, 0)); pd = ImageDraw.Draw(P_)
    pd.polygon([(0, 30), (40, 14), (40, 46)], fill=(240, 205, 150), outline=OL_, width=3)
    pd.polygon([(0, 30), (14, 24), (14, 36)], fill=(60, 50, 60))
    pd.rectangle((40, 14, 250, 46), fill=(245, 190, 40), outline=OL_, width=3)
    pd.line((40, 30, 250, 30), fill=(210, 150, 20), width=3)
    pd.rectangle((250, 12, 270, 48), fill=(190, 190, 200), outline=OL_, width=3)
    pd.rounded_rectangle((268, 12, 296, 48), radius=8, fill=(240, 130, 150), outline=OL_, width=3)
    ang = -35 + math.sin(t * 25) * 3
    R_ = P_.rotate(ang, expand=True, resample=Image.BICUBIC, center=(0, 30))
    # tip location after rotation: find via geometry
    a = math.radians(ang)
    w2, h2 = R_.size
    # compute where (0,30) landed: rotate about center of image with expand
    cxp, cyp = P_.width / 2, P_.height / 2
    dx, dy = 0 - cxp, 30 - cyp
    rx = dx * math.cos(a) + dy * math.sin(a); ry = -dx * math.sin(a) + dy * math.cos(a)
    tipx, tipy = w2 / 2 + rx, h2 / 2 + ry
    img.alpha_composite(R_, (int(x - tipx), int(y - tipy + math.sin(t * 40) * 2)))
OL_ = (43, 36, 32)

def pin(d, x, y, col=(214, 34, 40)):
    d.ellipse((x - 16, y - 16, x + 16, y + 16), fill=col, outline=OL_, width=4)
    d.ellipse((x - 7, y - 9, x + 1, y - 1), fill=(255, 255, 255, 180))

def hang(img, card, x, top, lt, td, good):
    q = lt - td
    if q <= 0: return
    drop = ease(q / 0.35)
    ang = 16 * math.exp(-q * 2.2) * math.sin(q * 7.5)
    if not good and q > 0.6: ang += math.sin(q * 60) * 3 * math.exp(-(q - 0.6) * 5)
    sc_ = 1.0 + (0.04 * math.sin(q * 6) * math.exp(-(q - 0.6) * 1.5) if good and q > 0.6 else 0)
    c = card.resize((int(card.width * sc_), int(card.height * sc_)), Image.BILINEAR) if sc_ != 1.0 else card
    pad = Image.new("RGBA", (c.width + 200, c.height + 200), (0, 0, 0, 0))
    pad.alpha_composite(c, (100, 100 + 30))
    pd = ImageDraw.Draw(pad)
    pd.line((100 + c.width / 2, 0, 100 + c.width / 2, 130), fill=(230, 220, 200), width=3)
    pin(pd, 100 + c.width / 2, 132)
    R_ = pad.rotate(ang, resample=Image.BICUBIC, center=(100 + c.width / 2, 0))
    y = top - 100 - (1 - drop) * 1200
    img.alpha_composite(R_, (int(x - R_.width / 2), int(y)))

EXT_BG = Image.open("/home/claude/parts/ext_bg.png").convert("RGBA")
EXT_FG = Image.open("/home/claude/parts/ext_fg.png").convert("RGBA")
GPATH = [(602, 1262), (602, 1302), (608, 1420), (700, 1445), (830, 1440), (930, 1350), (975, 1230), (1005, 1120)]
_seg = [math.dist(GPATH[i], GPATH[i + 1]) for i in range(len(GPATH) - 1)]
_tot = sum(_seg)
def path_at(u):
    d_ = u * _tot
    for i, L_ in enumerate(_seg):
        if d_ <= L_: k = d_ / L_; a_, b_ = GPATH[i], GPATH[i + 1]; return (a_[0] + (b_[0] - a_[0]) * k, a_[1] + (b_[1] - a_[1]) * k)
        d_ -= L_
    return GPATH[-1]

def hook1_frame(t, lt, dur):
    b = EXT_BG.copy(); d = ImageDraw.Draw(b)
    door = ease(lt / 0.55)
    if door > 0:
        # warm light spill on porch + snow
        sp = Image.new("RGBA", b.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sp)
        sd.polygon([(556, 1262), (650, 1262), (720, 1420), (480, 1420)], fill=(255, 200, 110, int(90 * door)))
        sp = sp.filter(ImageFilter.GaussianBlur(14)); b.alpha_composite(sp)
        d = ImageDraw.Draw(b)
        d.rectangle((554, 1054, 650, 1258), fill=(255, 206, 120))
        d.rectangle((554, 1054, 650, 1258), outline=(43, 36, 32), width=4)
        pw = 96 * (1 - door * 0.82)
        d.polygon([(554, 1054), (554 + pw, 1054 + 18 * door), (554 + pw, 1258 - 10 * door), (554, 1258)], fill=(74, 51, 36), outline=(43, 36, 32))
    # grandpa
    t_out = 0.35; t_walk = 0.95
    if lt > t_out:
        u = 0 if lt < t_walk else min(1, (lt - t_walk) / max(dur - t_walk - 0.05, 0.5))
        fx, fy = path_at(u)
        # footprints behind
        n = int(u * _tot / 22)
        for k in range(n):
            px, py = path_at(k * 22 / _tot)
            if py < 1300 or (px > 880 and py < 1400): continue
            sc2 = 0.6 + 0.4 * (py - 1100) / 250
            off = (6 if k % 2 else -6) * sc2
            d.ellipse((px + off - 6 * sc2, py - 3 * sc2, px + off + 6 * sc2, py + 3 * sc2), fill=(140, 152, 185))
        s_ = lerp(0.095, 0.15, min(1, max(0, (fy - 1110) / 330)))
        walking = lt >= t_walk
        g = grandpa(t, t * 9.0 if walking else 0, 0)
        gs = g.resize((max(1, int(g.width * s_)), max(1, int(g.height * s_))), Image.BILINEAR)
        gs = ImageEnhance.Brightness(gs).enhance(0.62 if fy > 1290 else 0.5)
        alpha = min(1, (lt - t_out) / 0.3) * (1 - max(0, (u - 0.85) / 0.15))
        if alpha < 1: gs.putalpha(Image.eval(gs.getchannel("A"), lambda v: int(v * alpha)))
        # flashlight beam
        if walking:
            bm = Image.new("RGBA", b.size, (0, 0, 0, 0)); bmd = ImageDraw.Draw(bm)
            hx, hy = fx + 40 * s_ * 4, fy - 600 * s_
            bmd.polygon([(hx, hy), (hx + 230, hy + 40 + math.sin(t * 3) * 15), (hx + 170, hy + 150 + math.sin(t * 3) * 15)], fill=(255, 240, 170, int(80 * alpha)))
            b.alpha_composite(bm.filter(ImageFilter.GaussianBlur(9)))
        b.alpha_composite(gs, (int(fx - 380 * s_), int(fy - 1300 * s_)))
    b.alpha_composite(EXT_FG)
    p = lt / max(dur, 0.01)
    f = camera(b, lerp(1.12, 1.28, ease(p)), lerp(620, 720, ease(p)), lerp(1150, 1180, ease(p))).copy()
    B.snow(f, t)
    B.pill(f, "ЗИМНИЕ КАНИКУЛЫ · ТАЙГА", 130, size=30)
    return f, 1420

RACII_T = B.st[[i for i, d in enumerate(B.disp) if d[0] == 1][-1]]
def render_hook(name, t, lt, dur):
    p = lt / max(dur, 0.01)
    if name == "hook1":
        return hook1_frame(t, lt, dur)
        b = B.BG_EXT.copy()
        q = min(1, lt / max(dur, 0.1))
        gx = lerp(600, 980, q); gy = lerp(1262, 1180, q); s_ = lerp(0.17, 0.11, q)
        g = grandpa(t, t * 9.0, 0)
        gs = g.resize((int(g.width * s_), int(g.height * s_)), Image.BILINEAR)
        gs = ImageEnhance.Brightness(gs).enhance(0.55)
        beam = Image.new("RGBA", b.size, (0, 0, 0, 0)); bd = ImageDraw.Draw(beam)
        hx, hy = gx + gs.width * 0.35, gy - gs.height * 0.35
        bd.polygon([(hx, hy), (hx + 260, hy - 70 + math.sin(t * 3) * 20), (hx + 260, hy + 110 + math.sin(t * 3) * 20)], fill=(255, 240, 170, 70))
        beam = beam.filter(ImageFilter.GaussianBlur(8)); b.alpha_composite(beam)
        b.alpha_composite(gs, (int(gx - gs.width / 2), int(gy - gs.height)))
        f = camera(b, lerp(1.05, 1.3, ease(p)), lerp(620, 760, ease(p)), lerp(1080, 1120, ease(p))).copy()
        B.snow(f, t)
        fl = 0.5 + 0.5 * math.sin(t * 37) * math.sin(t * 11)
        if fl > 0.85: dark(f, 0.25)
        B.pill(f, "ЗИМНИЕ КАНИКУЛЫ · ТАЙГА", 130, size=30)
        return f, 1250
    if name == "hook2":
        if RACII_T <= t < RACII_T + 0.45:
            k = t - RACII_T
            f = camera(MONP[2], lerp(1.5, 1.25, ease(k / 0.45)), 540, 700, shake=0.9, t=t).copy()
            f.alpha_composite(Image.new("RGBA", (W, H), (170, 0, 0, 110)))
            if k < 0.07: f.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, 210)))
            return f, 1430
        f, sy = B.render("radio_red", t, lt + 2.0, dur + 2.0)
        f = camera(f, 1.0 + 0.03 * abs(math.sin(t * 40)) * (1 if lt < 0.3 else 0.3), 540, 960)
        return f, 1430

def render2(name, t, lt, dur):
    if name in ("hook1", "hook2"):
        return render_hook(name, t, lt, dur)
    if name in ("rule1", "rule2"):
        a0_ = [a for n, a, b in B.scenes if n == name][0]
        return rule_scene(name, t, t - a0_, a0_), 1480
    p = lt / max(dur, 0.01)
    if name == "ded":
        b = int_plate(t)
        if t < WALK0:
            g = grandpa(t, 0, mouth_level(t) if TALK0 <= t <= TALK1 else 0); gx = 120
        else:
            q = (t - WALK0) / (WALK1 - WALK0)
            g = grandpa(t, (t - WALK0) * 9.0, mouth_level(t) if t <= TALK1 else 0)
            gx = 120 - ease(min(q, 1)) * 1000 - max(0, q - 1) * 400
        if gx > -800: b.alpha_composite(g, (int(gx), int(1740 - 1300 * 0.95 + 10)))
        boy_on(b, t, x=560, y=1760 - 1300 * 0.88 + 40)
        if t >= WALK0:   # camera follows slightly
            return camera(b, 1.06, lerp(540, 460, ease((t - WALK0) / 1.5)), 960), 1180
        return camera(b, lerp(1.0, 1.06, p), 540, 960), 1180
    if name == "note":
        b = int_plate(t)
        return camera(b, lerp(1.4, 2.6, ease(p)), 716, 1080), 1350
    if name in ("slam", "alone", "cat"):
        b = int_plate(t)
        fl = -38 * math.exp(-lt * 7) * math.sin(lt * 18) if name == "slam" else 0
        boy_on(b, t, x=300, extra_y=fl)
        if name == "slam":
            f = camera(b, 1.08, 540, 960, shake=max(0, 1 - lt / 0.5), t=t); dark(f, max(0, 0.6 - lt)); return f, 1180
        if name == "alone": return camera(b, lerp(1.08, 1.25, ease(p)), 560, 900), 1300
        return camera(b, lerp(1.3, 2.6, ease(p)), lerp(500, 150, ease(p)), lerp(900, 540, ease(p))), 1250
    if name == "night":
        b = int_plate(t, night=True)
        boy_on(b, t, calm=True, jitter=2.5)
        b.alpha_composite(B.BLANK, (480 + int(math.sin(t * 70) * 2.5), 1095 + int(math.sin(t * 1.4) * 3)))
        puffs(b, t, 672, 1030)
        f = camera(b, lerp(1.05, 1.3, ease(p)), 600, 1000).copy()
        chip_time(f, "00:00", 150, min(1, lt * 3))
        return f, 1250
    if name == "monster":
        j = mouth_level(t)
        f = camera(MONP[j], lerp(1.25, 1.05, ease(lt / 0.4)), 540, 760, shake=max(0, 1 - lt / 1.2) * 0.8 + 0.08, t=t).copy()
        f.alpha_composite(Image.new("RGBA", (W, H), (160, 0, 0, int(120 * max(0, 1 - lt / 0.6)))))
        if lt < 0.12: f.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, 200)))
        return f, 1480
    return B.render(name, t, lt, dur)

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "full"
    if mode == "test":
        ts = [float(x) for x in sys.argv[2:]]
        ims = []
        for t in ts:
            for n, a0, b0 in B.scenes:
                if a0 <= t < b0: break
            fr, sy = render2(n, t, t - a0, b0 - a0); fr = fr.copy()
            if sy: subtitles(fr, t, sy)
            ims.append(fr.convert("RGB").resize((360, 640)))
        g = Image.new("RGB", (360 * len(ims), 640))
        for i, im in enumerate(ims): g.paste(im, (i * 360, 0))
        g.save("/home/claude/test2.jpg"); sys.exit()
    nfr = int(B.TOTAL * FPS)
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "/home/claude/video_noaudio.mp4"], stdin=subprocess.PIPE)
    for fi in range(nfr):
        t = fi / FPS
        for n, a0, b0 in B.scenes:
            if a0 <= t < b0: break
        fr, sy = render2(n, t, t - a0, b0 - a0); fr = fr.copy()
        if n not in ("slam", "monster", "rule1", "rule2") and t - a0 < 0.18 and t > 0.2: dark(fr, 1 - (t - a0) / 0.18)
        if t < 0.4: dark(fr, 1 - t / 0.4)
        if sy: subtitles(fr, t, sy)
        pr.stdin.write(fr.convert("RGB").tobytes())
        if fi % 300 == 0: print(fi, "/", nfr, flush=True)
    pr.stdin.close(); pr.wait(); print("done")
