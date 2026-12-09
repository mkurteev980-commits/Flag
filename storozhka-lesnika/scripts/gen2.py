import os, sys
sys.argv = ["x"]
from gen import svg, eyes, head, neck, nose, mouth_o, mouth_line, blush, boy_body, OL, SKIN

OUT = "/home/claude/out2"
os.makedirs(OUT, exist_ok=True)

FUR = "#7a5434"; FUR_D = "#5c3d24"
VAT = "#5a6b3f"; VAT_D = "#45532f"
BEARD = "#e9e6e0"; BEARD_SH = "#cfcac2"

def radio(x, y, s=1.0, glow=False):
    w, h = 34 * s, 62 * t if (t := s) else 0
    g = ""
    if glow:
        g += f'<circle cx="{x+w/2}" cy="{y+h*0.3}" r="{30*s}" fill="#ffe27a" stroke="none" opacity=".35"/>'
    g += f'<rect x="{x+w*0.7}" y="{y-30*s}" width="{6*s}" height="{32*s}" rx="3" fill="#2f2f33"/>'
    g += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{6*s}" fill="#3b3e42"/>'
    for i in range(4):
        g += f'<path d="M{x+6*s} {y+(10+i*6)*s} H{x+w-6*s}" stroke="#1f2023" stroke-width="{2.5*s}"/>'
    g += f'<rect x="{x+6*s}" y="{y+38*s}" width="{w-12*s}" height="{10*s}" rx="2" fill="{"#ffe27a" if glow else "#8fb37a"}" stroke-width="{2*s}"/>'
    g += f'<circle cx="{x+w*0.3}" cy="{y+h-6*s}" r="{3*s}" fill="#d33" stroke="none"/>'
    return g

def flashlight(x, y, beam=False, dirx=1):
    g = ""
    if beam:
        g += (f'<path d="M{x+40*dirx} {y+6} L{x+90*dirx} {y+40} L{x+40*dirx} {y+120} Z" '
              f'fill="#fff3b0" stroke="none" opacity=".55"/>')
    xx = x if dirx > 0 else x - 44
    g += f'<rect x="{xx}" y="{y}" width="44" height="14" rx="4" fill="#2f3a2a"/>'
    hx = x + 40 if dirx > 0 else x - 52
    g += f'<rect x="{hx}" y="{y-4}" width="12" height="22" rx="3" fill="#c9c9c9"/>'
    return g

def ushanka(cx, cy, flaps_down=True):
    g = ""
    if flaps_down:
        g += f'<path d="M{cx-74} {cy-18} Q{cx-84} {cy+40} {cx-58} {cy+56} L{cx-46} {cy-6} Z" fill="{FUR}"/>'
        g += f'<path d="M{cx+74} {cy-18} Q{cx+84} {cy+40} {cx+58} {cy+56} L{cx+46} {cy-6} Z" fill="{FUR}"/>'
    g += f'<path d="M{cx-66} {cy-34} Q{cx-62} {cy-112} {cx} {cy-114} Q{cx+62} {cy-112} {cx+66} {cy-34} Z" fill="#4f5a3a"/>'
    g += f'<path d="M{cx-74} {cy-30} Q{cx} {cy-62} {cx+74} {cy-30} L{cx+70} {cy-6} Q{cx} {cy-36} {cx-70} {cy-6} Z" fill="{FUR}"/>'
    for i in range(-5, 6):
        g += f'<path d="M{cx+i*12} {cy-34+abs(i)*1.6} l3 9" stroke="{FUR_D}" stroke-width="2.5"/>'
    # red star
    sx, sy = cx, cy - 76
    g += f'<path d="M{sx} {sy-9} L{sx+3} {sy-3} L{sx+9} {sy-3} L{sx+4} {sy+2} L{sx+6} {sy+9} L{sx} {sy+5} L{sx-6} {sy+9} L{sx-4} {sy+2} L{sx-9} {sy-3} L{sx-3} {sy-3} Z" fill="#d33" stroke-width="2"/>'
    return g

