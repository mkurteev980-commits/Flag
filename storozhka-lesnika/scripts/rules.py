from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
import os
F = "/usr/share/fonts/opentype/inter/"
def font(sz, w="Black"): return ImageFont.truetype(F + f"Inter-{w}.otf", sz)
RED = (232, 52, 52); GREEN = (52, 186, 100); OLC = (43, 36, 32)
OUT = "/home/claude/rules"; os.makedirs(OUT, exist_ok=True)

BG = Image.open("/home/claude/bg2/02_komnata_pech_raciya.png").convert("RGBA")
BOY = Image.open("/home/claude/out2/03_vnuk.png").convert("RGBA")
BOY_CALM = Image.open("/home/claude/out2/03_vnuk_spokoen.png").convert("RGBA")
RADIO = Image.open("/home/claude/radio_big.png").convert("RGBA")

CW, CH = 940, 470          # card image area
CROP = (0, 640, 1080, 640 + int(1080 * CH / CW))   # stove + table zone

def scene_base():
    return BG.crop(CROP).resize((CW, CH), Image.LANCZOS)

def paste_boy(img, boy, x, scale=0.62):
    b = boy.resize((int(boy.width * scale), int(boy.height * scale)), Image.LANCZOS)
    img.alpha_composite(b, (x, 40))
    return b

def chip(d, xy, text, bg, fg=(255, 255, 255), size=30):
    f = font(size, "ExtraBold"); x, y = xy
    tw = d.textlength(text, font=f)
    d.rounded_rectangle((x, y, x + tw + 36, y + size + 22), radius=12, fill=bg, outline=OLC, width=4)
    d.text((x + 18, y + 8), text, font=f, fill=fg)

def big_x(d, cx, cy, r=60):
    for w, c in ((26, OLC), (16, RED)):
        d.line((cx - r, cy - r, cx + r, cy + r), fill=c, width=w)
        d.line((cx - r, cy + r, cx + r, cy - r), fill=c, width=w)

def check(d, cx, cy, r=46):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=GREEN, outline=(255, 255, 255), width=7)
    d.line((cx - 22, cy + 2, cx - 6, cy + 18, cx + 24, cy - 16), fill=(255, 255, 255), width=12, joint="curve")

def log_prop(img, x, y):
    L = Image.new("RGBA", (190, 70), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((10, 12, 170, 58), radius=22, fill=(150, 98, 60), outline=OLC, width=5)
    for i in range(4): d.line((30 + i * 30, 22, 60 + i * 30, 26), fill=(110, 70, 40), width=3)
    d.ellipse((140, 10, 186, 60), fill=(212, 160, 110), outline=OLC, width=5)
    d.ellipse((154, 24, 172, 46), outline=(150, 98, 60), width=3)
    img.alpha_composite(L.rotate(28, expand=True, resample=Image.BICUBIC), (x, y))

def blanket(img, x, y, w=330, h=330):
    B = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(B)
    cols = [(181, 71, 58), (63, 107, 76), (217, 164, 65), (75, 106, 160), (140, 90, 143), (199, 122, 58)]
    k = 0
    for r in range(0, h, 46):
        for c in range(0, w, 46):
            d.rectangle((c, r, c + 46, r + 46), fill=cols[k % 6], outline=OLC, width=3); k += 5
    M = Image.new("L", (w, h), 0); md = ImageDraw.Draw(M)
    pts = [(w * .28, 0), (w * .72, 0), (w * .98, h * .9), (w * .5, h), (w * .02, h * .9)]
    md.polygon(pts, fill=255)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0)); out.paste(B, (0, 0), M)
    od = ImageDraw.Draw(out); od.polygon(pts, outline=OLC, width=6)
    od.line((w * .5, h * .12, w * .5, h * .95), fill=OLC, width=4)
    img.alpha_composite(out, (x, y))

def bubble(img, x, y, text):
    d = ImageDraw.Draw(img); f = font(30, "ExtraBold")
    tw = d.textlength(text, font=f)
    d.rounded_rectangle((x, y, x + tw + 40, y + 62), radius=26, fill=(255, 255, 255), outline=OLC, width=4)
    d.polygon([(x + 30, y + 58), (x + 14, y + 92), (x + 60, y + 58)], fill=(255, 255, 255), outline=OLC)
    d.line((x + 30, y + 60, x + 14, y + 92, x + 60, y + 60), fill=OLC, width=4)
    d.text((x + 20, y + 13), text, font=f, fill=OLC)

def card(canvas, y, scene, title, tag, good):
    col = GREEN if good else RED
    x0 = 70; w = CW + 20
    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle((x0 - 6, y - 6, x0 + w + 6, y + 80 + CH + 16), radius=30, fill=col, outline=OLC, width=5)
    d.text((x0 + 26, y + 18), title, font=font(36, "ExtraBold"), fill=(255, 255, 255))
    tf = font(28, "ExtraBold"); tw = d.textlength(tag, font=tf)
    d.rounded_rectangle((x0 + w - tw - 64, y + 16, x0 + w - 20, y + 62), radius=10, fill=(255, 255, 255))
    d.text((x0 + w - tw - 42, y + 22), tag, font=tf, fill=col)
    M = Image.new("L", (CW, CH), 0); ImageDraw.Draw(M).rounded_rectangle((0, 0, CW, CH), radius=20, fill=255)
    canvas.paste(scene, (x0 + 10, y + 78), M)
    d.rounded_rectangle((x0 + 10, y + 78, x0 + 10 + CW, y + 78 + CH), radius=20, outline=OLC, width=4)

