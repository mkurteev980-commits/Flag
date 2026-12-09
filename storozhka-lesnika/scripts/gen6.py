import os, random, math
OL = "#2b2420"
W, H = 540, 960
OUT = "/home/claude/bg2"
NO_CAT = False
EXT_MODE = "all"
os.makedirs(OUT, exist_ok=True)
R = random.Random(7)

def wrap(body, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><defs>{defs}'
            '<filter id="blur6"><feGaussianBlur stdDeviation="6"/></filter>'
            '<filter id="blur2"><feGaussianBlur stdDeviation="2"/></filter>'
            '<filter id="blur14"><feGaussianBlur stdDeviation="14"/></filter>'
            '<radialGradient id="vig" cx=".5" cy=".5" r=".75"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".55"/></radialGradient>'
            f'</defs><g stroke="{OL}" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round">{body}'
            f'<rect width="{W}" height="{H}" fill="url(#vig)" stroke="none"/></g></svg>')

def glow(x, y, r, col="#ffc96b", op=.45):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{col}" stroke="none" opacity="{op}" filter="url(#blur14)"/>'

def pine(x, base, h, col="#1d2b3a", snow=True, sh=None, outline=True):
    w = h * 0.42; s = ""
    sw = "" if outline else ' stroke="none"'
    s += f'<rect x="{x-4}" y="{base-h*0.14}" width="8" height="{h*0.14}" fill="#3b2a1e"{sw}/>'
    for i in range(5):
        ty = base - h + i * h * 0.17; by = ty + h * 0.3; ww = w * (0.32 + i * 0.17)
        s += (f'<path d="M{x} {ty} L{x+ww} {by} Q{x+ww*0.5} {by-5} {x+ww*0.3} {by+3} Q{x} {by-4} {x-ww*0.3} {by+3} '
              f'Q{x-ww*0.5} {by-5} {x-ww} {by} Z" fill="{col}"{sw}/>')
        if sh:
            s += f'<path d="M{x} {ty+3} L{x+ww*0.9} {by-2} L{x+ww*0.3} {by} Z" fill="{sh}" stroke="none" opacity=".55"/>'
        if snow:
            s += (f'<path d="M{x-ww*0.12} {ty+h*0.06} L{x-ww*0.85} {by-3} Q{x-ww*0.5} {by-9} {x-ww*0.3} {by-4} '
                  f'Q{x-ww*0.1} {by-12} {x+ww*0.1} {by-8} L{x+ww*0.2} {ty+h*0.08} Z" fill="#eef3fb" stroke="none"/>')
    return s

def birch(x, base, h):
    s = f'<path d="M{x-7} {base} L{x-4} {base-h} L{x+4} {base-h} L{x+7} {base} Z" fill="#eeeae2"/>'
    for i in range(int(h / 22)):
        y = base - 10 - i * 22 - R.uniform(0, 8)
        s += f'<path d="M{x-6+R.uniform(0,3)} {y} h{R.uniform(4,8)}" stroke="#2b2420" stroke-width="3"/>'
    s += f'<path d="M{x} {base-h*0.7} l-30 -40 M{x} {base-h*0.55} l26 -36 M{x} {base-h*0.85} l18 -26" stroke="#4a3a30" stroke-width="2.5" fill="none"/>'
    return s

def stars(n, ymax, seed=1, xmin=0, xmax=W):
    r = random.Random(seed); s = ""
    for _ in range(n):
        x, y, rr = r.uniform(xmin, xmax), r.uniform(0, ymax), r.uniform(.6, 1.9)
        s += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rr:.1f}" fill="#fff" stroke="none" opacity="{r.uniform(.35,1):.2f}"/>'
        if rr > 1.7:
            s += f'<path d="M{x-5} {y} h10 M{x} {y-5} v10" stroke="#fff" stroke-width=".8" opacity=".7"/>'
    return s

def snowflakes(n, seed=2, x0=0, x1=W, y0=0, y1=H):
    r = random.Random(seed)
    return "".join(f'<circle cx="{r.uniform(x0,x1):.1f}" cy="{r.uniform(y0,y1):.1f}" r="{r.uniform(1.2,3.6):.1f}" fill="#fff" stroke="none" opacity="{r.uniform(.45,.95):.2f}"/>' for _ in range(n))

def logs_wall(x0, y0, x1, y1, h=26, c1="#8f6848", c2="#80593b", grain="#6a4a30"):
    s = ""; i = 0; y = y0
    while y < y1:
        c = c1 if i % 2 else c2
        s += f'<rect x="{x0}" y="{y}" width="{x1-x0}" height="{h}" fill="{c}" stroke-width="2"/>'
        s += f'<rect x="{x0}" y="{y+h-7}" width="{x1-x0}" height="6" fill="#000" stroke="none" opacity=".14"/>'
        s += f'<rect x="{x0}" y="{y+2}" width="{x1-x0}" height="4" fill="#fff" stroke="none" opacity=".08"/>'
        for _ in range(int((x1 - x0) / 70)):
            gx = R.uniform(x0, x1 - 40); gy = y + R.uniform(8, h - 9)
            s += f'<path d="M{gx:.0f} {gy:.0f} q{R.uniform(15,30):.0f} {R.uniform(-3,3):.0f} {R.uniform(35,60):.0f} 0" stroke="{grain}" stroke-width="1.4" fill="none"/>'
        if R.random() < .35:
            kx = R.uniform(x0 + 20, x1 - 20)
            s += f'<ellipse cx="{kx:.0f}" cy="{y+h/2}" rx="5" ry="3.5" fill="{grain}" stroke-width="1.4"/>'
        y += h; i += 1
    return s

def planks_floor(y0, y1, c="#6b4a33"):
    s = f'<rect x="0" y="{y0}" width="{W}" height="{y1-y0}" fill="{c}"/>'
    rows = 9
    for i in range(rows + 1):
        t = i / rows
        y = y0 + (y1 - y0) * (t ** 1.4)
        s += f'<path d="M0 {y:.0f} H{W}" stroke-width="1.8"/>'
        if i < rows:
            y2 = y0 + (y1 - y0) * (((i + 1) / rows) ** 1.4)
            for _ in range(2):
                x = R.uniform(30, W - 30)
                s += f'<path d="M{x:.0f} {y:.0f} V{y2:.0f}" stroke-width="1.5"/>'
            s += f'<path d="M{R.uniform(20,200):.0f} {(y+y2)/2:.0f} q30 -2 70 0" stroke="#5a3d29" stroke-width="1.3" fill="none"/>'
    s += f'<rect x="0" y="{y0}" width="{W}" height="40" fill="#000" stroke="none" opacity=".18"/>'
    return s