def beard(cx, cy, col=BEARD):
    g = (f'<path d="M{cx-58} {cy+6} Q{cx-62} {cy+80} {cx-22} {cy+112} Q{cx} {cy+128} {cx+22} {cy+112} '
         f'Q{cx+62} {cy+80} {cx+58} {cy+6} Q{cx+40} {cy+34} {cx} {cy+28} Q{cx-40} {cy+34} {cx-58} {cy+6} Z" fill="{col}"/>')
    g += f'<path d="M{cx-20} {cy+60} q4 18 -2 34 M{cx+18} {cy+62} q-4 18 2 34 M{cx} {cy+80} v26" stroke="{BEARD_SH}" stroke-width="3" fill="none"/>'
    # moustache
    g += f'<path d="M{cx} {cy+30} Q{cx-24} {cy+22} {cx-38} {cy+44} Q{cx-16} {cy+44} {cx} {cy+36} Q{cx+16} {cy+44} {cx+38} {cy+44} Q{cx+24} {cy+22} {cx} {cy+30} Z" fill="{col}"/>'
    return g

def vatnik_pattern(L, top, w, h):
    g = ""
    for i in range(1, 7):
        y = top + h * i / 7
        g += f'<path d="M{L+4} {y} H{L+w-4}" stroke="{VAT_D}" stroke-width="3"/>'
    g += f'<path d="M{L+w/2} {top+8} V{top+h-4}" stroke="{VAT_D}" stroke-width="3"/>'
    for i in range(4):
        g += f'<circle cx="{L+w/2+8}" cy="{top+30+i*38}" r="4.5" fill="#2b2420" stroke="none"/>'
    # belt
    g += f'<rect x="{L}" y="{top+h-48}" width="{w}" height="16" fill="#4a3324"/>'
    g += f'<rect x="{L+w/2-12}" y="{top+h-50}" width="24" height="20" rx="2" fill="#c9a640" stroke-width="3"/>'
    # fur collar
    g += f'<path d="M{L+18} {top-2} Q{L+w/2} {top+30} {L+w-18} {top-2} L{L+w-30} {top-14} Q{L+w/2} {top+6} {L+30} {top-14} Z" fill="{FUR}"/>'
    return g

def boots(x, y_top, h=90):
    g = ""
    for lx in (x - 50, x + 4):
        g += f'<path d="M{lx} {y_top} h46 v{h} h14 q4 14 -6 16 h-54 Z" fill="#1f1f22"/>'
    return g

