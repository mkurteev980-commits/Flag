import os

OL = "#2b2420"   # outline
SW = 4
SKIN = "#f6cfa6"
SKIN_SH = "#e9b48a"
BLUSH = "#f3a593"

def svg(w, h, body, bg=None):
    b = f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f'<g stroke="{OL}" stroke-width="{SW}" stroke-linejoin="round" stroke-linecap="round">{b}{body}</g></svg>')

# ---------- shared parts ----------
def eyes(cx, cy, r=21, gap=26, look=(3, 0), pupil=7, worried=True, wide=False):
    s = ""
    for side in (-1, 1):
        x = cx + side * gap
        s += f'<circle cx="{x}" cy="{cy}" r="{r}" fill="#fff"/>'
        s += f'<circle cx="{x+look[0]}" cy="{cy+look[1]}" r="{pupil}" fill="{OL}" stroke="none"/>'
        if wide:
            s += f'<circle cx="{x+look[0]}" cy="{cy+look[1]}" r="{pupil+5}" fill="none" stroke="{OL}" stroke-width="2"/>'
    if worried:
        s += f'<path d="M{cx-gap-14} {cy-r-10} L{cx-gap+12} {cy-r-16}" stroke-width="6"/>'
        s += f'<path d="M{cx+gap-12} {cy-r-16} L{cx+gap+14} {cy-r-10}" stroke-width="6"/>'
    return s

def glasses(cx, cy, r=24, gap=26):
    s = ""
    for side in (-1, 1):
        s += f'<circle cx="{cx+side*gap}" cy="{cy}" r="{r}" fill="none" stroke-width="4"/>'
    s += f'<path d="M{cx-gap+r} {cy} L{cx+gap-r} {cy}" fill="none"/>'
    return s

def boy_body(sweater, jeans, shoes="#b9bec4", torso_w=150, top=262, torso_h=200, leg_h=215, pattern=None,
             arm_color=None, sleeve_cuff=None, x=200):
    arm_color = arm_color or sweater
    L = x - torso_w / 2
    s = ""
    # legs
    lt = top + torso_h - 20
    for lx in (x - 48, x + 6):
        s += f'<rect x="{lx}" y="{lt}" width="42" height="{leg_h}" rx="6" fill="{jeans}"/>'
    # shoes
    fy = lt + leg_h
    s += f'<ellipse cx="{x-30}" cy="{fy+4}" rx="34" ry="14" fill="{shoes}"/>'
    s += f'<ellipse cx="{x+30}" cy="{fy+4}" rx="34" ry="14" fill="{shoes}"/>'
    # arms
    for side in (-1, 1):
        ax = L - 26 if side < 0 else L + torso_w - 4
        s += f'<rect x="{ax}" y="{top+14}" width="30" height="{torso_h-24}" rx="14" fill="{arm_color}"/>'
        if sleeve_cuff:
            s += f'<rect x="{ax}" y="{top+torso_h-28}" width="30" height="16" rx="5" fill="{sleeve_cuff}"/>'
        s += f'<circle cx="{ax+15}" cy="{top+torso_h-2}" r="15" fill="{SKIN}"/>'
    # torso
    s += f'<rect x="{L}" y="{top}" width="{torso_w}" height="{torso_h}" rx="26" fill="{sweater}"/>'
    if pattern:
        s += pattern(L, top, torso_w, torso_h)
    return s

def head(cx, cy, rx=62, ry=74):
    s = f'<ellipse cx="{cx-rx+2}" cy="{cy+8}" rx="12" ry="17" fill="{SKIN}"/>'
    s += f'<ellipse cx="{cx+rx-2}" cy="{cy+8}" rx="12" ry="17" fill="{SKIN}"/>'
    s += f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{SKIN}"/>'
    return s

def neck(cx, y, w=34, h=30):
    return f'<rect x="{cx-w/2}" y="{y}" width="{w}" height="{h}" fill="{SKIN}"/>'