# ========== 1. EXTERIOR ==========
def fg_part():
    s = ""
    s += pine(30, 930, 360, "#16222f", True, "#0d1520") + pine(520, 960, 420, "#16222f", True, "#0d1520")
    ox, oy = 470, 700
    s += f'<path d="M{ox-40} {oy+30} L{ox+40} {oy+26}" stroke="#3b2a1e" stroke-width="7"/>'
    s += f'<ellipse cx="{ox}" cy="{oy}" rx="18" ry="24" fill="#8a6446"/><path d="M{ox-14} {oy-18} l-4 -10 l10 6 M{ox+14} {oy-18} l4 -10 l-10 6" fill="#8a6446"/>'
    s += f'<circle cx="{ox-7}" cy="{oy-8}" r="7" fill="#ffd34a"/><circle cx="{ox+7}" cy="{oy-8}" r="7" fill="#ffd34a"/><circle cx="{ox-7}" cy="{oy-8}" r="3" fill="#111" stroke="none"/><circle cx="{ox+7}" cy="{oy-8}" r="3" fill="#111" stroke="none"/>'
    s += f'<path d="M{ox-3} {oy-2} l3 5 l3 -5 Z" fill="#d9a441" stroke-width="1.4"/><path d="M{ox-10} {oy+6} q10 6 20 0 M{ox-8} {oy+12} q8 5 16 0" stroke="#5c3d24" stroke-width="1.5" fill="none"/>'
    s += glow(ox - 7, oy - 8, 8, "#ffd34a", .5) + glow(ox + 7, oy - 8, 8, "#ffd34a", .5)
    return s

