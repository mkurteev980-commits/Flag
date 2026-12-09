import sys; sys.argv=["x"]
from gen import svg, eyes, head, neck, nose, mouth_o, OL, SKIN

def grandson_warm():
    cx, cy = 200, 170
    SW_C = "#d9a441"; SW_D = "#b8862c"
    VEST = "#2f4f7a"; VEST_D = "#223a5c"
    s = ""
    # warm trousers (wadded, gray)
    for lx in (cx-52, cx+4):
        s += f'<rect x="{lx}" y="440" width="48" height="160" rx="10" fill="#5d6166"/>'
        for i in range(1, 4):
            s += f'<path d="M{lx+4} {440+i*38} q20 6 40 0" stroke="#45484c" stroke-width="3" fill="none"/>'
    # valenki (felt boots)
    for lx in (cx-56, cx+2):
        s += f'<path d="M{lx} 580 h54 v70 q0 18 -18 18 h-48 q-10 0 -8 -12 q4 -10 20 -10 Z" fill="#9a9184"/>'
        s += f'<path d="M{lx+4} 596 h46" stroke="#7b7367" stroke-width="3"/>'
    # arms: chunky knit sleeves with cuffs + mittens
    for side in (-1, 1):
        ax = cx - 118 if side < 0 else cx + 82
        s += f'<rect x="{ax}" y="282" width="36" height="190" rx="16" fill="{SW_C}"/>'
        for i in range(1, 6):
            s += f'<path d="M{ax+4} {282+i*30} h28" stroke="{SW_D}" stroke-width="3"/>'
        s += f'<rect x="{ax-2}" y="456" width="40" height="22" rx="7" fill="{SW_D}"/>'
        # mitten
        s += f'<path d="M{ax+2} 478 h32 v26 q0 18 -16 18 q-16 0 -16 -18 Z" fill="#c0392f"/>'
        s += f'<path d="M{ax + (36 if side>0 else 0)} 486 q{10*side} 2 {8*side} 16" fill="#c0392f"/>'
    # sweater body
    s += f'<rect x="{cx-86}" y="262" width="172" height="200" rx="28" fill="{SW_C}"/>'
    # cable knit columns
    for x in (cx-50, cx, cx+50):
        for i in range(6):
            y = 290 + i*28
            s += f'<path d="M{x-8} {y} q8 12 16 0 M{x-8} {y+14} q8 -12 16 0" stroke="{SW_D}" stroke-width="3" fill="none"/>'
    s += f'<rect x="{cx-86}" y="438" width="172" height="24" rx="8" fill="{SW_D}"/>'
    # vest (quilted) over sweater
    s += f'<path d="M{cx-88} 270 Q{cx-90} 260 {cx-56} 258 L{cx-24} 300 L{cx-24} 446 L{cx-90} 446 Z" fill="{VEST}"/>'
    s += f'<path d="M{cx+88} 270 Q{cx+90} 260 {cx+56} 258 L{cx+24} 300 L{cx+24} 446 L{cx+90} 446 Z" fill="{VEST}"/>'
    for i in range(1, 5):
        y = 290 + i*32
        s += f'<path d="M{cx-88} {y} H{cx-26} M{cx+26} {y} H{cx+88}" stroke="{VEST_D}" stroke-width="3"/>'
    s += f'<rect x="{cx-76}" y="390" width="34" height="26" rx="4" fill="{VEST_D}"/>'
    # turtleneck
    s += neck(cx, 224, 34, 24)
    s += f'<rect x="{cx-40}" y="236" width="80" height="40" rx="14" fill="{SW_C}"/>'
    for i in range(1, 4):
        s += f'<path d="M{cx-40} {236+i*10} h80" stroke="{SW_D}" stroke-width="2.5"/>'
    # head
    s += head(cx, cy)
    # freckles
    for dx, dy in [(-46, 34), (-38, 40), (-52, 42), (46, 34), (38, 40), (52, 42)]:
        s += f'<circle cx="{cx+dx}" cy="{cy+dy}" r="2.2" fill="#b0643a" stroke="none"/>'
    s += eyes(cx, cy + 10, worried=False)
    # bowl cut with long fringe (covers brows)
    c = "#c4672d"; cd = "#a2521f"
    s += (f'<path d="M{cx-72} {cy+20} Q{cx-80} {cy-96} {cx} {cy-98} Q{cx+80} {cy-96} {cx+72} {cy+20} '
          f'L{cx+60} {cy+22} L{cx+58} {cy-14} '
          f'Q{cx+40} {cy-6} {cx+30} {cy-16} Q{cx+14} {cy-4} {cx+4} {cy-18} Q{cx-10} {cy-4} {cx-22} {cy-18} '
          f'Q{cx-38} {cy-4} {cx-58} {cy-14} L{cx-60} {cy+22} Z" fill="{c}"/>')
    for x in (-40, -16, 10, 34):
        s += f'<path d="M{cx+x} {cy-70} q4 30 {-2 if x<0 else 2} 46" stroke="{cd}" stroke-width="3" fill="none"/>'
    s += nose(cx, cy + 38) + mouth_o(cx + 2, cy + 58)
    return svg(400, 700, s)

open("out2/03_vnuk.svg","w").write(grandson_warm())
print("ok")
