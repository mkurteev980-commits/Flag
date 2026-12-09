import os, random
OL="#2b2420"
W,H=540,960
OUT="/home/claude/bg"; os.makedirs(OUT,exist_ok=True)
def wrap(body, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><defs>{defs}</defs>'
            f'<g stroke="{OL}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round">{body}</g></svg>')

def pine(x, base, h, col="#1d2b3a", snow=True):
    w=h*0.42; s=""
    for i in range(4):
        ty=base-h+i*h*0.22; by=ty+h*0.36; ww=w*(0.45+i*0.2)
        s+=f'<path d="M{x} {ty} L{x+ww} {by} L{x-ww} {by} Z" fill="{col}"/>'
        if snow: s+=f'<path d="M{x} {ty+2} L{x+ww*0.35} {ty+h*0.13} L{x-ww*0.35} {ty+h*0.13} Z" fill="#e8eef6" stroke="none"/>'
    s+=f'<rect x="{x-5}" y="{base-h*0.12}" width="10" height="{h*0.12}" fill="#3b2a1e"/>'
    return s

def stars(n, ymax, seed=1):
    r=random.Random(seed); return "".join(f'<circle cx="{r.uniform(0,W)}" cy="{r.uniform(0,ymax)}" r="{r.uniform(0.8,2)}" fill="#fff" stroke="none" opacity="{r.uniform(.4,1)}"/>' for _ in range(n))

def snowflakes(n, seed=2):
    r=random.Random(seed); return "".join(f'<circle cx="{r.uniform(0,W)}" cy="{r.uniform(0,H)}" r="{r.uniform(1.5,3.5)}" fill="#fff" stroke="none" opacity="{r.uniform(.5,.9)}"/>' for _ in range(n))

# ---------- 1. exterior ----------
def exterior():
    d='<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1b1f3b"/><stop offset=".55" stop-color="#4a3a6b"/><stop offset=".8" stop-color="#b06a7a"/></linearGradient>'
    s=f'<rect width="{W}" height="{H}" fill="url(#sky)" stroke="none"/>'+stars(90,420)
    s+='<circle cx="410" cy="150" r="38" fill="#f1efe6"/><circle cx="398" cy="140" r="7" fill="#d9d6c8" stroke="none"/><circle cx="422" cy="164" r="5" fill="#d9d6c8" stroke="none"/>'
    # far forest
    for i in range(30): s+=pine(i*19, 560, 70+ (i*37)%40, "#2a3350", False)
    s+=f'<rect x="0" y="555" width="{W}" height="{H}" fill="#c9d3e6" stroke="none"/>'
    # cabin
    cx=270
    s+=f'<rect x="{cx-150}" y="470" width="300" height="150" fill="#6b4a33"/>'
    for i in range(7): s+=f'<path d="M{cx-150} {470+i*21} H{cx+150}" stroke-width="2.5"/>'
    for i in range(7):
        for sx in (cx-158, cx+142): s+=f'<circle cx="{sx+8}" cy="{480+i*21}" r="10" fill="#8a6446"/>'
    # roof + snow
    s+=f'<path d="M{cx-180} 476 L{cx} 370 L{cx+180} 476 Z" fill="#4a3324"/>'
    s+=f'<path d="M{cx-184} 478 L{cx} 362 L{cx+184} 478 L{cx+170} 486 Q{cx+120} 470 {cx+90} 490 Q{cx+40} 466 {cx} 484 Q{cx-50} 468 {cx-90} 488 Q{cx-130} 468 {cx-170} 486 Z" fill="#f1f4fa"/>'
    # chimney + smoke
    s+=f'<rect x="{cx+70}" y="372" width="28" height="60" fill="#8c3b2e"/><rect x="{cx+66}" y="366" width="36" height="12" fill="#f1f4fa"/>'
    for i,(dx,dy,r) in enumerate([(0,-20,12),(10,-48,16),(-4,-84,20),(14,-124,24)]):
        s+=f'<circle cx="{cx+84+dx}" cy="{366+dy}" r="{r}" fill="#d6d3e0" stroke="none" opacity="{.6-i*.12}"/>'
    # radio antenna mast
    s+=f'<path d="M{cx-110} 430 V250 M{cx-126} 270 H{cx-94} M{cx-122} 300 H{cx-98} M{cx-118} 330 H{cx-102}" stroke-width="4" fill="none"/>'
    s+=f'<circle cx="{cx-110}" cy="246" r="5" fill="#e33" stroke-width="2"/>'
    # windows warm
    for wx in (cx-95, cx+45):
        s+=f'<rect x="{wx}" y="510" width="50" height="56" fill="#f6c25b"/><path d="M{wx+25} 510 V566 M{wx} 538 H{wx+50}" stroke-width="3"/>'
        s+=f'<path d="M{wx-8} 504 L{wx+25} 492 L{wx+58} 504 Z" fill="#3f6b8f"/><rect x="{wx-6}" y="566" width="62" height="8" fill="#3f6b8f"/>'
    # door + porch
    s+=f'<rect x="{cx-22}" y="528" width="48" height="92" fill="#4a3324"/><circle cx="{cx+16}" cy="576" r="4" fill="#c9a640"/>'
    s+=f'<rect x="{cx-40}" y="618" width="84" height="12" fill="#5c3d24"/>'
    # window glow on snow
    s+=f'<ellipse cx="{cx-70}" cy="650" rx="70" ry="14" fill="#f6c25b" stroke="none" opacity=".25"/><ellipse cx="{cx+70}" cy="650" rx="70" ry="14" fill="#f6c25b" stroke="none" opacity=".25"/>'
    # path
    s+=f'<path d="M{cx-30} 630 Q{cx-60} 780 {cx-140} {H} L{cx+120} {H} Q{cx+30} 780 {cx+30} 630 Z" fill="#b5c0d6" stroke="none"/>'
    # foreground pines
    s+=pine(40, 900, 340)+pine(510, 940, 380)+pine(-10, 960, 220)
    s+=snowflakes(120)
    # fence
    for i in range(6): s+=f'<rect x="{110+i*14}" y="640" width="8" height="40" fill="#5c3d24" stroke-width="2"/>'
    return wrap(s,d)