def mouth_o(cx, cy, r=8):
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{r*0.8}" ry="{r}" fill="#7a2f2a"/>'

def mouth_line(cx, cy, w=16):
    return f'<path d="M{cx-w} {cy} L{cx+w} {cy}" fill="none" stroke-width="3.5"/>'

def nose(cx, cy):
    return f'<path d="M{cx-2} {cy-10} Q{cx+10} {cy} {cx-4} {cy+6}" fill="none" stroke-width="3.5"/>'

def blush(cx, cy, gap=44):
    return (f'<ellipse cx="{cx-gap}" cy="{cy}" rx="11" ry="6" fill="{BLUSH}" stroke="none" opacity=".7"/>'
            f'<ellipse cx="{cx+gap}" cy="{cy}" rx="11" ry="6" fill="{BLUSH}" stroke="none" opacity=".7"/>')

# ---------- patterns ----------
def diamond_band(L, top, w, h, base_y=None, col="#ffffff"):
    y = top + 58 if base_y is None else base_y
    s = f'<rect x="{L}" y="{y-14}" width="{w}" height="28" fill="#1f5b5f" stroke="none"/>'
    n = 7
    step = w / n
    for i in range(n):
        x = L + step * i + step / 2
        s += f'<path d="M{x} {y-9} L{x+8} {y} L{x} {y+9} L{x-8} {y} Z" fill="{col}" stroke="none"/>'
    s += f'<path d="M{L+2} {y-14} H{L+w-2} M{L+2} {y+14} H{L+w-2}" stroke-width="2" fill="none"/>'
    # collar
    s += f'<rect x="{L+w/2-34}" y="{top-6}" width="68" height="18" rx="8" fill="#2f7a7d"/>'
    return s

def puffer(col, dark):
    def p(L, top, w, h):
        s = ""
        for i in range(1, 5):
            y = top + h * i / 5
            s += f'<path d="M{L+6} {y} Q{L+w/2} {y+6} {L+w-6} {y}" fill="none" stroke="{dark}" stroke-width="3"/>'
        s += f'<path d="M{L+w/2} {top+10} V{top+h-6}" fill="none" stroke="{dark}" stroke-width="3"/>'
        s += f'<rect x="{L+w/2-30}" y="{top-8}" width="60" height="22" rx="9" fill="{col}"/>'
        return s
    return p

def pajama(L, top, w, h):
    s = ""
    for i in range(1, 6):
        x = L + w * i / 6
        s += f'<path d="M{x} {top+6} V{top+h-4}" stroke="#9bbbe0" stroke-width="3" fill="none"/>'
    for i in range(5):
        s += f'<circle cx="{L+w/2-12}" cy="{top+30+i*32}" r="5" fill="#fff" stroke-width="2"/>'
    s += f'<path d="M{L+w/2-34} {top} L{L+w/2-12} {top+26} L{L+w/2+12} {top} " fill="{SKIN}" stroke-width="3"/>'
    s += f'<rect x="{L}" y="{top+h-26}" width="{w}" height="14" fill="#a9c6ea" stroke-width="2"/>'
    return s

def hair_brown(cx, cy):
    c = "#6b4a33"
    return (f'<path d="M{cx-64} {cy+4} Q{cx-70} {cy-78} {cx} {cy-80} Q{cx+70} {cy-78} {cx+64} {cy+2} '
            f'Q{cx+52} {cy-34} {cx+30} {cy-42} Q{cx+18} {cy-24} {cx+6} {cy-40} Q{cx-10} {cy-24} {cx-22} {cy-42} '
            f'Q{cx-44} {cy-30} {cx-64} {cy+4} Z" fill="{c}"/>')

def hair_blond(cx, cy):
    c = "#e3b65c"
    s = (f'<path d="M{cx-60} {cy+10} Q{cx-66} {cy-74} {cx} {cy-76} Q{cx+66} {cy-74} {cx+60} {cy+8} '
         f'L{cx+44} {cy-30} L{cx+34} {cy-14} L{cx+22} {cy-36} L{cx+8} {cy-16} L{cx-6} {cy-38} '
         f'L{cx-20} {cy-16} L{cx-34} {cy-36} L{cx-46} {cy-12} Z" fill="{c}"/>')
    return s

