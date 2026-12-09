import json, re, math, random, difflib, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageFont

W, H, FPS = 1080, 1920, 30
OFFSET = 0.4          # voice starts at 0.4s
FONT = "/usr/share/fonts/opentype/inter/"
def font(sz, w="Black"): return ImageFont.truetype(FONT + f"Inter-{w}.otf", sz)
OLC = (43, 36, 32); RED = (238, 48, 48); GREEN = (52, 186, 100)
L = lambda p: Image.open(p).convert("RGBA")

# ---------------- script ----------------
# (text, scene) ; *word* = red keyword
S = [
 ("Если дед-лесник ушёл в обход и оставил тебя одного —", "hook1"),
 ("*Никогда* не отвечай ему по *рации*.", "hook2"),
 ("Тебя отправили на каникулы к *деду*.", "ext"),
 ("Он *лесник*.", "ext"),
 ("До ближайшей деревни — *сорок* километров тайги.", "ext"),
 ("Вечером дед надевает ватник и берёт *рацию*.", "ded"),
 ("«Пойду в обход. Вернусь к утру.", "ded"),
 ("На столе — *правила*. Не нарушай».", "note"),
 ("Дверь *захлопывается*.", "slam"),
 ("Ты *один*.", "alone"),
 ("Только *кот* на печи.", "cat"),
 ("Правило *первое*: после полуночи печь не топить.", "rule1"),
 ("Даже если очень *холодно*.", "rule1"),
 ("*Полночь*.", "night"),
 ("Печь остывает.", "night"),
 ("Изо рта идёт *пар*.", "night"),
 ("Ты кутаешься в одеяло… и не *трогаешь* дрова.", "night"),
 ("*Три* часа ночи.", "radio"),
 ("Рация *шипит*.", "radio"),
 ("И ты слышишь голос *деда*.", "radio"),
 ("«Внучек… я *заблудился*.", "radio_red"),
 ("Выйди на крыльцо. *Посвети* мне».", "radio_red"),
 ("Правило *второе*: не отвечать по рации.", "rule2"),
 ("Кто бы ни звал.", "rule2"),
 ("Даже если это *я*.", "rule2"),
 ("Ты подходишь к окну.", "window"),
 ("Между ёлками *кто-то* стоит.", "window"),
 ("С *фонарём*.", "window"),
 ("А потом… из соседней комнаты доносится *храп*.", "bed"),
 ("Дед *спит*.", "bed"),
 ("В своей *кровати*.", "bed"),
 ("Рация *снова* шипит.", "radio2"),
 ("«Внучек… *открой*».", "monster"),
 ("Что *выберешь* ты?", "choice"),
 ("Выйти к тому, кто в лесу…", "choice"),
 ("или остаться с тем, кто *спит*?", "choice"),
 ("Пиши в *комментариях*.", "choice"),
]

def norm(t):
    t = t.lower().replace("ё", "е")
    t = re.sub(r"[^\w\-]", "", t)
    return t

disp = []   # (sentence idx, display word, red)
for si, (txt, _) in enumerate(S):
    for w in txt.split():
        if w in ("—",): continue
        red = "*" in w
        disp.append((si, w.replace("*", ""), red))

sub_tokens, sub_owner = [], []
for di, (_, w, _) in enumerate(disp):
    for part in norm(w).split("-"):
        if part: sub_tokens.append(part); sub_owner.append(di)

ww = json.load(open("/home/claude/aud/words_v5.json"))
wt, wtime = [], []
NUM = {"40": "сорок"}
for w, a, b in ww:
    for part in norm(NUM.get(w, w)).split("-"):
        if part: wt.append(part); wtime.append((a, b))

st = [None] * len(disp); en = [None] * len(disp)
sm = difflib.SequenceMatcher(a=sub_tokens, b=wt, autojunk=False)
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == "equal" or (tag == "replace" and i2 - i1 == j2 - j1):
        for k in range(i2 - i1):
            di = sub_owner[i1 + k]; a, b = wtime[j1 + k]
            st[di] = a if st[di] is None else min(st[di], a)
            en[di] = b if en[di] is None else max(en[di], b)