def exterior():
    d = ('<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0f1330"/><stop offset=".35" stop-color="#2a2a58"/>'
         '<stop offset=".58" stop-color="#5a3f72"/><stop offset=".72" stop-color="#b8707c"/></linearGradient>'
         '<linearGradient id="snowg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#aab6d4"/><stop offset="1" stop-color="#dfe6f3"/></linearGradient>'
         '<linearGradient id="aur" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#5df2b0" stop-opacity="0"/><stop offset=".5" stop-color="#5df2b0" stop-opacity=".35"/><stop offset="1" stop-color="#5df2b0" stop-opacity="0"/></linearGradient>')
    s = f'<rect width="{W}" height="{H}" fill="url(#sky)" stroke="none"/>' + stars(160, 440)
    # aurora
    s += '<path d="M-20 200 Q140 120 300 190 T580 150 L580 210 Q420 250 300 230 T-20 260 Z" fill="url(#aur)" stroke="none" filter="url(#blur6)"/>'
    # moon
    s += glow(420, 130, 70, "#f6f1d9", .35)
    s += '<circle cx="420" cy="130" r="36" fill="#f3efdf"/><circle cx="408" cy="120" r="7" fill="#dcd6c1" stroke="none"/><circle cx="432" cy="146" r="5" fill="#dcd6c1" stroke="none"/><circle cx="428" cy="116" r="3" fill="#dcd6c1" stroke="none"/>'
    # clouds over moon
    s += '<path d="M330 170 q20 -14 44 -4 q18 -14 40 0 q24 -6 30 10 Z" fill="#5c4a78" stroke="none" opacity=".7"/>'
    # birds/bats silhouettes far
    for bx, by in [(90, 160), (110, 150), (130, 170)]:
        s += f'<path d="M{bx} {by} q5 -5 10 0 q5 -5 10 0" stroke="#111" stroke-width="2" fill="none"/>'
    # hills far
    s += '<path d="M0 470 Q120 420 260 460 T540 440 V600 H0 Z" fill="#3b3f6a" stroke="none"/>'
    for i in range(36): s += pine(i * 16 + R.uniform(-4, 4), 520, 50 + R.uniform(0, 30), "#2c3158", False, outline=False)
    s += '<rect x="0" y="500" width="540" height="40" fill="#7a7aa8" stroke="none" opacity=".25" filter="url(#blur6)"/>'
    for i in range(24): s += pine(i * 24 + R.uniform(-6, 6), 565, 80 + R.uniform(0, 40), "#1e2442", True, outline=False)
    # snow ground
    s += '<path d="M0 556 Q140 540 270 552 T540 548 V960 H0 Z" fill="url(#snowg)"/>'
    # birches mid-left
    s += birch(64, 600, 170) + birch(92, 610, 130)
    cx = 300
    # --- cabin ---
    # shadow
    s += f'<ellipse cx="{cx}" cy="650" rx="210" ry="22" fill="#6f7ca3" stroke="none" opacity=".5"/>'
    # wall logs
    for i in range(8):
        y = 480 + i * 20
        s += f'<rect x="{cx-150}" y="{y}" width="300" height="20" rx="9" fill="{"#7b5538" if i%2 else "#6f4a30"}"/>'
        s += f'<path d="M{cx-148} {y+15} H{cx+148}" stroke="#000" stroke-width="3" opacity=".15"/>'
    for i in range(8):
        for sx in (cx - 160, cx + 140):
            y = 490 + i * 20
            s += f'<circle cx="{sx+10}" cy="{y}" r="10" fill="#a07a56"/><circle cx="{sx+10}" cy="{y}" r="5" fill="none" stroke="#7a5638" stroke-width="1.4"/>'
    # roof
    s += f'<path d="M{cx-176} 488 L{cx} 378 L{cx+176} 488 Z" fill="#3f2b1f"/>'
    s += f'<path d="M{cx-38} 450 L{cx} 418 L{cx+38} 450 Z" fill="#5c3d24"/><circle cx="{cx}" cy="440" r="9" fill="#f6c25b"/>{glow(cx,440,20,"#ffc96b",.4)}'
    s += (f'<path d="M{cx-186} 490 L{cx} 368 L{cx+186} 490 L{cx+174} 498 Q{cx+140} 482 {cx+110} 500 Q{cx+70} 480 {cx+30} 498 '
          f'Q{cx-10} 480 {cx-50} 500 Q{cx-90} 480 {cx-130} 498 Q{cx-160} 484 {cx-176} 498 Z" fill="#f4f7fc"/>')
    s += f'<path d="M{cx} 372 L{cx+180} 488 L{cx+150} 486 L{cx} 386 Z" fill="#c9d3ea" stroke="none"/>'
    # icicles
    for i in range(18):
        ix = cx - 170 + i * 20 + R.uniform(-3, 3)
        s += f'<path d="M{ix-3} 497 L{ix} {505+R.uniform(4,18):.0f} L{ix+3} 497 Z" fill="#dff1ff" stroke-width="1.4"/>'
    # chimney + smoke
    s += f'<rect x="{cx+76}" y="392" width="30" height="62" fill="#8c3b2e"/>'
    for j in range(5): s += f'<path d="M{cx+76} {400+j*11} h30" stroke-width="1.3"/>'
    s += f'<rect x="{cx+72}" y="384" width="38" height="12" rx="5" fill="#f4f7fc"/>'
    for i, (dx, dy, r) in enumerate([(0, -16, 11), (12, -40, 15), (-2, -72, 19), (18, -110, 24), (2, -152, 28)]):
        s += f'<circle cx="{cx+91+dx}" cy="{384+dy}" r="{r}" fill="#d9d4e6" stroke="none" opacity="{.62-i*.1:.2f}" filter="url(#blur2)"/>'
    # antenna mast with wire
    s += f'<path d="M{cx-118} 460 V246" stroke-width="5"/><path d="M{cx-134} 268 h32 M{cx-130} 298 h24 M{cx-126} 328 h16" stroke-width="3"/>'
    s += f'<circle cx="{cx-118}" cy="242" r="5" fill="#ff4040" stroke-width="2"/>{glow(cx-118,242,12,"#ff4040",.6)}'
    s += f'<path d="M{cx-118} 330 Q{cx-80} 400 {cx-40} 455" stroke-width="1.5" fill="none"/>'
    # windows
    for wx in (cx - 104, cx + 50):
        s += glow(wx + 27, 540, 60, "#ffbf5e", .35)
        s += f'<rect x="{wx}" y="512" width="54" height="58" fill="#f6c25b"/>'
        s += f'<rect x="{wx}" y="512" width="54" height="58" fill="#ffe7a8" stroke="none" opacity=".5"/>'
        s += f'<path d="M{wx} 512 q12 22 2 58 Z M{wx+54} 512 q-12 22 -2 58 Z" fill="#b5473a" stroke-width="1.5"/>'
        s += f'<path d="M{wx+27} 512 V570 M{wx} 540 H{wx+54}" stroke-width="3.2"/>'
        s += f'<path d="M{wx-10} 506 L{wx+27} 490 L{wx+64} 506 Z" fill="#3f6b8f"/><path d="M{wx+12} 500 q15 -8 30 0" stroke="#fff" stroke-width="1.5" fill="none"/>'
        s += f'<rect x="{wx-8}" y="570" width="70" height="9" fill="#3f6b8f"/><path d="M{wx-8} 570 h70 l-4 -4 h-62 Z" fill="#fff" stroke-width="1.2"/>'
    # silhouette in right window (grandpa?) - no, cat sitting on sill
    s += f'<path d="M{cx+62} 570 q-2 -18 6 -24 l2 -8 l4 6 l6 0 l4 -6 l1 9 q7 8 4 23 Z" fill="#2b2420" stroke="none"/>'
    # door + porch + lantern
    s += f'<rect x="{cx-24}" y="526" width="50" height="104" fill="#4a3324"/>'
    for j in range(4): s += f'<path d="M{cx-24+j*12.5} 526 v104" stroke-width="1.2"/>'
    s += f'<circle cx="{cx+18}" cy="580" r="3.5" fill="#c9a640"/>'
    s += f'<rect x="{cx-46}" y="628" width="96" height="12" fill="#5c3d24"/><rect x="{cx-40}" y="640" width="84" height="10" fill="#4a3324"/>'
    s += f'<path d="M{cx-46} 628 q48 -8 96 0 l-4 -4 q-44 -6 -88 0 Z" fill="#fff" stroke-width="1.2"/>'
    s += glow(cx + 44, 520, 34, "#ffcf72", .6)
    s += f'<path d="M{cx+36} 506 h16 M{cx+44} 500 v6" stroke-width="2"/><rect x="{cx+37}" y="508" width="14" height="20" rx="3" fill="#ffd98a"/>'
    # sign
    s += f'<rect x="{cx-30}" y="500" width="62" height="16" fill="#d9a441"/><text x="{cx+1}" y="512" text-anchor="middle" font-family="Inter" font-weight="800" font-size="8" fill="#3b2a1e" stroke="none">ЛЕСНИЧЕСТВО</text>'
    # woodpile with awning (left of cabin)
    wpx = cx - 250
    s += f'<path d="M{wpx-6} 560 L{wpx+96} 552 L{wpx+96} 562 L{wpx-6} 570 Z" fill="#5c3d24"/><path d="M{wpx-8} 556 q50 -14 106 -6 l0 -6 q-56 -8 -106 6 Z" fill="#fff" stroke-width="1.4"/>'
    s += f'<rect x="{wpx}" y="566" width="4" height="74" fill="#4a3324"/><rect x="{wpx+88}" y="562" width="4" height="78" fill="#4a3324"/>'
    for r in range(5):
        for c in range(6):
            lx = wpx + 10 + c * 13 + (6 if r % 2 else 0); ly = 630 - r * 12
            if lx < wpx + 86:
                s += f'<circle cx="{lx}" cy="{ly}" r="6" fill="#c48a5a" stroke-width="1.6"/><circle cx="{lx}" cy="{ly}" r="2.4" fill="none" stroke="#8a5a36" stroke-width="1"/>'
    # stump with axe
    s += f'<ellipse cx="{cx+190}" cy="652" rx="22" ry="8" fill="#c48a5a"/><path d="M{cx+168} 652 v18 q22 8 44 0 v-18" fill="#7b5538"/>'
    s += f'<ellipse cx="{cx+190}" cy="650" rx="20" ry="6" fill="#fff" stroke="none" opacity=".8"/>'
    s += f'<path d="M{cx+186} 650 L{cx+206} 610" stroke="#8a6446" stroke-width="5"/><path d="M{cx+180} 652 l8 -16 l10 6 Z" fill="#9aa3ad"/>'
    # sled
    s += f'<path d="M{cx+120} 700 h70 q10 0 12 -10" stroke="#8c3b2e" stroke-width="4" fill="none"/><rect x="{cx+124}" y="684" width="64" height="10" rx="2" fill="#b5473a"/>'
    # fence with snow caps
    for i in range(9):
        fx = 18 + i * 22
        s += f'<rect x="{fx}" y="620" width="10" height="56" fill="#5c3d24" stroke-width="2"/><ellipse cx="{fx+5}" cy="620" rx="8" ry="4" fill="#fff" stroke-width="1.4"/>'
    s += '<path d="M14 636 H214 M14 660 H214" stroke="#4a3324" stroke-width="5"/>'
    # path to door with footprints (boots) + hare tracks
    s += f'<path d="M{cx-26} 650 Q{cx-70} 800 {cx-170} {H} L{cx+110} {H} Q{cx+20} 800 {cx+26} 650 Z" fill="#b9c4dc" stroke="none"/>'
    for i in range(9):
        t = i / 9; fx = cx - 4 - 70 * t ** 1.5 + (8 if i % 2 else -8); fy = 670 + 290 * t
        s += f'<ellipse cx="{fx:.0f}" cy="{fy:.0f}" rx="{4+5*t:.1f}" ry="{2.5+3*t:.1f}" fill="#8f9cbc" stroke="none"/>'
    for i in range(6):
        hx, hy = 420 + i * 18, 760 - i * 14
        s += f'<circle cx="{hx}" cy="{hy}" r="2.3" fill="#8f9cbc" stroke="none"/><circle cx="{hx+4}" cy="{hy+5}" r="2.3" fill="#8f9cbc" stroke="none"/><ellipse cx="{hx+10}" cy="{hy-2}" rx="2" ry="4" fill="#8f9cbc" stroke="none"/>'
    # hare sitting
    hx, hy = 468, 700
    s += f'<ellipse cx="{hx}" cy="{hy}" rx="14" ry="11" fill="#f1f1f1"/><circle cx="{hx+12}" cy="{hy-10}" r="8" fill="#f1f1f1"/>'
    s += f'<path d="M{hx+10} {hy-16} q-4 -18 2 -22 q4 6 2 22 M{hx+15} {hy-16} q2 -18 8 -20 q2 8 -4 20" fill="#f1f1f1" stroke-width="2"/><circle cx="{hx+15}" cy="{hy-11}" r="1.6" fill="#111" stroke="none"/>'
    # snow drifts foreground with blue shadows
    s += '<path d="M0 860 Q90 820 190 850 T380 840 T540 830 V960 H0 Z" fill="#e8eef8"/>'
    s += '<path d="M0 875 Q90 840 190 866 T380 856 T540 848 V880 Q380 870 190 890 T0 900 Z" fill="#b9c4dc" stroke="none" opacity=".7"/>'
    # foreground pines + owl
    if EXT_MODE != "bg":
        s += fg_part()
    if EXT_MODE == "all":
        s += snowflakes(150)
    return wrap(s, d)