def beanie(cx, cy, col, band):
    return (f'<path d="M{cx-64} {cy-20} Q{cx-60} {cy-100} {cx} {cy-102} Q{cx+60} {cy-100} {cx+64} {cy-20} Z" fill="{col}"/>'
            f'<rect x="{cx-68}" y="{cy-40}" width="136" height="26" rx="10" fill="{band}"/>'
            f'<circle cx="{cx}" cy="{cy-108}" r="16" fill="#f4f4f4"/>')

# ---------- characters ----------
def older_brother_home():
    cx, cy = 200, 170
    s = boy_body("#2f7a7d", "#253247", pattern=diamond_band)
    s += neck(cx, 228)
    s += head(cx, cy)
    s += hair_brown(cx, cy)
    s += eyes(cx, cy + 4)
    s += nose(cx, cy + 34) + mouth_o(cx + 2, cy + 56) + blush(cx, cy + 36)
    return svg(400, 720, s)

def older_brother_winter():
    cx, cy = 200, 170
    s = boy_body("#3c5f9e", "#1f2a3d", shoes="#3a3a3f",
                 pattern=puffer("#3c5f9e", "#294478"), torso_w=164)
    s += neck(cx, 228)
    s += head(cx, cy)
    s += beanie(cx, cy + 4, "#c8323a", "#e0e0e0")
    s += eyes(cx, cy + 10, worried=False)
    s += glasses(cx, cy + 10)
    s += nose(cx, cy + 40) + mouth_o(cx + 2, cy + 60, 7)
    return svg(400, 720, s)

def younger_brother_winter():
    cx, cy = 160, 150
    s = boy_body("#e05a2b", "#223150", shoes="#3a3a3f", pattern=puffer("#e05a2b", "#b03f1a"),
                 torso_w=130, top=222, torso_h=150, leg_h=150, x=160)
    s += neck(cx, 196, 28, 30)
    s += head(cx, cy, 54, 62)
    s += beanie(cx, cy + 6, "#3d74b8", "#2c5a94")
    s += eyes(cx, cy + 8, r=17, gap=22, worried=False, pupil=6)
    s += glasses(cx, cy + 8, r=20, gap=22)
    s += mouth_o(cx, cy + 46, 7)
    return svg(320, 560, s)

def tema_pajamas():
    cx, cy = 160, 150
    s = boy_body("#b9d2f0", "#b9d2f0", shoes="#9bbbe0", pattern=pajama,
                 torso_w=130, top=222, torso_h=150, leg_h=150, x=160, sleeve_cuff="#a9c6ea")
    # stripes on legs
    for lx in (160 - 48 + 14, 160 - 48 + 28, 160 + 6 + 14, 160 + 6 + 28):
        s += f'<path d="M{lx} 360 V{352+150}" stroke="#9bbbe0" stroke-width="3" fill="none"/>'
    s += neck(cx, 196, 28, 30)
    s += head(cx, cy, 54, 62)
    s += hair_blond(cx, cy)
    s += eyes(cx, cy + 8, r=17, gap=22, pupil=6)
    s += glasses(cx, cy + 8, r=20, gap=22)
    s += mouth_line(cx, cy + 44, 9) + blush(cx, cy + 30, 38)
    return svg(320, 560, s)

def scarf_pattern(cx, top, w, h, col="#e9b7b1"):
    s = ""
    for row in range(6):
        for c in range(-4, 5):
            x = cx + c * 22 + (11 if row % 2 else 0)
            y = top + 14 + row * 22
            s += (f'<g stroke="none" fill="{col}"><circle cx="{x}" cy="{y-4}" r="2.6"/><circle cx="{x}" cy="{y+4}" r="2.6"/>'
                  f'<circle cx="{x-4}" cy="{y}" r="2.6"/><circle cx="{x+4}" cy="{y}" r="2.6"/></g>')
    return s