# interpolate gaps
for i in range(len(disp)):
    if st[i] is None:
        p = max([j for j in range(i) if st[j] is not None], default=None)
        n = min([j for j in range(i + 1, len(disp)) if st[j] is not None], default=None)
        a = en[p] if p is not None else 0
        b = st[n] if n is not None else a + 0.5
        st[i], en[i] = a, max(a + 0.1, (a + b) / 2)
st = [x + OFFSET for x in st]; en = [x + OFFSET for x in en]
print("unaligned:", sum(1 for x in sm.get_opcodes() if x[0] != "equal"))

sent_start = {}; sent_end = {}
for i, (si, _, _) in enumerate(disp):
    sent_start.setdefault(si, st[i]); sent_end[si] = en[i]
VOICE_END = max(en)
TOTAL = VOICE_END + 3.2

# scene timeline
scenes = []
for si, (_, sc) in enumerate(S):
    t0 = 0 if si == 0 else sent_start[si] - 0.15
    if scenes and scenes[-1][0] == sc: continue
    scenes.append([sc, t0])
for i in range(len(scenes)):
    scenes[i].append(scenes[i + 1][1] if i + 1 < len(scenes) else TOTAL)
json.dump({"scenes": scenes, "sent_start": sent_start, "sent_end": sent_end, "total": TOTAL}, open("/home/claude/timeline.json", "w"), ensure_ascii=False)

# chunks for subtitles (<=3 words, within sentence)
chunks = []
cur = []
for i, (si, w, red) in enumerate(disp):
    if cur and (disp[cur[0]][0] != si or len(cur) >= 3 or sum(len(disp[k][1]) for k in cur) + len(w) > 22):
        chunks.append(cur); cur = []
    cur.append(i)
chunks.append(cur)
chunk_t = []
for ci, c in enumerate(chunks):
    a = st[c[0]] - 0.05
    b = st[chunks[ci + 1][0]] - 0.05 if ci + 1 < len(chunks) else VOICE_END + 0.6
    if b - a > 2.2: b = en[c[-1]] + 0.9
    chunk_t.append((a, b))

# ---------------- assets ----------------
BG_EXT = L("/home/claude/bg2/01_storozhka_snaruzhi.png")
BG_INT = L("/home/claude/bg2/02_komnata_pech_raciya.png")
BG_WIN = L("/home/claude/bg2/03_okno_svet_v_lesu.png")
BG_BED = L("/home/claude/bg2/04_spalnya_deda.png")
DED = L("/home/claude/out2/01_ded_lesnik.png")
MON = L("/home/claude/out2/02_ded_dvoynik_noch.png")
BOY = L("/home/claude/out2/03_vnuk.png")
BOYC = L("/home/claude/out2/03_vnuk_spokoen.png")
SLEEP = L("/home/claude/out2/04_ded_spit.png")
RADIO = L("/home/claude/radio_big.png")
R1B, R1 = L("/home/claude/rules/pravilo_1_pech_base.png"), L("/home/claude/rules/pravilo_1_pech_nocap.png")
R2B, R2 = L("/home/claude/rules/pravilo_2_raciya_base.png"), L("/home/claude/rules/pravilo_2_raciya_nocap.png")

def sc(img, s): return img.resize((int(img.width * s), int(img.height * s)), Image.LANCZOS)

# night interior
def make_night(img):
    n = ImageEnhance.Brightness(img).enhance(0.42)
    n = Image.alpha_composite(n, Image.new("RGBA", n.size, (20, 40, 110, 70)))
    d = ImageDraw.Draw(n)
    d.rectangle((52, 960, 230, 1110), fill=(18, 14, 14, 255))
    rr = random.Random(3)
    for _ in range(26):
        x, y = rr.uniform(70, 210), rr.uniform(1080, 1104)
        d.ellipse((x - 4, y - 3, x + 4, y + 3), fill=(200, 60, 30, 255))
    return n
BG_NIGHT = make_night(BG_INT)

