import math, random, os
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageFont, ImageOps
import build2 as A
import build as B
W, H = 1080, 1920
OUT = "/home/claude/variants"; os.makedirs(OUT, exist_ok=True)
F = lambda s, w="Black": B.font(s, w)
CAV = lambda s: (lambda f: (f.set_variation_by_name("Bold"), f)[1])(ImageFont.truetype("/home/claude/fonts/Caveat.ttf", s))
MARCK = lambda s: ImageFont.truetype("/home/claude/fonts/MarckScript-Regular.ttf.ttf", s)
MONO = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", s)
OL = (43, 36, 32); RED = (226, 44, 44); GREEN = (52, 186, 100)
BAD = A.mk_illus("r1bad"); GOOD = A.mk_illus("r1good")
L1, L2 = "После полуночи печь не топить.", "Даже если очень холодно."

def sub(img, words, y=1560):
    d = ImageDraw.Draw(img); sz = 88
    while True:
        f = F(sz); tw = sum(d.textlength(w + " ", font=f) for w, _ in words) - d.textlength(" ", font=f)
        if tw < 980 or sz < 50: break
        sz -= 4
    x = W / 2 - tw / 2
    for w, r in words:
        d.text((x, y), w, font=f, fill=RED if r else (255, 255, 255), stroke_width=9, stroke_fill=OL); x += d.textlength(w + " ", font=f)

def ctext(d, y, t, f, fill, **kw):
    d.text((W / 2 - d.textlength(t, font=f) / 2, y), t, font=f, fill=fill, **kw)