# ---------- 2. interior ----------
def interior():
    s=""
    # log walls
    for i in range(30):
        y=i*24
        s+=f'<rect x="0" y="{y}" width="{W}" height="24" fill="{"#8a6446" if i%2 else "#7d5a3e"}" stroke-width="2"/>'
    # window back wall
    wx,wy=200,190
    s+=f'<rect x="{wx-14}" y="{wy-14}" width="168" height="198" fill="#5c3d24"/>'
    s+=f'<rect x="{wx}" y="{wy}" width="140" height="170" fill="#1b2340"/>'
    s+=f'<g clip-path="url(#win)">'+"".join(pine(wx+10+i*30, wy+170, 90+(i*23)%40, "#0f1626") for i in range(6))+f'<circle cx="{wx+110}" cy="{wy+36}" r="14" fill="#f1efe6"/>'+stars(30,700,5)+'</g>'
    s+=f'<path d="M{wx+70} {wy} V{wy+170} M{wx} {wy+80} H{wx+140}" stroke="#5c3d24" stroke-width="8"/>'
    s+=f'<rect x="{wx-20}" y="{wy+170}" width="180" height="14" fill="#6b4a33"/>'
    # frost corners
    s+=f'<path d="M{wx} {wy} q30 4 40 0 q-10 14 -40 30 Z M{wx+140} {wy+170} q-30 -4 -44 0 q14 -14 44 -34 Z" fill="#dfe8f5" stroke="none" opacity=".7"/>'
    # curtains
    s+=f'<path d="M{wx-24} {wy-24} h46 q-10 100 6 214 h-52 Z" fill="#a83a3a"/><path d="M{wx+164} {wy-24} h-46 q10 100 -6 214 h52 Z" fill="#a83a3a"/>'
    s+=f'<rect x="{wx-34}" y="{wy-30}" width="228" height="8" rx="4" fill="#3b2a1e"/>'
    # calendar + hooks with vatnik
    s+=f'<rect x="420" y="160" width="70" height="86" fill="#f2efe6"/><rect x="420" y="160" width="70" height="22" fill="#c0392f"/>'
    for r in range(4):
        for c in range(5): s+=f'<rect x="{426+c*12}" y="{190+r*13}" width="8" height="8" fill="#bbb" stroke="none"/>'
    s+=f'<g transform="translate(340 100)"><path d="M30 200 h120" stroke-width="6"/>'
    s+=f'<path d="M60 206 L44 330 L120 330 L104 206 Z" fill="#5a6b3f"/><path d="M60 206 q22 18 44 0" fill="#7a5434"/>'
    s+=f'<path d="M126 206 q-8 20 0 40 q16 4 22 -10 q-4 -26 -22 -30 Z" fill="#5c3d24"/></g>'
    # floor
    s+=f'<rect x="0" y="640" width="{W}" height="{H-640}" fill="#6b4a33"/>'
    for i in range(1,8): s+=f'<path d="M0 {640+i*42} H{W}" stroke-width="2"/>'
    s+=f'<rect x="0" y="632" width="{W}" height="12" fill="#4a3324"/>'
    # rug
    s+=f'<rect x="150" y="760" width="260" height="90" rx="6" fill="#8c3b2e"/>'
    for i,c in enumerate(["#d9a441","#3f6b4c","#2f4f7a","#d9a441","#3f6b4c"]):
        s+=f'<rect x="{164+i*48}" y="770" width="40" height="70" fill="{c}" stroke-width="2"/>'
    # Russian stove left
    s+=f'<rect x="0" y="300" width="150" height="350" fill="#efe9df"/>'
    s+=f'<rect x="0" y="290" width="160" height="18" fill="#e2dbcf"/>'
    s+=f'<rect x="30" y="140" width="60" height="150" fill="#efe9df"/>'
    for (bx,by) in [(10,330),(100,360),(20,560),(110,600),(60,410)]:
        s+=f'<rect x="{bx}" y="{by}" width="26" height="12" fill="#b9573d" stroke-width="2"/>'
    s+=f'<path d="M30 480 h80 v70 h-80 Z" fill="#2a2420"/><path d="M40 540 q14 -40 20 -10 q10 -36 22 0 q8 -24 18 10 Z" fill="#f0883a" stroke="none"/>'
    s+=f'<rect x="26" y="474" width="88" height="10" fill="#555"/>'
    s+=f'<rect x="40" y="420" width="60" height="30" fill="#3a3a3a"/>'
    # table right with radio + kerosene lamp
    s+=f'<rect x="330" y="560" width="200" height="16" fill="#7a5434"/>'
    s+=f'<rect x="346" y="576" width="12" height="80" fill="#5c3d24"/><rect x="500" y="576" width="12" height="80" fill="#5c3d24"/>'
    # radio
    s+=f'<rect x="440" y="500" width="70" height="60" rx="6" fill="#3b3e42"/>'
    for i in range(4): s+=f'<path d="M448 {512+i*7} h30" stroke="#1f2023" stroke-width="2.5"/>'
    s+=f'<circle cx="494" cy="520" r="9" fill="#555"/><rect x="448" y="542" width="54" height="10" fill="#8fb37a" stroke-width="2"/>'
    s+=f'<path d="M500 500 V440" stroke-width="4"/><circle cx="500" cy="438" r="4" fill="#e33" stroke-width="2"/>'
    # lamp
    s+=f'<circle cx="380" cy="510" r="60" fill="#f6c25b" stroke="none" opacity=".18"/>'
    s+=f'<path d="M366 556 h28 l-4 -18 h-20 Z" fill="#c9a640"/><ellipse cx="380" cy="512" rx="16" ry="24" fill="#fbe7a8" opacity=".9"/><rect x="372" y="482" width="16" height="8" fill="#555"/>'
    # mug
    s+=f'<rect x="408" y="534" width="20" height="26" rx="3" fill="#2f7a7d"/>'
    return wrap(s, f'<clipPath id="win"><rect x="200" y="190" width="140" height="170"/></clipPath>')

