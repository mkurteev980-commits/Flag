import sys; sys.argv=["x"]
from gen2 import *
from gen import svg, OL

SK = "#aeb9bb"; SK_D = "#8a9698"

def monster(jaw=0):
    cx, cy = 230, 210
    s = ""
    # flashlight beam on ground (dropped-ish, held low)
    s += f'<path d="M352 690 L452 650 L452 750 Z" fill="#fff3b0" stroke="none" opacity=".45"/>'
    # legs: thin, bent, ragged trousers
    s += f'<path d="M{cx-44} 560 L{cx-60} 660 L{cx-40} 740 L{cx-14} 740 L{cx-30} 660 L{cx-16} 560 Z" fill="#2c3029"/>'
    s += f'<path d="M{cx+16} 560 L{cx+34} 660 L{cx+16} 740 L{cx+42} 740 L{cx+62} 660 L{cx+44} 560 Z" fill="#2c3029"/>'
    s += f'<path d="M{cx-62} 728 h56 v16 h-62 Z M{cx+10} 728 h56 v16 h-62 Z" fill="#1a1a1c"/>'
    # long arms with claws
    for side in (-1, 1):
        sx = cx + side * 92
        ex = cx + side * 122
        s += f'<path d="M{sx-14} 330 Q{ex} 480 {ex-12*side} 640 L{ex+16*side} 640 Q{ex+24*side} 480 {sx+14} 330 Z" fill="{VAT}"/>'
        # rag cuff
        s += f'<path d="M{ex-16*side} 630 l8 18 l8 -12 l8 16 l8 -14 l2 -10 Z" fill="{VAT_D}"/>'
        hx, hy = ex + 2*side, 660
        s += f'<ellipse cx="{hx}" cy="{hy}" rx="16" ry="20" fill="{SK}"/>'
        for i in range(-2, 2):
            fx = hx + i*9 + 4
            s += f'<path d="M{fx-3} {hy+12} Q{fx} {hy+48} {fx+2} {hy+64} Q{fx+6} {hy+44} {fx+5} {hy+12} Z" fill="{SK}"/>'
            s += f'<path d="M{fx+1} {hy+58} L{fx+2} {hy+74}" stroke="#1a1a1c" stroke-width="4"/>'
    # flashlight in right hand
    s += f'<rect x="{cx+108}" y="672" width="40" height="14" rx="4" fill="#2f3a2a" transform="rotate(-25 {cx+108} 672)"/>'
    # hunched torso (vatnik, torn)
    s += (f'<path d="M{cx-96} 330 Q{cx-110} 450 {cx-80} 570 L{cx-66} 556 L{cx-54} 578 L{cx-36} 560 L{cx-16} 582 L{cx} 562 '
          f'L{cx+18} 584 L{cx+36} 560 L{cx+56} 580 L{cx+70} 556 L{cx+82} 570 Q{cx+110} 450 {cx+96} 330 Q{cx} 290 {cx-96} 330 Z" fill="{VAT}"/>')
    for i in range(1, 6):
        y = 330 + i*42
        s += f'<path d="M{cx-98+ (i*2)} {y} Q{cx} {y+8} {cx+98-(i*2)} {y}" stroke="{VAT_D}" stroke-width="3" fill="none"/>'
    s += f'<path d="M{cx} 320 V560" stroke="{VAT_D}" stroke-width="3"/>'
    # tear holes with ribs showing
    s += f'<path d="M{cx-60} 420 q20 -14 36 4 q-6 30 -34 26 Z" fill="#1c1f1a"/>'
    for i in range(3):
        s += f'<path d="M{cx-54} {428+i*8} q14 -4 24 2" stroke="{SK}" stroke-width="3" fill="none"/>'
    # belt
    s += f'<path d="M{cx-104} 500 Q{cx} 516 {cx+104} 500 v16 Q{cx} 532 {cx-104} 516 Z" fill="#4a3324"/>'
    # snow on shoulders
    s += f'<path d="M{cx-100} 336 q24 -18 50 -4 q-26 10 -50 4 Z M{cx+50} 332 q26 -14 50 4 q-26 6 -50 -4 Z" fill="#fff" stroke-width="3"/>'
    # long neck forward
    s += f'<path d="M{cx-18} 250 L{cx-24} 330 L{cx+24} 330 L{cx+18} 250 Z" fill="{SK}"/>'
    s += f'<path d="M{cx-12} 280 h24 M{cx-14} 300 h28" stroke="{SK_D}" stroke-width="3"/>'
    # antlers / branches through hat
    def branch(x0, y0, d):
        g = f'<path d="M{x0} {y0} Q{x0+20*d} {y0-60} {x0+50*d} {y0-120}" stroke="#3b2a1e" stroke-width="12" fill="none"/>'
        g += f'<path d="M{x0} {y0} Q{x0+20*d} {y0-60} {x0+50*d} {y0-120}" stroke="#5a4130" stroke-width="6" fill="none"/>'
        for (a, b, c, e) in [(12, -40, 46, -64), (30, -84, 72, -96), (40, -104, 34, -150)]:
            g += f'<path d="M{x0+a*d} {y0+b} L{x0+c*d} {y0+e}" stroke="#3b2a1e" stroke-width="8"/>'
            g += f'<path d="M{x0+a*d} {y0+b} L{x0+c*d} {y0+e}" stroke="#5a4130" stroke-width="3"/>'
        return g
    s += branch(cx-34, cy-80, -1) + branch(cx+34, cy-80, 1)
    # elongated head
    s += f'<ellipse cx="{cx}" cy="{cy+10}" rx="60" ry="92" fill="{SK}"/>'
    # cracks
    s += f'<path d="M{cx+30} {cy-60} l-10 18 l8 10 l-12 16 M{cx-40} {cy+50} l10 10 l-6 14" stroke="{SK_D}" stroke-width="3" fill="none"/>'
    # torn ushanka
    s += f'<path d="M{cx-64} {cy-40} Q{cx-60} {cy-120} {cx} {cy-124} Q{cx+60} {cy-120} {cx+64} {cy-40} L{cx+50} {cy-56} L{cx+36} {cy-40} L{cx+20} {cy-58} L{cx} {cy-44} L{cx-18} {cy-60} L{cx-36} {cy-42} L{cx-50} {cy-58} Z" fill="#3f4a2e"/>'
    s += f'<path d="M{cx-72} {cy-50} Q{cx-86} {cy+20} {cx-64} {cy+54} L{cx-54} {cy-20} Z" fill="{FUR_D}"/>'
    s += f'<path d="M{cx+72} {cy-50} Q{cx+86} {cy+20} {cx+64} {cy+54} L{cx+54} {cy-20} Z" fill="{FUR_D}"/>'
    s += f'<path d="M{cx-60} {cy-110} Q{cx} {cy-140} {cx+60} {cy-110} Q{cx} {cy-122} {cx-60} {cy-110} Z" fill="#fff" stroke-width="3"/>'
    # hollow eyes with glowing pupils
    for side in (-1, 1):
        x = cx + side*26
        s += f'<ellipse cx="{x}" cy="{cy-8}" rx="20" ry="26" fill="#0d0b0b" transform="rotate({side*-12} {x} {cy-8})"/>'
        s += f'<circle cx="{x}" cy="{cy-4}" r="9" fill="#f6e27a" stroke="none" opacity=".35"/>'
        s += f'<circle cx="{x}" cy="{cy-4}" r="4" fill="#fff7c2" stroke="none"/>'
        s += f'<path d="M{x-6*side} {cy+18} q2 20 -2 34" stroke="#0d0b0b" stroke-width="3" fill="none"/>'  # dark streak
    # nose holes
    s += f'<path d="M{cx-6} {cy+28} l-3 8 M{cx+6} {cy+28} l3 8" stroke-width="4"/>'
    # ragged beard (gray, stringy) behind mouth
    s += (f'<path d="M{cx-56} {cy+40} L{cx-50} {cy+130} L{cx-36} {cy+110} L{cx-28} {cy+156} L{cx-14} {cy+120} L{cx} {cy+170} '
          f'L{cx+14} {cy+122} L{cx+28} {cy+156} L{cx+36} {cy+112} L{cx+50} {cy+132} L{cx+56} {cy+40} Q{cx} {cy+80} {cx-56} {cy+40} Z" fill="#c4c8c6"/>')
    # ear-to-ear mouth with sharp teeth
    my = cy + 58
    s += f'<path d="M{cx-58} {my-18} Q{cx} {my+60+jaw} {cx+58} {my-18} Q{cx} {my+10} {cx-58} {my-18} Z" fill="#1a0c0c"/>'
    for i in range(-5, 6):
        tx = cx + i*9.5
        ty = my + 2 - abs(i)*2.6
        s += f'<path d="M{tx-4} {ty-2} L{tx} {ty+10} L{tx+4} {ty-2} Z" fill="#f1ecd8" stroke-width="1.5"/>'
        by = my + 24 + jaw*0.75 - abs(i)*3.4
        s += f'<path d="M{tx-4} {by+4} L{tx} {by-8} L{tx+4} {by+4} Z" fill="#f1ecd8" stroke-width="1.5"/>'
    # drool
    s += f'<path d="M{cx+20} {my+22} q2 16 -1 24 q-4 -6 -2 -14" fill="#cfd9db" stroke-width="2"/>'
    return svg(460, 860, "<g transform=\"translate(0 60)\">" + s + "</g>")

if __name__ == "__main__":
    open("out2/02_ded_dvoynik_noch.svg","w").write(monster())
    print("ok")