# ========== 2. INTERIOR ==========
def interior():
    d = ('<radialGradient id="lamp" cx=".7" cy=".55" r=".6"><stop offset="0" stop-color="#ffcf72" stop-opacity=".45"/><stop offset=".5" stop-color="#ff9e45" stop-opacity=".12"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>'
         '<radialGradient id="fire" cx=".1" cy=".55" r=".45"><stop offset="0" stop-color="#ff8a3a" stop-opacity=".35"/><stop offset="1" stop-color="#ff8a3a" stop-opacity="0"/></radialGradient>'
         '<clipPath id="win"><rect x="214" y="200" width="132" height="156"/></clipPath>')
    s = logs_wall(0, 0, W, 660)
    # corner log ends (right)
    for i in range(26): s += f'<circle cx="{W-6}" cy="{13+i*26}" r="12" fill="#a07a56" stroke-width="2"/><circle cx="{W-6}" cy="{13+i*26}" r="6" fill="none" stroke="#7a5638" stroke-width="1.2"/>'
    # ceiling beam
    s += f'<rect x="0" y="0" width="{W}" height="34" fill="#5c3d24"/><rect x="0" y="30" width="{W}" height="8" fill="#000" stroke="none" opacity=".25"/>'
    # hanging dried herbs from beam
    for hx in (180, 196, 372):
        s += f'<path d="M{hx} 34 v14" stroke-width="1.5"/><path d="M{hx-8} 48 l8 40 l8 -40 Z" fill="#7d8a4a"/><path d="M{hx} 52 v30 M{hx-4} 60 l4 6 l4 -6" stroke="#5a6b3a" stroke-width="1.3" fill="none"/>'
    # --- window ---
    wx, wy = 214, 200
    s += f'<rect x="{wx-16}" y="{wy-16}" width="164" height="188" fill="#5c3d24"/>'
    s += f'<path d="M{wx-26} {wy-26} h184 l-12 14 h-160 Z" fill="#7a5434"/>'
    s += f'<rect x="{wx}" y="{wy}" width="132" height="156" fill="#172040"/>'
    inner = stars(40, 400, 5, wx, wx + 132) + f'<circle cx="{wx+104}" cy="{wy+36}" r="13" fill="#f1efe6"/>' + glow(wx + 104, wy + 36, 26, "#fff", .25)
    inner += "".join(pine(wx + 6 + i * 26, wy + 156, 80 + (i * 23) % 40, "#0c1322", True, outline=False) for i in range(6))
    inner += f'<rect x="{wx}" y="{wy+140}" width="132" height="20" fill="#b5c0d6" stroke="none"/>'
    s += f'<g clip-path="url(#win)">{inner}</g>'
    s += f'<path d="M{wx+66} {wy} V{wy+156} M{wx} {wy+74} H{wx+132}" stroke="#5c3d24" stroke-width="8"/>'
    s += f'<path d="M{wx} {wy} q34 6 46 0 q-8 18 -46 34 Z M{wx+132} {wy+156} q-36 -4 -50 0 q16 -18 50 -36 Z M{wx+132} {wy} q-20 4 -30 0 q6 10 30 22 Z" fill="#e7eefa" stroke="none" opacity=".75"/>'
    s += f'<rect x="{wx-24}" y="{wy+156}" width="180" height="14" fill="#7a5434"/>'
    # window carved trim (nalichnik)
    for i in range(7): s += f'<path d="M{wx-16+i*24} {wy+170} l12 10 l12 -10" fill="#7a5434" stroke-width="1.6"/>'
    # curtains with pattern
    for side in (-1, 1):
        x0 = wx - 26 if side < 0 else wx + 158
        s += f'<path d="M{x0} {wy-22} h{-40*side if side>0 else 46} q{-10 if side<0 else 10} 100 {6 if side<0 else -6} 206 h{-52*side if side>0 else -52} Z" fill="#a83a3a"/>' if False else ""
    s += f'<path d="M{wx-30} {wy-24} h48 q-12 100 4 212 h-54 Z" fill="#a83a3a"/><path d="M{wx+162} {wy-24} h-48 q12 100 -4 212 h54 Z" fill="#a83a3a"/>'
    for i in range(10):
        s += f'<circle cx="{wx-20+(i%2)*18}" cy="{wy-6+i*20}" r="3" fill="#f0d27a" stroke="none"/><circle cx="{wx+130+(i%2)*18}" cy="{wy-6+i*20}" r="3" fill="#f0d27a" stroke="none"/>'
    s += f'<rect x="{wx-40}" y="{wy-30}" width="212" height="7" rx="3.5" fill="#3b2a1e"/>'
    # geranium + candle on sill
    s += f'<path d="M{wx+8} {wy+156} l-3 -22 h26 l-3 22 Z" fill="#b9573d"/><circle cx="{wx+12}" cy="{wy+124}" r="7" fill="#d84a5a"/><circle cx="{wx+24}" cy="{wy+120}" r="7" fill="#d84a5a"/><path d="M{wx+18} {wy+134} q-8 -6 -14 -2 M{wx+18} {wy+134} q8 -8 14 -4" stroke="#3f6b4c" stroke-width="3" fill="none"/>'
    s += f'<rect x="{wx+108}" y="{wy+132}" width="10" height="24" fill="#f2ead2"/><path d="M{wx+113} {wy+130} q-5 -8 0 -14 q5 6 0 14" fill="#ffd34a" stroke-width="1.2"/>' + glow(wx + 113, wy + 124, 22, "#ffcf72", .55)
    # --- antlers trophy above window ---
    tx, ty = 280, 96
    s += f'<path d="M{tx-26} {ty+10} q26 26 52 0 l-8 28 h-36 Z" fill="#7a5434"/>'
    s += f'<path d="M{tx-10} {ty+12} q-30 -20 -40 -56 M{tx-26} {ty-12} l-20 4 M{tx-34} {ty-28} l-14 -14 M{tx+10} {ty+12} q30 -20 40 -56 M{tx+26} {ty-12} l20 4 M{tx+34} {ty-28} l14 -14" stroke="#e8dcc2" stroke-width="6" fill="none"/>'
    s += f'<path d="M{tx-10} {ty+12} q-30 -20 -40 -56 M{tx+10} {ty+12} q30 -20 40 -56" stroke="{OL}" stroke-width="1.5" fill="none"/>'
    # --- map of forest pinned ---
    mx, my = 380, 150
    s += f'<rect x="{mx}" y="{my}" width="110" height="80" fill="#e9dcb8" transform="rotate(3 {mx} {my})"/>'
    s += f'<g transform="rotate(3 {mx} {my})"><path d="M{mx+10} {my+60} q20 -30 40 -10 t50 -20" stroke="#3f6b8f" stroke-width="3" fill="none"/>'
    s += "".join(f'<path d="M{mx+14+i*16} {my+24+(i%3)*8} l5 -10 l5 10 Z" fill="#3f6b4c" stroke-width="1"/>' for i in range(6))
    s += f'<path d="M{mx+20} {my+40} l20 6 l14 16 l26 -2" stroke="#c0392f" stroke-width="2" stroke-dasharray="4 3" fill="none"/><circle cx="{mx+82}" cy="{my+60}" r="4" fill="#c0392f"/>'
    s += f'<text x="{mx+55}" y="{my+14}" text-anchor="middle" font-family="Inter" font-weight="800" font-size="9" fill="#3b2a1e" stroke="none">КАРТА ОБХОДА</text></g>'
    s += f'<circle cx="{mx+4}" cy="{my+4}" r="3.5" fill="#c0392f"/><circle cx="{mx+106}" cy="{my+10}" r="3.5" fill="#c0392f"/>'
    # --- wall clock with pendulum (23:50) ---
    cx_, cy_ = 434, 300
    s += f'<rect x="{cx_-26}" y="{cy_-30}" width="52" height="120" rx="6" fill="#5c3d24"/><path d="M{cx_-30} {cy_-30} l30 -16 l30 16 Z" fill="#4a3324"/>'
    s += f'<circle cx="{cx_}" cy="{cy_}" r="20" fill="#f2ead2"/>'
    for k in range(12):
        a = math.radians(k * 30); s += f'<path d="M{cx_+16*math.sin(a):.1f} {cy_-16*math.cos(a):.1f} L{cx_+19*math.sin(a):.1f} {cy_-19*math.cos(a):.1f}" stroke-width="1.5"/>'
    s += f'<path d="M{cx_} {cy_} L{cx_-3} {cy_-11} M{cx_} {cy_} L{cx_-9} {cy_-14}" stroke-width="2.5"/>'
    s += f'<rect x="{cx_-14}" y="{cy_+26}" width="28" height="58" fill="#2b2420" stroke="none" opacity=".6"/><path d="M{cx_} {cy_+26} L{cx_+6} {cy_+70}" stroke="#c9a640" stroke-width="2"/><circle cx="{cx_+6}" cy="{cy_+74}" r="7" fill="#c9a640"/>'
    # --- coat hooks: vatnik + ushanka + rifle-less, plus lantern ---
    s += f'<rect x="360" y="380" width="70" height="10" fill="#5c3d24"/>'
    s += f'<path d="M370 390 L356 496 L410 496 L400 390 Z" fill="#5a6b3f"/><path d="M370 390 q15 14 30 0" fill="#7a5434"/>'
    for j in range(1, 5): s += f'<path d="M{358+j*1} {390+j*22} h{44-j*0}" stroke="#45532f" stroke-width="2"/>'
    s += f'<path d="M412 392 q-10 18 0 34 q20 6 24 -10 q-4 -24 -24 -24 Z" fill="#4f5a3a"/><path d="M406 410 q-6 16 4 22 M436 410 q6 16 -4 22" fill="#7a5434" stroke-width="2"/>'
    # --- Russian stove (left) ---
    s += f'<rect x="0" y="292" width="156" height="370" fill="#efe9df"/>'
    s += f'<rect x="0" y="292" width="156" height="370" fill="#000" stroke="none" opacity=".04"/>'
    s += f'<rect x="120" y="292" width="36" height="370" fill="#000" stroke="none" opacity=".08"/>'
    s += f'<rect x="-4" y="280" width="168" height="18" fill="#e2dbcf"/>'
    s += f'<rect x="26" y="120" width="68" height="160" fill="#efe9df"/><rect x="70" y="120" width="24" height="160" fill="#000" stroke="none" opacity=".07"/><rect x="20" y="112" width="80" height="12" fill="#e2dbcf"/>'
    s += f'<rect x="40" y="190" width="40" height="14" fill="#555" stroke-width="2"/>'  # damper
    # tiles band
    for i in range(6):
        s += f'<rect x="{6+i*25}" y="330" width="22" height="22" fill="#4f7fa8" stroke-width="1.6"/><path d="M{17+i*25} 334 l6 7 l-6 7 l-6 -7 Z" fill="#f2ead2" stroke="none"/>'
    for (bx, by) in [(10, 380), (104, 400), (20, 610), (112, 630), (70, 370), (128, 520)]:
        s += f'<rect x="{bx}" y="{by}" width="24" height="11" fill="#b9573d" stroke-width="1.6"/>'
    for _ in range(14):
        x, y = R.uniform(6, 140), R.uniform(300, 650)
        s += f'<path d="M{x:.0f} {y:.0f} l{R.uniform(4,10):.0f} {R.uniform(-2,3):.0f}" stroke="#cfc6b6" stroke-width="1.2"/>'
    # fire mouth
    s += glow(70, 520, 80, "#ff8a3a", .55)
    s += f'<path d="M22 476 h96 v86 h-96 Z" fill="#1a1412"/><path d="M22 476 q48 -30 96 0" fill="#1a1412"/>'
    s += f'<path d="M30 556 q10 -50 22 -20 q8 -44 24 -4 q10 -36 22 2 q8 -20 14 22 Z" fill="#f0883a" stroke="none"/><path d="M44 556 q8 -26 16 -6 q8 -24 18 0 q8 -14 12 6 Z" fill="#ffd34a" stroke="none"/>'
    s += f'<rect x="26" y="548" width="88" height="10" fill="#3a2a22" stroke="none"/>'
    s += f'<rect x="18" y="562" width="104" height="10" fill="#555"/>'
    s += f'<rect x="38" y="420" width="64" height="32" fill="#333"/><circle cx="70" cy="436" r="5" fill="#777"/>'
    # pots on stove ledge
    s += f'<path d="M100 280 q0 -26 20 -26 q20 0 20 26 Z" fill="#2f2f33"/><path d="M104 256 h32" stroke-width="2"/>'
    s += f'<path d="M12 280 q4 -22 22 -22 q18 0 22 22 Z" fill="#8a4a2e"/>'
    # cat sleeping on stove top (lezhanka)
    s += f'<ellipse cx="118" cy="292" rx="0" ry="0"/>'
    s += f'<path d="M48 120 q-2 -2 0 0"/>'
    if not NO_CAT:
        cxk, cyk = 60, 276
        s += f'<path d="M{cxk-24} {cyk} q-6 -20 16 -24 q26 -4 34 12 q4 12 -4 12 Z" fill="#f0a050"/>'
        s += f'<circle cx="{cxk+24}" cy="{cyk-10}" r="11" fill="#f0a050"/><path d="M{cxk+16} {cyk-18} l2 -10 l6 6 M{cxk+28} {cyk-20} l4 -9 l4 9" fill="#f0a050" stroke-width="2"/>'
        s += f'<path d="M{cxk+19} {cyk-10} q3 3 6 0 M{cxk+27} {cyk-10} q3 3 6 0" stroke-width="1.6" fill="none"/>'
        s += f'<path d="M{cxk-22} {cyk-2} q-14 -2 -12 -14" stroke="#f0a050" stroke-width="7" fill="none"/><path d="M{cxk-12} {cyk-14} l4 6 M{cxk} {cyk-18} l3 7" stroke="#c97a30" stroke-width="2"/>'
        s += f'<text x="{cxk+40}" y="{cyk-28}" font-family="Inter" font-weight="800" font-size="10" fill="#fff" stroke="none">z</text><text x="{cxk+48}" y="{cyk-38}" font-family="Inter" font-weight="800" font-size="13" fill="#fff" stroke="none">z</text>'
    # firewood stack + poker by stove
    for r in range(4):
        for c in range(3):
            lx, ly = 176 + c * 16 + (8 if r % 2 else 0), 650 - r * 14
            s += f'<circle cx="{lx}" cy="{ly}" r="7.5" fill="#c48a5a" stroke-width="1.6"/><circle cx="{lx}" cy="{ly}" r="3" fill="none" stroke="#8a5a36" stroke-width="1"/>'
    s += f'<path d="M166 662 L184 520" stroke="#333" stroke-width="4"/><path d="M184 520 l8 -4" stroke="#333" stroke-width="4"/>'
    s += f'<path d="M150 662 L172 540 M172 540 q-12 6 -10 24 q12 -2 10 -24" stroke="#7a5434" stroke-width="4" fill="#9a8a6a"/>'  # ухват-ish
    # --- floor ---
    s += planks_floor(662, H)
    s += f'<rect x="0" y="652" width="{W}" height="12" fill="#4a3324"/>'
    # rug (woven)
    s += f'<path d="M130 780 L430 780 L470 880 L90 880 Z" fill="#8c3b2e"/>'
    cols = ["#d9a441", "#3f6b4c", "#2f4f7a", "#efe9df", "#3f6b4c", "#d9a441", "#2f4f7a"]
    for i, c in enumerate(cols):
        t0, t1 = 0.06 + i * 0.13, 0.06 + i * 0.13 + 0.09
        s += f'<path d="M{130-40*0+300*t0-40*0} 786 L{130+300*t1} 786 L{90+380*t1} 874 L{90+380*t0} 874 Z" fill="{c}" stroke-width="1.5"/>'
    for i in range(20): s += f'<path d="M{92+i*19} 880 v10" stroke="#8c3b2e" stroke-width="2"/>'
    # --- table right with tablecloth ---
    s += f'<path d="M316 560 H540 V586 H316 Z" fill="#f2ead2"/><path d="M316 586 l8 30 h16 l-6 -30 M500 586 l6 30" fill="#f2ead2" stroke-width="2"/>'
    s += "".join(f'<path d="M{320+i*14} 566 l6 6 l6 -6" stroke="#c0392f" stroke-width="1.5" fill="none"/>' for i in range(16))
    s += f'<rect x="332" y="612" width="12" height="70" fill="#5c3d24"/><rect x="516" y="612" width="12" height="70" fill="#5c3d24"/><rect x="326" y="680" width="210" height="0"/>'
    s += f'<rect x="0" y="0" width="{W}" height="{H}" fill="url(#lamp)" stroke="none"/>'
    # radio (big)
    s += f'<rect x="440" y="492" width="78" height="68" rx="7" fill="#3b3e42"/><rect x="440" y="492" width="78" height="10" rx="5" fill="#fff" stroke="none" opacity=".08"/>'
    for i in range(4): s += f'<path d="M448 {506+i*7} h34" stroke="#1f2023" stroke-width="2.5"/>'
    s += f'<circle cx="500" cy="514" r="10" fill="#555"/><path d="M500 514 l5 -5" stroke="#ddd" stroke-width="2"/>'
    s += f'<rect x="448" y="538" width="62" height="12" fill="#8fb37a" stroke-width="2"/><text x="479" y="547" text-anchor="middle" font-family="Inter" font-weight="800" font-size="8" fill="#2b4020" stroke="none">27.150</text>'
    s += f'<path d="M508 492 V420" stroke-width="4"/><circle cx="508" cy="417" r="4" fill="#ff4040" stroke-width="2"/>{glow(508,417,10,"#ff4040",.6)}'
    s += f'<path d="M440 540 q-20 6 -24 20" stroke-width="2" fill="none"/><path d="M412 560 q-6 -14 6 -18 q12 2 8 16 Z" fill="#2f2f33"/>'  # mic
    # kerosene lamp
    s += glow(380, 508, 70, "#ffcf72", .55)
    s += f'<path d="M364 560 h32 l-4 -20 h-24 Z" fill="#c9a640"/><ellipse cx="380" cy="512" rx="17" ry="25" fill="#fff6d6" opacity=".9"/><path d="M380 520 q-6 -10 0 -18 q6 8 0 18" fill="#ffb13b" stroke="none"/>'
    s += f'<rect x="371" y="482" width="18" height="8" fill="#555"/>'
    # mug with steam + notebook with rules
    s += f'<rect x="402" y="534" width="22" height="26" rx="3" fill="#2f7a7d"/><path d="M424 540 q8 0 8 8 q0 8 -8 8" stroke-width="2.4" fill="none"/>'
    s += f'<path d="M408 528 q-4 -8 2 -14 q6 -6 0 -14 M418 528 q-4 -8 2 -14" stroke="#fff" stroke-width="1.8" fill="none" opacity=".6"/>'
    s += f'<path d="M326 556 l60 -4 l4 8 l-62 4 Z" fill="#e9dcb8" stroke-width="1.6"/><path d="M336 556 l40 -3" stroke="#4a3a8a" stroke-width="1.2"/>'
    # bench + felt boots + bucket
    s += f'<rect x="250" y="690" width="120" height="12" fill="#7a5434"/><rect x="258" y="702" width="10" height="44" fill="#5c3d24"/><rect x="352" y="702" width="10" height="44" fill="#5c3d24"/>'
    s += f'<path d="M262 740 h22 v30 q0 10 -10 10 h-28 q-6 0 -4 -8 q2 -6 20 -6 Z" fill="#9a9184"/><path d="M294 742 h22 v28 q0 10 -10 10 h-28 q-6 0 -4 -8 q2 -6 20 -6 Z" fill="#8a8174"/>'
    s += f'<path d="M466 700 h44 l-6 50 h-32 Z" fill="#9aa3ad"/><path d="M466 700 q22 -30 44 0" stroke-width="2" fill="none"/><ellipse cx="488" cy="700" rx="22" ry="5" fill="#6d8fb3"/>'
    # warm fire light overlay
    s += f'<rect x="0" y="0" width="{W}" height="{H}" fill="url(#fire)" stroke="none"/>'
    return wrap(s, d)