def blanket_img(w=360, h=200):
    B = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(B)
    cols = [(181, 71, 58), (63, 107, 76), (217, 164, 65), (75, 106, 160), (140, 90, 143), (199, 122, 58)]
    k = 0
    for r in range(0, h, 46):
        for c in range(0, w, 46):
            d.rectangle((c, r, c + 46, r + 46), fill=cols[k % 6], outline=OLC, width=3); k += 5
    M = Image.new("L", (w, h), 0); md = ImageDraw.Draw(M)
    pts = [(w * .28, 0), (w * .72, 0), (w * .98, h * .92), (w * .5, h), (w * .02, h * .92)]
    md.polygon(pts, fill=255)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0)); out.paste(B, (0, 0), M)
    ImageDraw.Draw(out).polygon(pts, outline=OLC, width=6)
    out = ImageEnhance.Brightness(out).enhance(0.6)
    return out
BLANK = blanket_img()

# monster-in-window plate
def make_monster_plate():
    base = BG_WIN.copy()
    m = sc(MON, 1.55)
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    layer.alpha_composite(m, (540 - int(460 * 1.55), 560 - int(540 * 1.55)))
    layer = ImageEnhance.Brightness(layer).enhance(0.8)
    mask = Image.new("L", base.size, 0); md = ImageDraw.Draw(mask)
    for b in [(158, 318, 522, 782), (558, 318, 922, 782), (158, 818, 522, 1402), (558, 818, 922, 1402)]:
        md.rectangle(b, fill=255)
    al = Image.composite(layer.getchannel("A"), Image.new("L", base.size, 0), mask)
    layer.putalpha(al)
    base.alpha_composite(layer)
    return base
BG_MON = make_monster_plate()

def bedroom_plate():
    b = BG_BED.copy()
    s = sc(SLEEP, 0.78)
    b.alpha_composite(s, (-20, 1500 - s.height))
    return b
BG_BEDP = bedroom_plate()

# ---------------- helpers ----------------
def camera(img, zoom, cx, cy, shake=0.0, t=0):
    if shake:
        cx += math.sin(t * 91) * shake * 30; cy += math.cos(t * 77) * shake * 30
    cw, ch = W / zoom, H / zoom
    x0 = min(max(cx - cw / 2, 0), img.width - cw); y0 = min(max(cy - ch / 2, 0), img.height - ch)
    return img.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))