def grandma(creepy=False):
    cx, cy = 200, 170
    s = ""
    # legs (gray felt boots / stockings)
    for lx in (cx - 46, cx + 8):
        s += f'<rect x="{lx}" y="470" width="38" height="160" rx="6" fill="#b7b9bb"/>'
    s += f'<ellipse cx="{cx-28}" cy="634" rx="32" ry="13" fill="#c8cacc"/>'
    s += f'<ellipse cx="{cx+28}" cy="634" rx="32" ry="13" fill="#c8cacc"/>'
    # dress (green with dots)
    s += '<defs><pattern id="dots" width="14" height="14" patternUnits="userSpaceOnUse">' \
         '<rect width="14" height="14" fill="#3f6b4c" stroke="none"/><circle cx="7" cy="7" r="2" fill="#9cc7a4" stroke="none"/></pattern>' \
         '<clipPath id="scarfclip"><path d="M%d %d Q%d %d %d %d Q%d %d %d %d L%d %d Q%d %d %d %d Z"/></clipPath></defs>' % (
             cx - 82, cy + 70, cx - 92, cy - 110, cx, cy - 112, cx + 92, cy - 110, cx + 82, cy + 70,
             cx + 60, cy + 120, cx, cy + 140, cx - 60, cy + 120)
    s += f'<path d="M{cx-78} 270 L{cx+78} 270 L{cx+96} 490 Q{cx} 506 {cx-96} 490 Z" fill="url(#dots)"/>'
    # brown vest
    s += f'<path d="M{cx-80} 268 L{cx-30} 268 L{cx-30} 440 L{cx-90} 440 Z" fill="#6a4a35"/>'
    s += f'<path d="M{cx+80} 268 L{cx+30} 268 L{cx+30} 440 L{cx+90} 440 Z" fill="#6a4a35"/>'
    # arms
    for side in (-1, 1):
        ax = cx - 112 if side < 0 else cx + 84
        s += f'<rect x="{ax}" y="282" width="28" height="170" rx="13" fill="#5b3f2d"/>'
        s += f'<circle cx="{ax+14}" cy="458" r="14" fill="{SKIN}"/>'
    # headscarf back + tail
    s += f'<path d="M{cx-82} {cy+70} Q{cx-92} {cy-110} {cx} {cy-112} Q{cx+92} {cy-110} {cx+82} {cy+70} Q{cx+60} {cy+120} {cx} {cy+140} Q{cx-60} {cy+120} {cx-82} {cy+70} Z" fill="#8f2e3a"/>'
    s += f'<g clip-path="url(#scarfclip)">{scarf_pattern(cx, cy-110, 0, 0)}</g>'
    # face
    fy = cy + 6
    s += f'<ellipse cx="{cx}" cy="{fy}" rx="58" ry="70" fill="{"#e9dccd" if creepy else "#f1d3b8"}"/>'
    # scarf front rim
    s += f'<path d="M{cx-60} {fy-30} Q{cx} {fy-104} {cx+60} {fy-30}" fill="none" stroke="#8f2e3a" stroke-width="14"/>'
    s += f'<path d="M{cx-66} {fy-28} Q{cx} {fy-112} {cx+66} {fy-28}" fill="none" stroke-width="3"/>'
    # gray hair fringe
    s += f'<path d="M{cx-48} {fy-34} Q{cx} {fy-70} {cx+48} {fy-34} Q{cx} {fy-50} {cx-48} {fy-34} Z" fill="#c9c6c2" stroke-width="3"/>'
    # wrinkles
    s += f'<path d="M{cx-22} {fy-28} Q{cx} {fy-32} {cx+22} {fy-28}" fill="none" stroke-width="2"/>'
    if creepy:
        for side in (-1, 1):
            x = cx + side * 24
            s += f'<ellipse cx="{x}" cy="{fy-2}" rx="17" ry="14" fill="#fff"/>'
            s += f'<circle cx="{x}" cy="{fy-2}" r="5" fill="{OL}" stroke="none"/>'
            s += f'<circle cx="{x}" cy="{fy-2}" r="10" fill="none" stroke-width="2"/>'
            s += f'<path d="M{x-18} {fy-20} Q{x} {fy-26} {x+18} {fy-20}" fill="none" stroke-width="5"/>'
            s += f'<path d="M{x-14} {fy+16} Q{x} {fy+20} {x+14} {fy+16}" fill="none" stroke-width="2"/>'
        s += f'<path d="M{cx-2} {fy+6} Q{cx+10} {fy+22} {cx-4} {fy+26}" fill="none" stroke-width="3"/>'
        # huge grin with teeth
        s += f'<path d="M{cx-40} {fy+34} Q{cx} {fy+68} {cx+40} {fy+34} Q{cx} {fy+46} {cx-40} {fy+34} Z" fill="#f4f1e6"/>'
        for i in range(-3, 4):
            s += f'<path d="M{cx+i*10} {fy+42} V{fy+56}" stroke-width="2" fill="none"/>'
        s += f'<path d="M{cx-36} {fy+44} Q{cx} {fy+56} {cx+36} {fy+44}" stroke-width="2" fill="none"/>'
    else:
        for side in (-1, 1):
            x = cx + side * 24
            s += f'<ellipse cx="{x}" cy="{fy-2}" rx="15" ry="12" fill="#fff"/>'
            s += f'<path d="M{x-16} {fy-4} Q{x} {fy-12} {x+16} {fy-4}" fill="#f1d3b8" stroke-width="3"/>'  # heavy lids
            s += f'<circle cx="{x+3}" cy="{fy+2}" r="4.5" fill="{OL}" stroke="none"/>'
            s += f'<path d="M{x-16} {fy-20} L{x+14} {fy-18}" stroke="#8b8b8b" stroke-width="6"/>'
            s += f'<path d="M{x-12} {fy+16} Q{x} {fy+20} {x+12} {fy+16}" fill="none" stroke-width="2"/>'
        s += f'<path d="M{cx-2} {fy+4} Q{cx+12} {fy+24} {cx-4} {fy+28}" fill="none" stroke-width="3"/>'
        s += f'<path d="M{cx-16} {fy+46} Q{cx} {fy+38} {cx+16} {fy+46}" fill="#7a2f2a" stroke-width="3"/>'
        s += f'<path d="M{cx-30} {fy+30} Q{cx-36} {fy+44} {cx-26} {fy+54} M{cx+30} {fy+30} Q{cx+36} {fy+44} {cx+26} {fy+54}" fill="none" stroke-width="2"/>'
        s += f'<circle cx="{cx+30}" cy="{fy+26}" r="3" fill="#5a3a2a" stroke="none"/>'  # mole
    # scarf knot under chin
    s += f'<path d="M{cx-14} {fy+76} L{cx-40} {fy+112} L{cx-8} {fy+96} Z M{cx+14} {fy+76} L{cx+40} {fy+112} L{cx+8} {fy+96} Z" fill="#8f2e3a"/>'
    s += f'<circle cx="{cx}" cy="{fy+82}" r="11" fill="#7a2530"/>'
    return svg(400, 680, s)

def lineup(parts):
    # parts: list of (svg_inner_file, x, y, scale)
    pass

out = "/home/claude/out"
os.makedirs(out, exist_ok=True)
chars = {
    "01_starshiy_brat_doma": older_brother_home(),
    "02_starshiy_brat_zima": older_brother_winter(),
    "03_mladshiy_brat_zima": younger_brother_winter(),
    "04_tema_pizhama": tema_pajamas(),
    "05_babushka": grandma(False),
    "06_babushka_zhutkaya": grandma(True),
}
for k, v in chars.items():
    open(f"{out}/{k}.svg", "w").write(v)
print("ok")