def shadow(img, im, xy, off=14, blur=12, a=150):
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.putalpha(im.getchannel("A").point(lambda v: v * a // 255))
    big = Image.new("RGBA", (im.width + 60, im.height + 60), (0, 0, 0, 0)); big.alpha_composite(sh, (30, 30))
    big = big.filter(ImageFilter.GaussianBlur(blur)); img.alpha_composite(big, (xy[0] - 30 + off, xy[1] - 30 + off)); img.alpha_composite(im, xy)

def bigx(d, cx, cy, r=60, w=18):
    for ww, c in ((w + 12, OL), (w, RED)):
        d.line((cx - r, cy - r, cx + r, cy + r), fill=c, width=ww); d.line((cx - r, cy + r, cx + r, cy - r), fill=c, width=ww)
def tick(d, cx, cy, r=46):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=GREEN, outline=(255, 255, 255), width=7)
    d.line((cx - 22, cy + 2, cx - 6, cy + 18, cx + 24, cy - 16), fill=(255, 255, 255), width=11, joint="curve")

# ---------------- 1. Wooden board ----------------
def v1():
    bg = ImageEnhance.Brightness(A.BG_INT.filter(ImageFilter.GaussianBlur(3))).enhance(0.55).copy()
    bg.alpha_composite(Image.new("RGBA", (W, H), (30, 10, 0, 60)))
    d = ImageDraw.Draw(bg)
    # board
    bw, bh = 940, 430
    bd = Image.new("RGBA", (bw, bh), (0, 0, 0, 0)); dd = ImageDraw.Draw(bd)
    for i in range(4):
        y = i * bh / 4
        dd.rectangle((0, y, bw, y + bh / 4), fill=(146, 98, 58) if i % 2 else (134, 89, 52), outline=OL, width=4)
        rr = random.Random(i)
        for _ in range(8):
            x = rr.uniform(10, bw - 140); yy = y + rr.uniform(14, bh / 4 - 14)
            dd.arc((x, yy - 8, x + rr.uniform(60, 140), yy + 8), 180, 360, fill=(104, 68, 38), width=2)
    for (x, y) in ((24, 24), (bw - 24, 24), (24, bh - 24), (bw - 24, bh - 24)):
        dd.ellipse((x - 10, y - 10, x + 10, y + 10), fill=(120, 120, 128), outline=OL, width=3)
    # burnt number brand
    dd.ellipse((bw / 2 - 70, 28, bw / 2 + 70, 168), fill=(40, 22, 14), outline=(255, 120, 40), width=6)
    fn = F(110); dd.text((bw / 2 - dd.textlength("1", font=fn) / 2, 34), "1", font=fn, fill=(255, 150, 60))
    ft = F(34); dd.text((bw / 2 - dd.textlength("ПРАВИЛО", font=ft) / 2, 176), "ПРАВИЛО", font=ft, fill=(40, 22, 14))
    fm = MARCK(64)
    for i, l in enumerate((L1, L2)):
        dd.text((bw / 2 - dd.textlength(l, font=fm) / 2 + 2, 234 + i * 86 + 2), l, font=fm, fill=(60, 30, 14, 120))
        dd.text((bw / 2 - dd.textlength(l, font=fm) / 2, 234 + i * 86), l, font=fm, fill=(36, 18, 10))
    dd.line((330, 316, 760, 312), fill=(200, 30, 30), width=6)
    bd = bd.rotate(-1.5, expand=True, resample=Image.BICUBIC)
    shadow(bg, bd, (int(W / 2 - bd.width / 2), 120), 16, 16, 180)
    # photos on nails
    for i, (im, good, ang) in enumerate(((BAD, False, -5), (GOOD, True, 4))):
        ph = Image.new("RGBA", (470, 590), (246, 242, 232, 255)); pd = ImageDraw.Draw(ph)
        ph.paste(im.resize((430, 470)), (20, 20))
        pd.text((235 - pd.textlength("НЕЛЬЗЯ" if not good else "МОЖНО", font=MARCK(54)) / 2, 500), "НЕЛЬЗЯ" if not good else "МОЖНО", font=MARCK(54), fill=RED if not good else (30, 140, 70))
        if good: tick(pd, 390, 420)
        else: bigx(pd, 330, 360, 54)
        ph = ph.rotate(ang, expand=True, resample=Image.BICUBIC)
        x = 40 + i * 520; shadow(bg, ph, (x, 640), 14, 12, 170)
        d = ImageDraw.Draw(bg); nx = x + ph.width // 2
        d.ellipse((nx - 12, 652, nx + 12, 676), fill=(150, 150, 160), outline=OL, width=3)
    sub(bg, [("ПОСЛЕ", False), ("ПОЛУНОЧИ", False), ("ПЕЧЬ", True)])
    return bg

# ---------------- 2. Radio LCD ----------------
def v2():
    bg = Image.new("RGBA", (W, H), (14, 16, 18, 255)); d = ImageDraw.Draw(bg)
    # radio body
    d.rounded_rectangle((40, 80, 1040, 1420), radius=60, fill=(48, 52, 56), outline=OL, width=8)
    for i in range(9): d.line((120, 120 + i * 14, 400, 120 + i * 14), fill=(28, 30, 33), width=6)
    d.ellipse((880, 110, 990, 220), fill=(70, 74, 78), outline=OL, width=6); d.line((935, 165, 965, 135), fill=(200, 200, 200), width=6)
    # LCD
    lx0, ly0, lx1, ly1 = 90, 260, 990, 640
    d.rounded_rectangle((lx0, ly0, lx1, ly1), radius=20, fill=(150, 196, 110), outline=OL, width=6)
    lcd = Image.new("RGBA", (lx1 - lx0, ly1 - ly0), (0, 0, 0, 0)); ld = ImageDraw.Draw(lcd)
    for y in range(0, ly1 - ly0, 6): ld.line((0, y, lx1 - lx0, y), fill=(0, 40, 0, 26))
    fm = MONO(34); fbig = MONO(70)
    ld.text((30, 24), "CH 27.150  ▮▮▮▯", font=fm, fill=(30, 60, 20))
    ld.text((30, 74), "ПРАВИЛО №1", font=fbig, fill=(20, 50, 14))
    ld.text((30, 180), "ПОСЛЕ ПОЛУНОЧИ ПЕЧЬ", font=MONO(46), fill=(20, 50, 14))
    ld.text((30, 236), "НЕ ТОПИТЬ.", font=MONO(46), fill=(160, 20, 20))
    ld.text((30, 292), "ДАЖЕ ЕСЛИ ОЧЕНЬ ХОЛОДНО_", font=MONO(40), fill=(20, 50, 14))
    bg.alpha_composite(lcd, (lx0, ly0))
    # two mini screens as cards
    for i, (im, good) in enumerate(((BAD, False), (GOOD, True))):
        x0 = 90 + i * 460; y0 = 700
        d.rounded_rectangle((x0, y0, x0 + 440, y0 + 620), radius=24, fill=(20, 22, 24), outline=RED if not good else GREEN, width=8)
        sc = ImageOps.grayscale(im).convert("RGBA") if not good else im
        tint = Image.new("RGBA", im.size, (255, 40, 40, 70) if not good else (40, 255, 120, 40))
        s2 = Image.alpha_composite(sc, tint).resize((400, 494))
        bg.alpha_composite(s2, (x0 + 20, y0 + 20))
        dd = ImageDraw.Draw(bg)
        for y in range(y0 + 20, y0 + 514, 5): dd.line((x0 + 20, y, x0 + 420, y), fill=(0, 0, 0, 40))
        tag = "НЕЛЬЗЯ" if not good else "МОЖНО"
        dd.text((x0 + 220 - dd.textlength(tag, font=MONO(48)) / 2, y0 + 540), tag, font=MONO(48), fill=RED if not good else GREEN)
        if good: tick(dd, x0 + 360, y0 + 450)
        else: bigx(dd, x0 + 300, y0 + 380, 50)
    d = ImageDraw.Draw(bg); d.ellipse((500, 1340, 580, 1400), fill=(220, 40, 40), outline=OL, width=5)
    rr = random.Random(2)
    for _ in range(18):
        y = rr.uniform(0, H); d.line((0, y, W, y), fill=(255, 255, 255, rr.randint(6, 22)), width=rr.randint(1, 3))
    sub(bg, [("ПЕЧЬ", True), ("НЕ", False), ("ТОПИТЬ.", False)])
    return bg

# ---------------- 3. Ranger notebook ----------------
def v3():
    bg = ImageEnhance.Brightness(A.BG_NIGHT.filter(ImageFilter.GaussianBlur(10))).enhance(0.6).copy()
    pg = Image.new("RGBA", (980, 1380), (0, 0, 0, 0)); pd = ImageDraw.Draw(pg)
    pd.rounded_rectangle((0, 0, 979, 1379), radius=24, fill=(240, 232, 208), outline=OL, width=6)
    for i in range(1, 22): pd.line((40, 60 + i * 60, 940, 60 + i * 60), fill=(170, 190, 215), width=2)
    pd.line((120, 0, 120, 1380), fill=(220, 120, 120), width=3)
    for i in range(14): pd.ellipse((30 + i * 68, -18, 62 + i * 68, 22), fill=(60, 60, 66), outline=OL, width=4)
    # pine doodles + map path
    for k in range(5):
        x, y = 760 + (k % 3) * 50, 1180 + (k // 3) * 60
        pd.polygon([(x, y - 40), (x + 22, y), (x - 22, y)], outline=(60, 90, 60), width=3)
    pd.line((140, 1250, 300, 1200, 480, 1260, 700, 1210), fill=(180, 40, 40), width=4, joint="curve")
    # stamp
    st = Image.new("RGBA", (460, 140), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
    sd.rounded_rectangle((6, 6, 454, 134), radius=16, outline=(200, 30, 40, 230), width=8)
    sd.text((230 - sd.textlength("ПРАВИЛО №1", font=F(64)) / 2, 26), "ПРАВИЛО №1", font=F(64), fill=(200, 30, 40, 230))
    st = st.rotate(-6, expand=True, resample=Image.BICUBIC); pg.alpha_composite(st, (150, 70))
    fc = CAV(80); ink = (30, 46, 120)
    pd.text((150, 250), "После полуночи", font=fc, fill=ink)
    pd.text((150, 340), "печь не топить.", font=fc, fill=ink)
    pd.line((150, 440, 640, 436), fill=(200, 30, 40), width=7)
    pd.text((150, 450), "Даже если очень холодно.", font=fc, fill=ink)
    pd.text((640, 560), "— Дед", font=CAV(70), fill=ink)
    # clipped photos with stamps
    for i, (im, good, ang) in enumerate(((BAD, False, -4), (GOOD, True, 5))):
        ph = Image.new("RGBA", (400, 470), (250, 250, 246, 255)); hd = ImageDraw.Draw(ph)
        ph.paste(im.resize((360, 400)), (20, 20))
        tag = "НЕЛЬЗЯ" if not good else "МОЖНО"; col = (210, 30, 40) if not good else (30, 150, 70)
        s2 = Image.new("RGBA", (300, 100), (0, 0, 0, 0)); s2d = ImageDraw.Draw(s2)
        s2d.rounded_rectangle((4, 4, 296, 96), radius=12, outline=col + (220,), width=7)
        s2d.text((150 - s2d.textlength(tag, font=F(54)) / 2, 16), tag, font=F(54), fill=col + (220,))
        s2 = s2.rotate(14 if good else -12, expand=True, resample=Image.BICUBIC)
        ph.alpha_composite(s2, (60, 260))
        ph = ph.rotate(ang, expand=True, resample=Image.BICUBIC)
        x = 150 + i * 400; shadow(pg, ph, (x, 640), 10, 10, 140)
        hd2 = ImageDraw.Draw(pg); cx = x + ph.width // 2
        hd2.rounded_rectangle((cx - 16, 610, cx + 16, 700), radius=14, outline=(150, 150, 160), width=7)
    pg = pg.rotate(1.5, expand=True, resample=Image.BICUBIC)
    shadow(bg, pg, (int(W / 2 - pg.width / 2), 60), 18, 18, 190)
    sub(bg, [("ДАЖЕ", False), ("ЕСЛИ", False), ("ХОЛОДНО.", True)], 1600)
    return bg

# ---------------- 4. Black horror minimal ----------------
def v4():
    bg = Image.new("RGBA", (W, H), (6, 6, 8, 255)); d = ImageDraw.Draw(bg)
    fn = F(520)
    for dx, col in ((-14, (255, 0, 40, 160)), (14, (0, 200, 255, 110)), (0, (240, 240, 240, 255))):
        d.text((W / 2 - d.textlength("1", font=fn) / 2 + dx, -40), "1", font=fn, fill=col)
    for y in (150, 260, 330):
        bg.alpha_composite(bg.crop((0, y, W, y + 24)).transform((W, 24), Image.AFFINE, (1, 0, -30, 0, 1, 0)), (0, y))
    d = ImageDraw.Draw(bg)
    ctext(d, 560, "П Р А В И Л О", F(40, "ExtraBold"), (200, 40, 50))
    ctext(d, 640, "ПОСЛЕ ПОЛУНОЧИ", F(78), (255, 255, 255))
    ctext(d, 730, "ПЕЧЬ НЕ ТОПИТЬ.", F(78), RED)
    ctext(d, 836, "Даже если очень холодно.", F(46, "Bold"), (170, 170, 180))
    # split screen
    y0 = 960
    a = ImageOps.grayscale(BAD.resize((540, 666))).convert("RGBA"); a = Image.alpha_composite(a, Image.new("RGBA", a.size, (200, 0, 0, 90)))
    b = GOOD.resize((540, 666))
    bg.alpha_composite(a, (0, y0)); bg.alpha_composite(b, (540, y0))
    d = ImageDraw.Draw(bg)
    d.line((540, y0, 540, y0 + 666), fill=(255, 255, 255), width=8)
    d.rectangle((0, y0, 540, y0 + 70), fill=(0, 0, 0, 170)); d.rectangle((540, y0, 1080, y0 + 70), fill=(0, 0, 0, 170))
    d.text((24, y0 + 14), "✕ НЕЛЬЗЯ", font=F(40), fill=RED); d.text((564, y0 + 14), "✓ МОЖНО", font=F(40), fill=GREEN)
    sub(bg, [("ПЕЧЬ", True), ("НЕ", False), ("ТОПИТЬ.", False)], 1700)
    return bg

# ---------------- 5. Frost glass ----------------
def v5():
    bg = A.B.BG_WIN.filter(ImageFilter.GaussianBlur(6)).copy()
    bg = ImageEnhance.Brightness(bg).enhance(0.7)
    A.B.snow(bg, 3.0)
    def frost(w, h, rad=40):
        p = Image.new("RGBA", (w, h), (0, 0, 0, 0)); pd = ImageDraw.Draw(p)
        pd.rounded_rectangle((0, 0, w - 1, h - 1), radius=rad, fill=(210, 230, 255, 70), outline=(235, 245, 255, 230), width=5)
        rr = random.Random(w)
        for _ in range(18):
            x, y = rr.choice([(rr.uniform(0, 120), rr.uniform(0, h)), (rr.uniform(w - 120, w), rr.uniform(0, h)), (rr.uniform(0, w), rr.uniform(0, 80))])
            for k in range(5):
                an = rr.uniform(0, 6.28); ln = rr.uniform(14, 40)
                pd.line((x, y, x + ln * math.cos(an), y + ln * math.sin(an)), fill=(255, 255, 255, 150), width=2)
        return p
    panel = frost(960, 560); bg.alpha_composite(panel, (60, 110))
    d = ImageDraw.Draw(bg)
    # ice crystal badge
    cx, cy = 540, 200
    for k in range(6):
        an = math.radians(k * 60)
        d.line((cx, cy, cx + 90 * math.cos(an), cy + 90 * math.sin(an)), fill=(220, 240, 255), width=8)
    d.ellipse((cx - 60, cy - 60, cx + 60, cy + 60), fill=(80, 140, 220), outline=(255, 255, 255), width=6)
    ctext(d, cy - 54, "1", F(92), (255, 255, 255))
    ctext(d, 310, "ПРАВИЛО", F(44, "ExtraBold"), (220, 240, 255))
    fc = CAV(78)
    ctext(d, 380, "После полуночи печь не топить.", fc, (255, 255, 255), stroke_width=3, stroke_fill=(30, 50, 90))
    ctext(d, 478, "Даже если очень холодно.", fc, (190, 220, 255), stroke_width=3, stroke_fill=(30, 50, 90))
    d.line((420, 466, 822, 462), fill=(255, 80, 90), width=6)
    for i, (im, good) in enumerate(((BAD, False), (GOOD, True))):
        x0 = 60 + i * 500; y0 = 720
        fr = frost(460, 640, 30); bg.alpha_composite(fr, (x0, y0))
        imr = im.resize((420, 518))
        if not good: imr = Image.alpha_composite(imr, Image.new("RGBA", imr.size, (180, 220, 255, 60)))
        M = Image.new("L", imr.size, 0); ImageDraw.Draw(M).rounded_rectangle((0, 0, 419, 517), radius=20, fill=255)
        bg.paste(imr, (x0 + 20, y0 + 20), M)
        dd = ImageDraw.Draw(bg); tag = "НЕЛЬЗЯ" if not good else "МОЖНО"
        dd.text((x0 + 230 - dd.textlength(tag, font=F(46)) / 2, y0 + 560), tag, font=F(46), fill=(255, 110, 120) if not good else (140, 255, 180), stroke_width=4, stroke_fill=(20, 40, 80))
        if good: tick(dd, x0 + 370, y0 + 460)
        else: bigx(dd, x0 + 320, y0 + 400, 50)
    sub(bg, [("ПОСЛЕ", False), ("ПОЛУНОЧИ", True)])
    return bg

names = ["1_doska_lesnika", "2_ekran_racii", "3_bloknot_lesnika", "4_chernyy_horror", "5_led_i_sneg"]
ims = []
for n, fn in zip(names, (v1, v2, v3, v4, v5)):
    im = fn().convert("RGB"); im.save(f"{OUT}/variant_{n}.png"); ims.append(im)
g = Image.new("RGB", (5 * 540 + 4 * 30, 960 + 90), (20, 20, 24)); gd = ImageDraw.Draw(g)
for i, im in enumerate(ims):
    g.paste(im.resize((540, 960)), (i * 570, 90))
    gd.text((i * 570 + 270 - gd.textlength(str(i + 1), font=F(60)) / 2, 10), str(i + 1), font=F(60), fill=(255, 255, 255))
g.save(f"{OUT}/00_vse_varianty.jpg", quality=90)
print("ok")
