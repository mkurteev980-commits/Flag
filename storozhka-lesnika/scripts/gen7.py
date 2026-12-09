"""Animation parts: grandpa (legs/arms/upper, mouth & blink), boy blink, monster jaw, cat, cat-free interior."""
import sys, os, subprocess
sys.argv = ["x"]
from gen import svg, eyes, head, neck, nose, blush, OL, SKIN
import gen2
from gen2 import VAT, VAT_D, BEARD, BEARD_SH, vatnik_pattern, ushanka, radio
import gen3, gen4, gen6

P = "/home/claude/parts"; os.makedirs(P, exist_ok=True)
def save(name, s, W=400, H=700, z=2):
    open(f"{P}/{name}.svg", "w").write(svg(W, H, s) if not s.startswith("<svg") else s)
    subprocess.run(["rsvg-convert", "-z", str(z), f"{P}/{name}.svg", "-o", f"{P}/{name}.png"], check=True)

cx, cy = 200, 180
SK = "#efc39d"

def leg(lx):
    return (f'<rect x="{lx}" y="478" width="42" height="170" rx="6" fill="#33372f"/>'
            f'<path d="M{lx} 568 h46 v90 h14 q4 14 -6 16 h-54 Z" fill="#1f1f22"/>')

def arm(ax, with_radio=False):
    s = f'<rect x="{ax}" y="282" width="30" height="206" rx="14" fill="{VAT}"/>'
    s += f'<circle cx="{ax+15}" cy="496" r="15" fill="{SK}"/>'
    if with_radio:
        s += radio(cx + 98, 430, 0.9)
        s += f'<path d="M{cx+116} 440 q-4 -30 -20 -50" stroke="#2f2f33" stroke-width="3" fill="none"/>'
    return s

def beard_body(x, y):
    g = (f'<path d="M{x-58} {y+6} Q{x-62} {y+80} {x-22} {y+112} Q{x} {y+128} {x+22} {y+112} '
         f'Q{x+62} {y+80} {x+58} {y+6} Q{x+40} {y+34} {x} {y+28} Q{x-40} {y+34} {x-58} {y+6} Z" fill="{BEARD}"/>')
    g += f'<path d="M{x-20} {y+60} q4 18 -2 34 M{x+18} {y+62} q-4 18 2 34 M{x} {y+80} v26" stroke="{BEARD_SH}" stroke-width="3" fill="none"/>'
    return g
def moustache(x, y):
    return f'<path d="M{x} {y+30} Q{x-24} {y+22} {x-38} {y+44} Q{x-16} {y+44} {x} {y+36} Q{x+16} {y+44} {x+38} {y+44} Q{x+24} {y+22} {x} {y+30} Z" fill="{BEARD}"/>'

def upper(mouth=0, blink=False):
    L, top, w, h = 112, 268, 176, 230
    s = f'<rect x="{L}" y="{top}" width="{w}" height="{h}" rx="26" fill="{VAT}"/>' + vatnik_pattern(L, top, w, h)
    s += neck(cx, 232).replace(SKIN, SK)
    s += head(cx, cy, 64, 74).replace(SKIN, SK)
    s += ushanka(cx, cy)
    for side in (-1, 1):
        x = cx + side * 24
        if blink:
            s += f'<path d="M{x-14} {cy+2} Q{x} {cy+9} {x+14} {cy+2}" fill="none" stroke-width="3.5"/>'
        else:
            s += f'<ellipse cx="{x}" cy="{cy+2}" rx="14" ry="11" fill="#fff"/>'
            s += f'<path d="M{x-15} {cy} Q{x} {cy-9} {x+15} {cy}" fill="{SK}" stroke-width="3"/>'
            s += f'<circle cx="{x+2}" cy="{cy+5}" r="4.5" fill="{OL}" stroke="none"/>'
        s += f'<path d="M{x-20} {cy-18} Q{x} {cy-30} {x+20} {cy-16}" stroke="#d8d8d8" stroke-width="10"/>'
    s += f'<ellipse cx="{cx}" cy="{cy+32}" rx="13" ry="11" fill="#e79f86"/>'
    s += blush(cx, cy + 30, 44)
    by = cy + 16
    s += beard_body(cx, by)
    ry = [2.5, 8, 14][mouth]
    s += f'<ellipse cx="{cx}" cy="{by+48+ry*0.4}" rx="{13+mouth*2}" ry="{ry}" fill="#5a1f1a" stroke-width="3"/>'
    if mouth: s += f'<ellipse cx="{cx}" cy="{by+50+ry*0.9}" rx="{7+mouth}" ry="{ry*0.35}" fill="#d96a6a" stroke="none"/>'
    s += moustache(cx, by)
    return s