def grandpa(creepy=False):
    cx, cy = 200, 180
    skin = "#c9d3d6" if creepy else "#efc39d"
    s = ""
    if creepy:
        s += flashlight(cx + 108, 430, beam=True)
    # long body; creepy arms are longer
    body = boy_body(VAT, "#33372f", shoes="#1f1f22", pattern=vatnik_pattern, torso_w=176, top=268,
                    torso_h=230, leg_h=170, x=cx)
    if creepy:
        body = body.replace(SKIN, skin).replace('height="206" rx="14"', 'height="262" rx="14"')
        body = body.replace('cy="496" r="15"', 'cy="552" r="15"')
    s += body
    s += boots(cx + 2, 568, 90)
    if not creepy:
        s += radio(cx + 98, 430, 0.9)
        s += f'<path d="M{cx+116} 440 q-4 -30 -20 -50" stroke="#2f2f33" stroke-width="3" fill="none"/>'
    s += neck(cx, 232).replace(SKIN, skin)
    s += head(cx, cy, 64, 74).replace(SKIN, skin)
    s += ushanka(cx, cy)
    if creepy:
        # snow on hat and shoulders
        s += f'<path d="M{cx-60} {cy-100} Q{cx} {cy-128} {cx+60} {cy-100} Q{cx} {cy-112} {cx-60} {cy-100} Z" fill="#fff" stroke-width="3"/>'
        s += f'<path d="M{cx-96} 276 q20 -14 40 -2 q-20 6 -40 2 Z M{cx+56} 274 q20 -14 40 2 q-20 4 -40 -2 Z" fill="#fff" stroke-width="3"/>'
        for side in (-1, 1):
            x = cx + side * 24
            s += f'<circle cx="{x}" cy="{cy}" r="19" fill="#fff"/>'
            s += f'<circle cx="{x}" cy="{cy}" r="3.5" fill="{OL}" stroke="none"/>'
            s += f'<path d="M{x-18} {cy-24} L{x+16} {cy-26}" stroke="#bdbdbd" stroke-width="8"/>'
            s += f'<ellipse cx="{x}" cy="{cy+22}" rx="14" ry="5" fill="#9aa5ab" stroke="none" opacity=".7"/>'
        s += nose(cx, cy + 30)
        s += beard(cx, cy + 16, "#d6dadb")
        # unnatural smile through beard
        s += f'<path d="M{cx-30} {cy+56} Q{cx} {cy+76} {cx+30} {cy+56}" fill="#1c1414" stroke-width="3"/>'
        for i in range(-2, 3):
            s += f'<path d="M{cx+i*10} {cy+60} v8" stroke="#eee" stroke-width="3"/>'
    else:
        for side in (-1, 1):
            x = cx + side * 24
            s += f'<ellipse cx="{x}" cy="{cy+2}" rx="14" ry="11" fill="#fff"/>'
            s += f'<path d="M{x-15} {cy} Q{x} {cy-9} {x+15} {cy}" fill="{skin}" stroke-width="3"/>'
            s += f'<circle cx="{x+2}" cy="{cy+5}" r="4.5" fill="{OL}" stroke="none"/>'
            s += f'<path d="M{x-20} {cy-18} Q{x} {cy-30} {x+20} {cy-16}" stroke="#d8d8d8" stroke-width="10"/>'
        s += f'<ellipse cx="{cx}" cy="{cy+32}" rx="13" ry="11" fill="#e79f86"/>'  # big red nose
        s += blush(cx, cy + 30, 44)
        s += beard(cx, cy + 16)
    return svg(400, 700, s)

def grandson():
    cx, cy = 200, 170
    def flannel(L, top, w, h):
        g = ""
        for i in range(1, 6):
            x = L + w * i / 6
            g += f'<path d="M{x} {top+4} V{top+h-4}" stroke="#7d1f22" stroke-width="7" opacity=".7"/>'
        for i in range(1, 6):
            y = top + h * i / 6
            g += f'<path d="M{L+4} {y} H{L+w-4}" stroke="#7d1f22" stroke-width="7" opacity=".7"/>'
        g += f'<path d="M{L+w/2-30} {top-2} L{L+w/2} {top+26} L{L+w/2+30} {top-2}" fill="#3a3a3a" stroke-width="3"/>'
        g += f'<path d="M{L+w/2} {top+26} V{top+h-4}" stroke-width="3"/>'
        return g
    s = boy_body("#c0392f", "#3d5a80", shoes="#e7dcc6", pattern=flannel, torso_w=150)
    # wool socks with stripe
    s += '<rect x="154" y="657" width="40" height="10" fill="#c0392f" stroke-width="2"/><rect x="208" y="657" width="40" height="10" fill="#c0392f" stroke-width="2"/>'
    s += neck(cx, 228)
    s += head(cx, cy)
    # ginger messy hair
    c = "#c4672d"
    s += (f'<path d="M{cx-66} {cy+6} Q{cx-80} {cy-60} {cx-30} {cy-82} Q{cx} {cy-96} {cx+30} {cy-82} Q{cx+80} {cy-60} {cx+66} {cy+6} '
          f'L{cx+50} {cy-26} L{cx+36} {cy-14} L{cx+28} {cy-38} L{cx+10} {cy-22} L{cx} {cy-44} L{cx-14} {cy-22} L{cx-30} {cy-40} L{cx-40} {cy-16} L{cx-54} {cy-28} Z" fill="{c}"/>')
    # freckles
    for dx, dy in [(-46, 34), (-38, 40), (-52, 42), (46, 34), (38, 40), (52, 42)]:
        s += f'<circle cx="{cx+dx}" cy="{cy+dy}" r="2.2" fill="#b0643a" stroke="none"/>'
    s += eyes(cx, cy + 4)
    s += nose(cx, cy + 34) + mouth_o(cx + 2, cy + 56)
    return svg(400, 720, s)