# ---------- 3. window at night with light in forest ----------
def window_view():
    s=f'<rect width="{W}" height="{H}" fill="#1a1f33" stroke="none"/>'
    # outside
    s+=f'<rect x="60" y="120" width="420" height="620" fill="#141a2e"/>'
    inner=stars(60,400,9)
    inner+="".join(pine(70+i*40, 560, 150+(i*31)%80, "#0b1120", True) for i in range(10))
    inner+=f'<rect x="60" y="555" width="420" height="200" fill="#3a4766" stroke="none"/>'
    # distant flashlight glow between trees
    inner+=f'<circle cx="300" cy="520" r="46" fill="#fff3b0" stroke="none" opacity=".18"/><circle cx="300" cy="520" r="20" fill="#fff3b0" stroke="none" opacity=".35"/><circle cx="300" cy="520" r="6" fill="#fffbe0" stroke="none"/>'
    inner+=f'<path d="M300 520 L250 760 L350 760 Z" fill="#fff3b0" stroke="none" opacity=".12"/>'
    inner+="".join(pine(90+i*70, 760, 260, "#070b16", False) for i in (0,5))
    inner+=snowflakes(60,4)
    s+=f'<g clip-path="url(#w)">{inner}</g>'
    # frame
    s+=f'<path d="M270 120 V740 M60 360 H480" stroke="#e9e4da" stroke-width="16"/>'
    s+=f'<rect x="60" y="120" width="420" height="620" fill="none" stroke="#e9e4da" stroke-width="18"/>'
    s+=f'<rect x="51" y="111" width="438" height="638" fill="none" stroke-width="3"/>'
    # frost
    for (x,y,sx,sy) in [(69,129,1,1),(471,129,-1,1),(69,731,1,-1),(471,731,-1,-1)]:
        s+=f'<path d="M{x} {y} q{60*sx} {4*sy} {90*sx} 0 q{-30*sx} {30*sy} {-90*sx} {70*sy} Z" fill="#dfe8f5" stroke="none" opacity=".55"/>'
    # sill + curtains + geranium
    s+=f'<rect x="30" y="740" width="480" height="26" fill="#e9e4da"/>'
    s+=f'<rect x="0" y="766" width="{W}" height="{H}" fill="#4b3b33" stroke="none"/>'
    s+=f'<path d="M0 80 h90 q-20 360 10 700 h-100 Z" fill="#7d2b30"/><path d="M{W} 80 h-90 q20 360 -10 700 h100 Z" fill="#7d2b30"/>'
    s+=f'<rect x="0" y="70" width="{W}" height="14" rx="6" fill="#3b2a1e"/>'
    s+=f'<path d="M400 740 l-6 -40 h44 l-6 40 Z" fill="#b9573d"/><path d="M416 700 q-20 -30 -6 -50 M416 700 q20 -34 4 -56" stroke="#3f6b4c" stroke-width="4" fill="none"/>'
    s+=f'<circle cx="408" cy="646" r="12" fill="#d84a5a"/><circle cx="424" cy="640" r="12" fill="#d84a5a"/>'
    return wrap(s, '<clipPath id="w"><rect x="60" y="120" width="420" height="620"/></clipPath>')