def build_grandpa():
    save("ded_legL", leg(152)); save("ded_legR", leg(206))
    save("ded_armL", arm(86)); save("ded_armR", arm(284, True))
    for m in range(3):
        save(f"ded_up_m{m}", upper(m))
    save("ded_up_blink", upper(0, True))
    # pivots (svg units)
    return {"legL": (173, 480), "legR": (227, 480), "armL": (101, 292), "armR": (299, 292)}

def build_boy():
    full = gen4.grandson_warm()
    e = eyes(200, 180, worried=False)
    assert e in full
    closed = ""
    for x in (174, 226):
        closed += f'<path d="M{x-18} 180 Q{x} 192 {x+18} 180" fill="none" stroke="{OL}" stroke-width="4"/>'
    calm_mouth_old = '<ellipse cx="202" cy="228"'
    for name, s in [("boy", full), ("boy_blink", full.replace(e, closed))]:
        open(f"{P}/{name}.svg", "w").write(s)
        subprocess.run(["rsvg-convert", "-z", "2", f"{P}/{name}.svg", "-o", f"{P}/{name}.png"], check=True)
    calm = open("/home/claude/out2/03_vnuk_spokoen.svg").read()
    for name, s in [("boyc", calm), ("boyc_blink", calm.replace(e, closed))]:
        open(f"{P}/{name}.svg", "w").write(s)
        subprocess.run(["rsvg-convert", "-z", "2", f"{P}/{name}.svg", "-o", f"{P}/{name}.png"], check=True)

def build_monster():
    for j, jaw in enumerate((0, 16, 34)):
        open(f"{P}/mon_j{j}.svg", "w").write(gen3.monster(jaw))
        subprocess.run(["rsvg-convert", "-z", "2", f"{P}/mon_j{j}.svg", "-o", f"{P}/mon_j{j}.png"], check=True)

def build_cat():
    cxk, cyk = 60, 276
    s = f'<path d="M{cxk-24} {cyk} q-6 -20 16 -24 q26 -4 34 12 q4 12 -4 12 Z" fill="#f0a050"/>'
    s += f'<path d="M{cxk-6} {cyk-14} l4 8 M{cxk+6} {cyk-18} l3 8 M{cxk-14} {cyk-8} l3 6" stroke="#c97a30" stroke-width="2"/>'
    head_ = f'<circle cx="{cxk+24}" cy="{cyk-10}" r="11" fill="#f0a050"/><path d="M{cxk+16} {cyk-18} l2 -10 l6 6 M{cxk+28} {cyk-20} l4 -9 l4 9" fill="#f0a050" stroke-width="2"/>'
    head_ += f'<path d="M{cxk+19} {cyk-10} q3 3 6 0 M{cxk+27} {cyk-10} q3 3 6 0" stroke-width="1.6" fill="none"/><circle cx="{cxk+24}" cy="{cyk-5}" r="1.5" fill="#d0607a" stroke="none"/>'
    tail = f'<path d="M{cxk-22} {cyk-2} q-14 -2 -12 -14" stroke="#f0a050" stroke-width="7" fill="none"/><path d="M{cxk-22} {cyk-2} q-14 -2 -12 -14" stroke="{OL}" stroke-width="1.5" fill="none"/>'
    full = lambda body: f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 70" width="120" height="70"><g transform="translate({-(cxk-40)} {-(cyk-50)})" stroke="{OL}" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round">{body}</g></svg>'
    for name, b in [("cat_body", s), ("cat_head", head_), ("cat_tail", tail)]:
        open(f"{P}/{name}.svg", "w").write(full(b))
        subprocess.run(["rsvg-convert", "-z", "2", f"{P}/{name}.svg", "-o", f"{P}/{name}.png"], check=True)
    # top-left of the 120x70 box in bg svg coords = (cxk-40, cyk-50) = (20, 226) -> x2 = (40, 452)

def build_bg():
    gen6.NO_CAT = True
    gen6.R.seed(7)
    open(f"{P}/int_nocat.svg", "w").write(gen6.interior())
    subprocess.run(["rsvg-convert", "-z", "2", f"{P}/int_nocat.svg", "-o", f"{P}/int_nocat.png"], check=True)

if __name__ == "__main__":
    print(build_grandpa()); build_boy(); build_monster(); build_cat(); build_bg(); print("parts ok")