def sleeping_grandpa():
    W, H = 760, 380
    s = ""
    # bed frame
    s += f'<rect x="40" y="250" width="680" height="40" fill="#7a5434"/>'
    s += f'<rect x="40" y="290" width="18" height="70" fill="#5c3d24"/><rect x="702" y="290" width="18" height="70" fill="#5c3d24"/>'
    s += f'<rect x="30" y="140" width="22" height="220" rx="6" fill="#5c3d24"/>'
    # pillow
    s += f'<rect x="60" y="170" width="170" height="80" rx="30" fill="#f2f0ea"/>'
    # head on pillow (profile-ish)
    cx, cy = 160, 186
    s += f'<ellipse cx="{cx}" cy="{cy}" rx="56" ry="60" fill="#efc39d"/>'
    s += f'<path d="M{cx-56} {cy-6} Q{cx-60} {cy-56} {cx-20} {cy-60} Q{cx-50} {cy-40} {cx-52} {cy+10} Z" fill="#d8d8d8"/>'
    s += f'<path d="M{cx+52} {cy-6} Q{cx+58} {cy-50} {cx+24} {cy-60} Q{cx+46} {cy-36} {cx+48} {cy+10} Z" fill="#d8d8d8"/>'
    for side in (-1, 1):
        x = cx + side * 20
        s += f'<path d="M{x-12} {cy-4} Q{x} {cy+6} {x+12} {cy-4}" fill="none" stroke-width="4"/>'
        s += f'<path d="M{x-16} {cy-20} Q{x} {cy-28} {x+16} {cy-18}" stroke="#d8d8d8" stroke-width="9"/>'
    s += f'<ellipse cx="{cx}" cy="{cy+22}" rx="12" ry="10" fill="#e79f86"/>'
    s += f'<g transform="translate({cx} {cy}) scale(0.62) translate({-cx} {-cy})">' + beard(cx, cy + 4) + '</g>'
    s += f'<ellipse cx="{cx}" cy="{cy+32}" rx="6" ry="5" fill="#3a1d1a"/>'  # snoring mouth
    # patchwork blanket
    cols = ["#b5473a", "#3f6b4c", "#d9a441", "#4b6aa0", "#8c5a8f", "#c77a3a"]
    s += f'<path d="M210 160 Q470 120 712 170 L712 262 L210 262 Z" fill="#b5473a"/>'
    k = 0
    for row in range(3):
        for col in range(10):
            x, y = 214 + col * 50, 172 + row * 30
            s += f'<rect x="{x}" y="{y}" width="48" height="28" fill="{cols[k % 6]}" stroke-width="2" opacity=".9"/>'
            k += 7
    # zzz
    for i, (zx, zy, fs) in enumerate([(220, 110, 26), (250, 80, 32), (288, 44, 40)]):
        s += f'<text x="{zx}" y="{zy}" font-family="Arial Black,Arial" font-weight="900" font-size="{fs}" fill="#fff" stroke-width="3" paint-order="stroke">Р</text>'
    return svg(W, H, s)

def radio_prop():
    return svg(200, 260, radio(66, 70, 2.0, glow=True))

items = {
    "01_ded_lesnik": grandpa(False),
    "02_ded_dvoynik_noch": grandpa(True),
    "03_vnuk": grandson(),
    "04_ded_spit": sleeping_grandpa(),
    "05_raciya": radio_prop(),
}
for k, v in items.items():
    open(f"{OUT}/{k}.svg", "w").write(v)
print("ok")