# ---------- 4. rule card ----------
def rule_card():
    d='<radialGradient id="rg" cx=".5" cy=".28" r=".8"><stop offset="0" stop-color="#7a2a2a"/><stop offset=".5" stop-color="#3a1416"/><stop offset="1" stop-color="#1a0b0c"/></radialGradient>'
    s=f'<rect width="{W}" height="{H}" fill="url(#rg)" stroke="none"/>'
    for i in range(24):
        a=i*15
        s+=f'<path d="M270 270 L{270+900*__import__("math").cos(__import__("math").radians(a))} {270+900*__import__("math").sin(__import__("math").radians(a))} L{270+900*__import__("math").cos(__import__("math").radians(a+6))} {270+900*__import__("math").sin(__import__("math").radians(a+6))} Z" fill="#000" stroke="none" opacity=".18"/>'
    s+=f'<circle cx="270" cy="270" r="120" fill="#f6c25b" stroke="none" opacity=".18"/>'
    s+=f'<text x="270" y="200" text-anchor="middle" font-family="DejaVu Sans" font-weight="bold" font-size="22" fill="#fff" stroke="none">ПРАВИЛО</text>'
    s+=f'<circle cx="270" cy="262" r="46" fill="#d6262e" stroke="#fff" stroke-width="6"/>'
    s+=f'<text x="270" y="282" text-anchor="middle" font-family="DejaVu Sans" font-weight="bold" font-size="56" fill="#fff" stroke="none">1</text>'
    # paper note
    s+=f'<path d="M80 350 L462 338 L470 440 L84 452 Z" fill="#e9d7ad" stroke-width="2"/>'
    s+=f'<circle cx="200" cy="400" r="40" fill="#d9c493" stroke="none" opacity=".6"/><circle cx="380" cy="380" r="30" fill="#d9c493" stroke="none" opacity=".6"/>'
    s+=f'<text x="275" y="404" text-anchor="middle" font-family="DejaVu Serif" font-style="italic" font-size="21" fill="#4a3a8a" stroke="none">Не топи печь после полуночи</text>'
    return wrap(s,d)

for name,f in [("01_storozhka_snaruzhi",exterior),("02_komnata_pech_raciya",interior),("03_okno_svet_v_lesu",window_view),("04_kartochka_pravila",rule_card)]:
    open(f"{OUT}/{name}.svg","w").write(f())
print("ok")