def ease(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
def lerp(a, b, x): return a + (b - a) * x

FLAKES = [(random.uniform(0, W), random.uniform(0, H), random.uniform(2, 6), random.uniform(60, 160), random.uniform(0, 6)) for _ in range(140)]
def snow(img, t, op=1.0):
    d = ImageDraw.Draw(img)
    for x, y, r, v, ph in FLAKES:
        yy = (y + v * t) % H; xx = (x + math.sin(t + ph) * 20) % W
        d.ellipse((xx - r, yy - r, xx + r, yy + r), fill=(255, 255, 255, int(200 * op)))

def pill(img, text, y, bg=(20, 20, 28), fg=(255, 255, 255), border=None, size=34):
    d = ImageDraw.Draw(img); f = font(size, "ExtraBold"); tw = d.textlength(text, font=f)
    d.rounded_rectangle((W / 2 - tw / 2 - 28, y, W / 2 + tw / 2 + 28, y + size + 26), radius=(size + 26) // 2, fill=bg, outline=border or (255, 255, 255, 90), width=3)
    d.text((W / 2 - tw / 2, y + 11), text, font=f, fill=fg)

def chip_time(img, text, y=150, a=1.0):
    d = ImageDraw.Draw(img); f = font(44, "ExtraBold"); tw = d.textlength(text, font=f)
    d.rounded_rectangle((W / 2 - tw / 2 - 30, y, W / 2 + tw / 2 + 30, y + 74), radius=37, fill=(30, 8, 10, int(230 * a)), outline=(240, 70, 80, int(255 * a)), width=4)
    d.text((W / 2 - tw / 2, y + 12), text, font=f, fill=(255, 255, 255, int(255 * a)))

SUBF = font(92, "Black")
def subtitles(img, t, y=1200):
    for ci, (a, b) in enumerate(chunk_t):
        if a <= t < b: break
    else: return
    c = chunks[ci]
    d = ImageDraw.Draw(img)
    words = [(disp[i][1].upper(), disp[i][2], st[i] <= t + 0.03) for i in c]
    # line breaking
    lines, cur, curw = [], [], 0
    sp = d.textlength(" ", font=SUBF)
    for w in words:
        wl = d.textlength(w[0], font=SUBF)
        if cur and curw + sp + wl > 960: lines.append(cur); cur, curw = [], 0
        cur.append(w); curw += (sp if curw else 0) + wl
    lines.append(cur)
    pop = ease((t - a) / 0.12)
    for li, line in enumerate(lines):
        tw = sum(d.textlength(w[0], font=SUBF) for w in line) + sp * (len(line) - 1)
        x = W / 2 - tw / 2; yy = y + li * 104 + (1 - pop) * 14
        for w, red, spoken in line:
            col = (RED if red else (255, 255, 255)) if spoken else (150, 150, 165)
            d.text((x, yy), w, font=SUBF, fill=col, stroke_width=9, stroke_fill=OLC)
            x += d.textlength(w, font=SUBF) + sp

def puffs(img, t, x, y):
    d = ImageDraw.Draw(img)
    for k in range(3):
        ph = (t * 0.6 + k / 3) % 1
        r = 10 + ph * 40
        r = 6 + ph * 26; cx_, cy_ = x + 34 + ph * 110, y - 6 - ph * 50
        d.ellipse((cx_ - r, cy_ - r, cx_ + r, cy_ + r), fill=(230, 240, 255, int(110 * (1 - ph))))

def dark(img, a):
    if a > 0: img.alpha_composite(Image.new("RGBA", img.size, (0, 0, 0, int(255 * min(a, 1)))))

# ---------------- scenes ----------------
def sprite_on(base, spr, x, y, t, amp=6, speed=1.6):
    base.alpha_composite(spr, (int(x), int(y + math.sin(t * speed) * amp)))

DED_S = sc(DED, 0.95); BOY_S = sc(BOY, 0.88); BOYC_S = ImageEnhance.Brightness(sc(BOYC, 0.9)).enhance(0.72)
RAD_S = sc(RADIO, 1.35)

def render(sc_name, t, lt, dur):
    p = lt / max(dur, 0.01)
    if sc_name == "ext":
        f = camera(BG_EXT, lerp(1.0, 1.22, ease(p)), 560, 1050)
        f = f.copy(); snow(f, t)
        pill(f, "ЗИМНИЕ КАНИКУЛЫ · ТАЙГА", 130, size=30)
        return f, 1200
    if sc_name in ("ded", "note"):
        b = BG_INT.copy()
        sprite_on(b, DED_S, 120, 1740 - 1300 * 0.95 + 30, t, 5)
        sprite_on(b, BOY_S, 560, 1760 - 1300 * 0.88 + 40, t + 1, 4, 1.3)
        if sc_name == "ded": return camera(b, lerp(1.0, 1.06, p), 540, 960), 1180
        return camera(BG_INT, lerp(1.4, 2.6, ease(p)), 716, 1080), 1350
        return camera(b, lerp(1.06, 1.9, ease(p * 1.4)), lerp(540, 690, ease(p * 1.4)), lerp(960, 1110, ease(p * 1.4))), 1300
    if sc_name in ("slam", "alone", "cat"):
        b = BG_INT.copy()
        sprite_on(b, BOY_S, 300, 1760 - 1300 * 0.88 + 40, t, 4, 1.3)
        if sc_name == "slam":
            f = camera(b, 1.08, 540, 960, shake=max(0, 1 - lt / 0.5) * 1.0, t=t)
            dark(f, max(0, 0.6 - lt))
            return f, 1180
        if sc_name == "alone":
            return camera(b, lerp(1.08, 1.25, ease(p)), 560, 900), 1300
        return camera(b, lerp(1.3, 2.4, ease(p)), lerp(500, 150, ease(p)), lerp(900, 560, ease(p))), 1250
    if sc_name in ("card1", "card2"):
        base, full = (R1B, R1) if sc_name == "card1" else (R2B, R2)
        f = base.copy()
        for k, (y0, y1, td) in enumerate([(318, 902, 0.15), (918, 1502, 0.7)]):
            q = ease((lt - td) / 0.25)
            if q <= 0: continue
            card = full.crop((50, y0, 1030, y1))
            s = 0.85 + 0.15 * q
            cs = card.resize((int(card.width * s), int(card.height * s)), Image.BILINEAR)
            cs.putalpha(Image.eval(cs.getchannel("A"), lambda v: int(v * q)))
            f.alpha_composite(cs, (int(540 - cs.width / 2), int((y0 + y1) / 2 - cs.height / 2)))
        return f, 1585
    if sc_name == "night":
        b = BG_NIGHT.copy()
        sprite_on(b, BOYC_S, 300, 1760 - 1300 * 0.9 + 40, t, 3, 1.0)
        b.alpha_composite(BLANK, (480, 1095))
        puffs(b, t, 672, 1030)
        f = camera(b, lerp(1.05, 1.3, ease(p)), 600, 1000).copy()
        chip_time(f, "00:00", 150, min(1, lt * 3))
        return f, 1250
    if sc_name in ("radio", "radio_red", "radio2"):
        bgd = BG_NIGHT.filter(ImageFilter.GaussianBlur(12)) if not hasattr(render, "rb") else render.rb
        render.rb = bgd
        f = bgd.copy()
        glow = 0.5 + 0.5 * math.sin(t * 9) if sc_name != "radio" or lt > 1.5 else 0.2
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        col = (255, 60, 60) if sc_name in ("radio_red", "radio2") else (255, 220, 120)
        gd.ellipse((140, 420, 940, 1300), fill=col + (int(70 + 60 * glow),))
        g = g.filter(ImageFilter.GaussianBlur(60)); f.alpha_composite(g)
        sh = 6 if sc_name != "radio" else 2
        f.alpha_composite(RAD_S, (int(540 - RAD_S.width / 2 + math.sin(t * 60) * sh * glow), int(300 + math.cos(t * 50) * sh * glow)))
        d = ImageDraw.Draw(f); rr = random.Random(int(t * 30))
        for _ in range(40 if lt > 1.0 or sc_name != "radio" else 6):
            y = rr.uniform(0, H); d.line((0, y, W, y), fill=(255, 255, 255, rr.randint(10, 40)), width=rr.randint(1, 3))
        if sc_name == "radio": chip_time(f, "03:00", 150, 1)
        if sc_name == "radio_red": f.alpha_composite(Image.new("RGBA", (W, H), (120, 0, 0, int(40 + 30 * glow))))
        return camera(f, lerp(1.0, 1.12, p), 540, 900), 1430
    if sc_name == "window":
        f = camera(BG_WIN, lerp(1.0, 1.9, ease(p)), lerp(540, 592, ease(p)), lerp(900, 1000, ease(p))).copy()
        return f, 1300
    if sc_name == "bed":
        f = camera(BG_BEDP, lerp(1.0, 1.25, ease(p)), lerp(560, 400, ease(p)), lerp(1000, 1200, ease(p))).copy()
        return f, 820
    if sc_name == "monster":
        f = camera(BG_MON, lerp(1.25, 1.05, ease(lt / 0.4)), 540, 760, shake=max(0, 1 - lt / 1.2) * 0.8, t=t).copy()
        f.alpha_composite(Image.new("RGBA", (W, H), (160, 0, 0, int(120 * max(0, 1 - lt / 0.6)))))
        if lt < 0.12: f.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, 200)))
        return f, 1480
    if sc_name == "choice":
        return choice_frame(t, lt), None