# ========== 3. WINDOW VIEW ==========
def window_view():
    d = ('<clipPath id="w"><rect x="70" y="150" width="400" height="560"/></clipPath>'
         '<linearGradient id="nsky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b1026"/><stop offset="1" stop-color="#2a3358"/></linearGradient>')
    s = logs_wall(0, 0, W, H, 28, "#5e4532", "#553e2d", "#463224")
    s += f'<rect width="{W}" height="{H}" fill="#0b0f22" stroke="none" opacity=".35"/>'
    # window frame outer (nalichnik)
    s += f'<rect x="40" y="110" width="460" height="640" fill="#e9e4da"/>'
    s += f'<path d="M30 110 L270 50 L510 110 Z" fill="#e9e4da"/><path d="M80 104 L270 62 L460 104" stroke-width="2" fill="none"/><circle cx="270" cy="90" r="10" fill="#3f6b8f"/>'
    for i in range(10): s += f'<path d="M{46+i*45} 750 l22 18 l22 -18" fill="#e9e4da" stroke-width="2"/>'
    s += f'<rect x="70" y="150" width="400" height="560" fill="url(#nsky)"/>'
    inner = stars(70, 420, 9, 70, 470)
    inner += f'<circle cx="390" cy="220" r="22" fill="#e8e4d2"/>' + glow(390, 220, 40, "#fff", .2)
    inner += f'<path d="M70 470 Q200 440 300 460 T470 450 V710 H70 Z" fill="#26304f" stroke="none"/>'
    inner += "".join(pine(78 + i * 30 + R.uniform(-5, 5), 520, 120 + R.uniform(0, 60), "#111a30", True, outline=False) for i in range(14))
    inner += f'<path d="M70 520 Q220 506 320 516 T470 512 V710 H70 Z" fill="#3a4766" stroke="none"/>'
    # the light between trees + its trail
    inner += glow(296, 500, 50, "#fff3b0", .45) + glow(296, 500, 18, "#fffbe0", .9)
    inner += f'<circle cx="296" cy="500" r="5" fill="#fffbe0" stroke="none"/>'
    inner += f'<path d="M296 500 L240 710 L360 710 Z" fill="#fff3b0" stroke="none" opacity=".13"/>'
    # tall silhouette barely visible by the light
    inner += f'<path d="M284 504 q-2 -26 6 -34 l-6 -22 l10 12 l6 -2 l10 -12 l-6 22 q8 8 4 36 l2 40 h-24 Z" fill="#05070e" stroke="none" opacity=".75"/>'
    inner += "".join(pine(90 + i * 90 + R.uniform(-10, 10), 720, 230 + R.uniform(0, 60), "#070b16", True, outline=False) for i in (0, 1, 4))
    # tracks to the house
    for i in range(10):
        t = i / 10; inner += f'<ellipse cx="{296 - 40*t + (6 if i%2 else -6):.0f}" cy="{540 + 160*t:.0f}" rx="{3+4*t:.1f}" ry="{2+2*t:.1f}" fill="#24304e" stroke="none"/>'
    # owl eyes in dark tree
    inner += f'<circle cx="128" cy="600" r="3.5" fill="#ffd34a" stroke="none"/><circle cx="138" cy="600" r="3.5" fill="#ffd34a" stroke="none"/>' + glow(133, 600, 10, "#ffd34a", .5)
    inner += snowflakes(80, 4, 70, 470, 150, 710)
    s += f'<g clip-path="url(#w)">{inner}</g>'
    # glass reflections
    s += f'<path d="M90 170 l60 0 l-60 80 Z M290 170 l30 0 l-30 40 Z" fill="#fff" stroke="none" opacity=".06"/>'
    # frame bars
    s += f'<path d="M270 150 V710 M70 400 H470" stroke="#e9e4da" stroke-width="16"/>'
    s += f'<rect x="70" y="150" width="400" height="560" fill="none" stroke="#e9e4da" stroke-width="16"/>'
    s += f'<rect x="62" y="142" width="416" height="576" fill="none" stroke-width="2.6"/>'
    s += f'<path d="M262 150 V710 M278 150 V710 M70 392 H470 M70 408 H470" stroke-width="1.6"/>'
    # frost patterns
    for (x, y, sx, sy) in [(78, 158, 1, 1), (462, 158, -1, 1), (78, 702, 1, -1), (462, 702, -1, -1), (286, 416, 1, 1), (254, 416, -1, 1)]:
        s += f'<path d="M{x} {y} q{60*sx} {4*sy} {96*sx} 0 q{-30*sx} {34*sy} {-96*sx} {76*sy} Z" fill="#e1ebf8" stroke="none" opacity=".6"/>'
        for k in range(4):
            s += f'<path d="M{x+(8+k*14)*sx} {y+4*sy} l{10*sx} {14*sy} l{-6*sx} {4*sy}" stroke="#fff" stroke-width="1.2" fill="none" opacity=".8"/>'
    # sill and objects
    s += f'<rect x="30" y="716" width="480" height="30" fill="#e9e4da"/><rect x="30" y="738" width="480" height="8" fill="#000" stroke="none" opacity=".15"/>'
    s += f'<path d="M392 716 l-6 -44 h48 l-6 44 Z" fill="#b9573d"/><path d="M410 672 q-22 -30 -8 -54 M410 672 q22 -36 4 -60 M410 672 q-2 -30 -18 -40" stroke="#3f6b4c" stroke-width="4" fill="none"/>'
    for (fx, fy) in [(402, 618), (416, 612), (392, 632), (424, 624)]: s += f'<circle cx="{fx}" cy="{fy}" r="9" fill="#d84a5a"/>'
    s += f'<path d="M398 690 q10 -8 20 0" stroke="#3f6b4c" stroke-width="4" fill="none"/><ellipse cx="420" cy="660" rx="10" ry="6" fill="#4f8a5c"/><ellipse cx="398" cy="668" rx="10" ry="6" fill="#4f8a5c"/>'
    s += f'<rect x="120" y="680" width="14" height="36" fill="#f2ead2"/><path d="M127 678 q-6 -10 0 -18 q6 8 0 18" fill="#ffd34a" stroke-width="1.4"/>' + glow(127, 668, 30, "#ffcf72", .6)
    s += f'<ellipse cx="127" cy="716" rx="20" ry="5" fill="#c9a640"/>'
    s += f'<rect x="170" y="692" width="26" height="24" rx="3" fill="#2f7a7d"/><path d="M196 698 q8 0 8 7 q0 7 -8 7" stroke-width="2.4" fill="none"/>'
    s += glow(127, 690, 120, "#ffb35a", .18)
    # curtains
    s += f'<path d="M0 60 h110 q-30 360 16 700 h-126 Z" fill="#7d2b30"/><path d="M{W} 60 h-110 q30 360 -16 700 h126 Z" fill="#7d2b30"/>'
    for i in range(16):
        s += f'<circle cx="{20+(i%3)*30}" cy="{90+i*42}" r="4" fill="#e0b85a" stroke="none" opacity=".8"/><circle cx="{W-20-(i%3)*30}" cy="{90+i*42}" r="4" fill="#e0b85a" stroke="none" opacity=".8"/>'
    s += f'<path d="M40 60 q10 300 -4 700 M{W-40} 60 q-10 300 4 700" stroke="#5a1d22" stroke-width="3" fill="none"/>'
    s += f'<rect x="0" y="52" width="{W}" height="14" rx="6" fill="#3b2a1e"/>'
    s += f'<path d="M126 470 q-40 10 -70 0" stroke="#d9a441" stroke-width="5" fill="none"/><path d="M{W-126} 470 q40 10 70 0" stroke="#d9a441" stroke-width="5" fill="none"/>'
    # floor bit
    s += f'<rect x="0" y="760" width="{W}" height="200" fill="#3a2b22"/>'
    s += f'<rect x="0" y="760" width="{W}" height="200" fill="#000" stroke="none" opacity=".25"/>'
    return wrap(s, d)