def caption(canvas, words, y):
    d = ImageDraw.Draw(canvas); f = font(74, "Black")
    lines = words
    for li, line in enumerate(lines):
        total = sum(d.textlength(t + " ", font=f) for t, _ in line)
        x = (1080 - total) / 2
        for t, red in line:
            d.text((x, y + li * 88), t, font=f, fill=RED if red else (255, 255, 255), stroke_width=7, stroke_fill=OLC)
            x += d.textlength(t + " ", font=f)

def compose(num, bad_scene, bad_title, good_scene, good_title, cap, name):
    bg = BG.copy().filter(ImageFilter.GaussianBlur(10))
    bg = ImageEnhance.Brightness(bg).enhance(0.42)
    tint = Image.new("RGBA", bg.size, (60, 10, 14, 90)); bg.alpha_composite(tint)
    d = ImageDraw.Draw(bg)
    f = font(46, "Black"); t = f"ПРАВИЛО {num}"; tw = d.textlength(t, font=f)
    d.rounded_rectangle((540 - tw / 2 - 34, 210, 540 + tw / 2 + 34, 290), radius=24, fill=(30, 14, 16), outline=(240, 90, 120), width=6)
    d.text((540 - tw / 2, 222), t, font=f, fill=(255, 255, 255))
    bg.convert('RGB').save(f'{OUT}/{name}_base.png')
    card(bg, 330, bad_scene, bad_title, "НЕЛЬЗЯ", False)
    card(bg, 330 + CH + 130, good_scene, good_title, "МОЖНО", True)
    bg.convert('RGB').save(f'{OUT}/{name}_nocap.png')
    caption(bg, cap, 1560)
    bg.convert("RGB").save(f"{OUT}/{name}.png")

# ---------- Rule 1 ----------
s = scene_base(); paste_boy(s, BOY, 250)
log_prop(s, 370, 370)
d = ImageDraw.Draw(s); chip(d, (620, 40), "00:15", (30, 30, 36), (255, 90, 90), 40)
big_x(d, 850, 110)
bad1 = s

s = scene_base()
s = ImageEnhance.Brightness(s).enhance(0.9)
# close stove mouth: draw iron door over fire area
d = ImageDraw.Draw(s)
sx = CW / 1080
fx0, fy0, fx1, fy1 = 44 * sx, (952 - CROP[1]) * sx, 236 * sx, (1124 - CROP[1]) * sx
d.rectangle((fx0, fy0, fx1, fy1), fill=(58, 58, 62), outline=OLC, width=5)
d.ellipse(((fx0 + fx1) / 2 - 10, (fy0 + fy1) / 2 - 10, (fx0 + fx1) / 2 + 10, (fy0 + fy1) / 2 + 10), fill=(140, 140, 140), outline=OLC, width=3)
paste_boy(s, BOY_CALM, 250); blanket(s, 338, 318, 320, 160)
d = ImageDraw.Draw(s); chip(d, (560, 60), "ОДЕЯЛО", GREEN, size=34); check(d, 860, 100)
good1 = s
compose(1, bad1, "ПОДКИНУТЬ ДРОВ ПОСЛЕ 00:00", good1, "УКУТАТЬСЯ В ОДЕЯЛО",
        [[("ПЕЧЬ", True), ("ПОСЛЕ", False), ("ПОЛУНОЧИ", False)], [("НЕ", False), ("ТОПЯТ.", False)]], "pravilo_1_pech")

# ---------- Rule 2 ----------
s = scene_base(); paste_boy(s, BOY, 230)
r = RADIO.resize((int(RADIO.width * .42), int(RADIO.height * .42)), Image.LANCZOS)
s.alpha_composite(r, (575, 170))
d = ImageDraw.Draw(s); d.ellipse((598, 330, 650, 382), fill=(192, 57, 47), outline=OLC, width=4)  # mitten holding
bubble(s, 250, 20, "Деда, ты где?"); big_x(d, 860, 110)
bad2 = s

s = scene_base(); paste_boy(s, BOY_CALM, 160)
d = ImageDraw.Draw(s)
# radio on table is at ~ (880..1040, 984..1120) in 2x bg -> scene coords
rx = 880 * sx; ry = (984 - CROP[1]) * sx
d.rectangle((rx + 14, ry + 88 * sx, rx + 136 * sx, ry + 110 * sx), fill=(40, 44, 40))
chip(d, (int(rx) - 60, int(ry) - 120), "ВЫКЛ", GREEN, size=34)
d.line((int(rx) + 10, int(ry) - 56, int(rx) + 50, int(ry) - 4), fill=OLC, width=5)
check(d, 860, 90)
good2 = s
compose(2, bad2, "ОТВЕТИТЬ ПО РАЦИИ", good2, "ВЫКЛЮЧИТЬ РАЦИЮ",
        [[("РАЦИИ", False), ("НЕ", False), ("ОТВЕЧАЮТ.", False)], [("ДАЖЕ", True), ("ДЕДУ.", True)]], "pravilo_2_raciya")
print("ok")