CH_BG = ImageEnhance.Brightness(BG_NIGHT.filter(ImageFilter.GaussianBlur(14))).enhance(0.5)
def card_img(src, box, label, num, col):
    im = src.crop(box).resize((900, 420), Image.LANCZOS)
    c = Image.new("RGBA", (940, 560), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rounded_rectangle((0, 0, 939, 559), radius=28, fill=(24, 18, 20), outline=col, width=6)
    M = Image.new("L", im.size, 0); ImageDraw.Draw(M).rounded_rectangle((0, 0, 899, 419), radius=18, fill=255)
    c.paste(im, (20, 20), M)
    f2 = font(40, "ExtraBold"); tw = d.textlength(label, font=f2)
    d.text((470 - tw / 2, 462), label, font=f2, fill=(255, 255, 255))
    return c
C1 = card_img(BG_MON, (100, 200, 980, 610), "ВЫЙТИ К ТОМУ, КТО В ЛЕСУ", 1, RED)
C2 = card_img(BG_BEDP, (0, 860, 1080, 1364), "ОСТАТЬСЯ С ТЕМ, КТО СПИТ", 2, GREEN)

def choice_frame(t, lt):
    f = CH_BG.copy(); d = ImageDraw.Draw(f)
    t1 = sent_start[34] - sent_start[33]; t2 = sent_start[35] - sent_start[33]; t3 = sent_start[36] - sent_start[33]
    for c, y, td in ((C1, 140, t1 - 0.1), (C2, 800, t2 - 0.1)):
        q = ease((lt - td) / 0.25)
        if q > 0:
            cc = c.resize((int(c.width * (0.9 + 0.1 * q)), int(c.height * (0.9 + 0.1 * q))), Image.BILINEAR)
            cc.putalpha(Image.eval(cc.getchannel("A"), lambda v: int(v * q)))
            f.alpha_composite(cc, (int(540 - cc.width / 2), int(y + 280 - cc.height / 2)))
    if lt > t2 - 0.1:
        d.ellipse((490, 712, 590, 790), fill=(255, 255, 255)); fo = font(34, "Black")
        d.text((540 - d.textlength("или", font=fo) / 2, 727), "или", font=fo, fill=OLC)
    if lt > t3 - 0.1:
        pill(f, "ПИШИ В КОММЕНТАРИЯХ", 1395, bg=(226, 40, 40), border=(255, 255, 255), size=36)
    fo = font(104, "Black"); y = 1520
    for line, parts in [(0, [("ЧТО ", (255, 255, 255)), ("ВЫБЕРЕШЬ", RED)]), (1, [("ТЫ?", (255, 255, 255))])]:
        tw = sum(d.textlength(s, font=fo) for s, _ in parts); x = 540 - tw / 2
        for s, c in parts:
            d.text((x, y + line * 118), s, font=fo, fill=c, stroke_width=9, stroke_fill=OLC); x += d.textlength(s, font=fo)
    return f

# ---------------- render loop ----------------
if __name__ == "__main__":
    only = sys.argv[1] if len(sys.argv) > 1 else None
    nfr = int(TOTAL * FPS)
    if only == "stills":
        for i, (name, a, b) in enumerate(scenes):
            tm = (a + b) / 2
            fr, sy = render(name, tm, tm - a, b - a)
            fr = fr.copy()
            if sy: subtitles(fr, tm, sy)
            fr.convert("RGB").resize((360, 640)).save(f"/home/claude/stills/{i:02d}_{name}.jpg")
        sys.exit()
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "/home/claude/video_noaudio.mp4"], stdin=subprocess.PIPE)
    prev = None
    for fi in range(nfr):
        t = fi / FPS
        for name, a, b in scenes:
            if a <= t < b: break
        fr, sy = render(name, t, t - a, b - a)
        fr = fr.copy()
        # short fade-in from black at scene start (except hard cuts)
        if name not in ("slam", "monster", "rule1", "rule2") and t - a < 0.18 and t > 0.2:
            dark(fr, 1 - (t - a) / 0.18)
        if t < 0.4: dark(fr, 1 - t / 0.4)
        if sy: subtitles(fr, t, sy)
        p.stdin.write(fr.convert("RGB").tobytes())
        if fi % 300 == 0: print(fi, "/", nfr, flush=True)
    p.stdin.close(); p.wait()
    print("done", TOTAL)