# ========== 4. GRANDPA BEDROOM ==========
def bedroom():
    d = ('<radialGradient id="moonl" cx=".3" cy=".3" r=".7"><stop offset="0" stop-color="#9fb6ff" stop-opacity=".25"/><stop offset="1" stop-color="#0a0e22" stop-opacity=".55"/></radialGradient>')
    s = logs_wall(0, 0, W, 640, 26, "#6e5038", "#654831", "#523a28")
    s += f'<rect x="0" y="0" width="{W}" height="34" fill="#4a3324"/>'
    # small window with moonlight beam
    s += f'<rect x="60" y="150" width="110" height="120" fill="#4a3324"/><rect x="72" y="162" width="86" height="96" fill="#1b2548"/><path d="M115 162 V258 M72 210 H158" stroke="#4a3324" stroke-width="6"/>'
    s += f'<circle cx="140" cy="182" r="9" fill="#e8e4d2"/>' + stars(10, 260, 3, 74, 156).replace('cy="', 'cy="1').replace('cy="1', 'cy="')
    s += f'<path d="M72 258 L158 258 L330 700 L120 760 Z" fill="#cfdcff" stroke="none" opacity=".12"/>'
    # carpet on wall
    s += f'<rect x="250" y="130" width="240" height="160" fill="#8c2f35"/><rect x="262" y="142" width="216" height="136" fill="none" stroke="#e0b85a" stroke-width="5"/>'
    s += f'<path d="M370 160 L440 210 L370 260 L300 210 Z" fill="#2f4f7a"/><path d="M370 178 L416 210 L370 242 L324 210 Z" fill="#e0b85a"/><path d="M370 194 L394 210 L370 226 L346 210 Z" fill="#8c2f35"/>'
    for i in range(24): s += f'<path d="M{254+i*10} 290 v8" stroke="#8c2f35" stroke-width="2"/>'
    # framed photos
    for (px, py, yr) in [(64, 320, "1979"), (140, 330, "1994")]:
        s += f'<rect x="{px}" y="{py}" width="56" height="68" fill="#5c3d24"/><rect x="{px+7}" y="{py+7}" width="42" height="44" fill="#bfb6a3"/><circle cx="{px+28}" cy="{py+24}" r="9" fill="#7d7464" stroke="none"/><path d="M{px+14} {py+51} q14 -20 28 0" fill="#7d7464" stroke="none"/>'
        s += f'<text x="{px+28}" y="{py+63}" text-anchor="middle" font-family="DejaVu Serif" font-size="9" fill="#e9dcb8" stroke="none">{yr}</text>'
    # nightstand with alarm clock, glasses, glass of water
    s += f'<rect x="420" y="520" width="90" height="120" fill="#6b4a33"/><rect x="420" y="520" width="90" height="12" fill="#7a5434"/><rect x="430" y="550" width="70" height="34" fill="#5c3d24"/><circle cx="465" cy="567" r="3" fill="#c9a640"/>'
    s += f'<circle cx="446" cy="500" r="16" fill="#c0392f"/><circle cx="446" cy="500" r="11" fill="#f2ead2"/><path d="M446 500 v-7 M446 500 l5 2" stroke-width="2"/><circle cx="436" cy="484" r="5" fill="#c9a640"/><circle cx="456" cy="484" r="5" fill="#c9a640"/>'
    s += f'<rect x="474" y="494" width="16" height="26" fill="#cfe3f0" opacity=".85"/><rect x="474" y="504" width="16" height="16" fill="#9fc6e0" stroke="none" opacity=".7"/>'
    s += f'<path d="M488 520 h-18 M470 516 q-6 -6 -12 0" stroke-width="1.8" fill="none"/>'
    # door ajar to main room (warm light slit)
    s += f'<rect x="196" y="320" width="40" height="320" fill="#ffcf72"/>' + glow(216, 480, 60, "#ffcf72", .35)
    s += f'<path d="M236 320 L250 314 V646 L236 640 Z" fill="#5c3d24"/><path d="M190 314 h66 v6 h-66 Z" fill="#4a3324"/>'
    s += f'<path d="M196 640 L160 760 L290 760 L236 640 Z" fill="#ffcf72" stroke="none" opacity=".2"/>'
    # floor
    s += planks_floor(640, H, "#5a3e2a")
    s += f'<rect x="0" y="630" width="{W}" height="12" fill="#3f2b1f"/>'
    # rug round
    s += f'<ellipse cx="270" cy="860" rx="190" ry="44" fill="#3f6b4c"/><ellipse cx="270" cy="860" rx="150" ry="32" fill="none" stroke="#d9a441" stroke-width="5"/><ellipse cx="270" cy="860" rx="100" ry="20" fill="#8c3b2e"/>'
    # felt boots near bed
    s += f'<path d="M330 780 h24 v30 q0 10 -10 10 h-30 q-6 0 -4 -8 q2 -6 20 -6 Z" fill="#9a9184"/><path d="M362 784 h24 v28 q0 10 -10 10 h-30 q-6 0 -4 -8 q2 -6 20 -6 Z" fill="#8a8174"/>'
    s += f'<rect x="0" y="0" width="{W}" height="{H}" fill="url(#moonl)" stroke="none"/>'
    return wrap(s, d)

if __name__ == "__main__":
  for name, f in [("01_storozhka_snaruzhi", exterior), ("02_komnata_pech_raciya", interior),
                ("03_okno_svet_v_lesu", window_view), ("04_spalnya_deda", bedroom)]:
      open(f"{OUT}/{name}.svg", "w").write(f())
  print("ok")
