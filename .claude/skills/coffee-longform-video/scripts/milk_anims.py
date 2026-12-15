#!/usr/bin/env python3
"""Animated milk-steaming diagrams for Coffee Zone (Barista Academy Ep. 3), same look as cup_anims.py.

Usage: python3 milk_anims.py <out_dir> [name ...]

Scenes (timed to the Video 3 voice lines): m_microfoam (V06), m_pitcher (V09), m_stretch (V13), m_air (V16),
m_texture (V18), m_temp (V20), m_hot (V22). Reuses the helpers, background and renderer of cup_anims.py.
"""
import math, os, random, sys
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cup_anims as ca
from cup_anims import P, ramp, ease, mix, text, title, label, leader, bracket, darrow, AMBER, CREAM, RED, GREEN

STEEL, STEEL_D = (190, 196, 204), (120, 126, 134)
MILKC, FOAMC = (236, 232, 222), (252, 250, 245)

def pitcher(d, t, cx, base, h, bw, tw, milk, foam=0.0, appear=0.0, a_override=None):
    """side view of a steel milk pitcher, spout on the left, handle on the right.
    milk / foam = fractions of the inner height (foam sits on top of the milk). returns (y_bottom, y_milk_top, y_foam_top, wid)"""
    a = ramp(t, appear, 0.45) if a_override is None else a_override
    if a <= 0: return None
    dy = (1 - a) * 30; base += dy
    def wid(y): return bw + (tw - bw) * (base - y) / h
    ins = 8; y0 = base - ins; ih = h - ins - 40
    ym = y0 - milk * ih; yf = ym - foam * ih
    for ya, yb, col, kind in ((y0, ym, MILKC, "milk"), (ym, yf, FOAMC, "foam")):
        if ya - yb < 0.5: continue
        wa, wb = wid(ya) - 2 * ins, wid(yb) - 2 * ins
        d.polygon([tuple(P(*p)) for p in [(cx - wa / 2, ya), (cx + wa / 2, ya), (cx + wb / 2, yb), (cx - wb / 2, yb)]], fill=col + (int(255 * a),))
        if kind == "foam":
            rnd = random.Random(int(cx))
            for _ in range(int((ya - yb) * wb / 700) + 4):
                bx = cx + rnd.uniform(-wb / 2 + 8, wb / 2 - 8); by = rnd.uniform(yb + 3, ya - 3); r = rnd.uniform(2, 4)
                d.ellipse(P(bx - r, by - r, bx + r, by + r), outline=(205, 200, 190, int(170 * a)), width=S1())
    top = base - h
    body = [(cx - tw / 2, top + 40), (cx - bw / 2, base), (cx + bw / 2, base), (cx + tw / 2, top)]
    d.line([tuple(P(*p)) for p in body], fill=STEEL + (int(255 * a),), width=7 * ca.S, joint="curve")
    # spout: left rim rises to a lip
    d.line([tuple(P(*p)) for p in [(cx - tw / 2, top + 40), (cx - tw / 2 - 38, top - 6)]], fill=STEEL + (int(255 * a),), width=7 * ca.S)
    d.line([tuple(P(*p)) for p in [(cx - tw / 2 - 38, top - 6), (cx + tw / 2, top)]], fill=STEEL_D + (int(140 * a),), width=3 * ca.S)
    # handle
    hx = cx + (tw + bw) / 4 + 6; hy = base - h * 0.5; r = h * 0.26
    d.arc(P(hx - r * 0.5, hy - r, hx + r * 0.8, hy + r), 280, 80, fill=STEEL + (int(235 * a),), width=12 * ca.S)
    d.line(P(cx - bw / 2 + 22, base - 24, cx - tw / 2 + 26, top + 70), fill=(255, 255, 255, int(40 * a)), width=8 * ca.S)
    return (y0, ym, yf, wid)

def S1(): return ca.S

def wand(d, a, x_tip, y_tip, col=(170, 175, 182)):
    if a <= 0: return
    d.line(P(x_tip + 330, y_tip - 520, x_tip + 40, y_tip - 60), fill=col + (int(255 * a),), width=20 * ca.S)
    d.line(P(x_tip + 40, y_tip - 60, x_tip, y_tip), fill=col + (int(255 * a),), width=16 * ca.S)
    d.ellipse(P(x_tip - 10, y_tip - 6, x_tip + 10, y_tip + 8), fill=(110, 114, 120, int(255 * a)))

def bubbles_in(d, t, a, x, y, n=7, spread=60, depth=120, rate=1.2, big=False):
    """bubbles pulled in at the tip and drifting down/away (stretching)"""
    rnd = random.Random(3)
    for i in range(n):
        ph = (t * rate + i / n) % 1.0
        bx = x + rnd.uniform(-spread, spread) * ph; by = y + depth * ph * rnd.uniform(0.4, 1.0)
        r = (rnd.uniform(9, 16) if big else rnd.uniform(3, 6)) * (1 - 0.5 * ph)
        d.ellipse(P(bx - r, by - r, bx + r, by + r), outline=(150, 150, 150, int(220 * a * (1 - ph))), width=2 * ca.S)

def swirl(d, t, a, cx, cy, rx, ry, speed=1.6):
    for k in range(3):
        st = (t * speed * 120 + k * 120) % 360
        d.arc(P(cx - rx, cy - ry, cx + rx, cy + ry), st, st + 70, fill=AMBER + (int(230 * a),), width=6 * ca.S)
        ang = math.radians(st + 70); ax, ay = cx + rx * math.cos(ang), cy + ry * math.sin(ang)
        d.ellipse(P(ax - 9, ay - 9, ax + 9, ay + 9), fill=AMBER + (int(230 * a),))

# ---------------- scenes ----------------
def lens(d, t, t0, cx, cy, r, big, col):
    a = ramp(t, t0, 0.5)
    if a <= 0: return
    d.ellipse(P(cx - r, cy - r, cx + r, cy + r), fill=(245, 242, 235, int(255 * a)))
    rnd = random.Random(11 if big else 12)
    n = 26 if big else 420
    for _ in range(n):
        ang = rnd.uniform(0, 2 * math.pi); rr = r * math.sqrt(rnd.random()) * 0.92
        bx, by = cx + rr * math.cos(ang), cy + rr * math.sin(ang)
        br = rnd.uniform(22, 48) if big else rnd.uniform(2, 5)
        if math.hypot(bx - cx, by - cy) + br > r - 4: continue
        d.ellipse(P(bx - br, by - br, bx + br, by + br), outline=(175, 170, 160, int(230 * a)), width=(3 if big else 1) * ca.S)
        if big: d.ellipse(P(bx - br * 0.45, by - br * 0.6, bx - br * 0.1, by - br * 0.3), fill=(255, 255, 255, int(200 * a)))
    d.ellipse(P(cx - r, cy - r, cx + r, cy + r), outline=col + (int(255 * a),), width=10 * ca.S)
    d.line(P(cx + r * 0.7, cy + r * 0.7, cx + r * 1.05, cy + r * 1.05), fill=col + (int(255 * a),), width=18 * ca.S)

def sc_microfoam(d, t):
    title(d, t, "MICROFOAM", "the goal of steaming milk")
    lens(d, t, 1.6, 1000, 560, 250, False, GREEN)
    label(d, t, 2.4, (1000, 870), "MICROFOAM", col=GREEN, anchor="ma", sz=50)
    lens(d, t, 4.4, 420, 600, 170, True, RED)
    label(d, t, 4.6, (420, 810), "FOAM", col=RED, anchor="ma", sz=42)
    label(d, t, 4.8, (420, 864), "big visible bubbles", col=CREAM, anchor="ma", sz=30)
    for i, (s, t0) in enumerate((("tiny, invisible bubbles", 4.0), ("glossy", 6.8), ("pours smoothly", 8.0), ("tastes sweeter & creamier", 9.6))):
        label(d, t, t0, (1370, 400 + i * 80), s, col=CREAM, sz=38)
        a = ramp(t, t0, 0.4)
        if a > 0: d.ellipse(P(1340, 416 + i * 80, 1358, 434 + i * 80), fill=GREEN + (int(255 * a),))

def sc_pitcher(d, t):
    title(d, t, "HOW MUCH MILK?")
    cx, base, h = 900, 940, 600
    milk = 0.40 * ramp(t, 0.8, 1.8)
    grow = 0.22 * ramp(t, 7.0, 1.8)
    r = pitcher(d, t, cx, base, h, 400, 330, milk, grow, appear=0.2)
    if not r: return
    y0, ym, yf, wid = r
    yl = base - h + 40 + 52   # just below where the spout begins
    a = ramp(t, 3.0, 0.5)
    if a > 0:
        for x in range(int(cx - 260), int(cx + 260), 34):
            d.line(P(x, yl, x + 18, yl), fill=AMBER + (int(255 * a),), width=5 * ca.S)
    label(d, t, 3.0, (cx + 300, yl - 34), "MAX: just below the spout", col=AMBER, sz=40)
    bracket(d, t, 5.0, cx + 250, base - 0.40 * (h - 48), base - 8, 1)
    label(d, t, 5.0, (cx + 290, base - 0.2 * (h - 48) - 40), "≈ ⅓ to ½ full", col=CREAM, sz=44)
    label(d, t, 7.2, (cx - 330, ym - 140), "milk grows", col=CREAM, anchor="ra", sz=40)
    label(d, t, 7.4, (cx - 330, ym - 86), "as you add air", col=CREAM, anchor="ra", sz=32)
    a = ramp(t, 7.2, 0.5)
    if a > 0:
        d.line(P(cx - 300, ym - 10, cx - 300, ym - 120), fill=AMBER + (int(255 * a),), width=6 * ca.S)
        d.polygon([tuple(P(cx - 300, ym - 140)), tuple(P(cx - 316, ym - 112)), tuple(P(cx - 284, ym - 112))], fill=AMBER + (int(255 * a),))

def sc_stretch(d, t):
    title(d, t, "STEP 3 · STRETCH", "adding air")
    cx, base, h = 820, 960, 560
    r = pitcher(d, t, cx, base, h, 400, 330, 0.42, 0.04 + 0.08 * ramp(t, 4.6, 2.0), appear=0.1)
    if not r: return
    y0, ym, yf, wid = r
    xt, yt = cx + 60, yf + 8
    a = ramp(t, 0.6, 0.5); wand(d, a, xt, yt)
    if t > 4.8: bubbles_in(d, t, a, xt, yt + 8, n=9, spread=70, depth=110)
    leader(d, t, 2.0, xt - 16, yt + 4, 380, yt - 120)
    label(d, t, 2.0, (370, yt - 175), "TIP JUST UNDER", col=AMBER, anchor="ra", sz=44)
    label(d, t, 2.1, (370, yt - 122), "THE SURFACE", col=AMBER, anchor="ra", sz=44)
    label(d, t, 3.4, (370, yt - 50), "a little off-centre", col=CREAM, anchor="ra", sz=34)
    label(d, t, 4.8, (1280, 360), "STEAM FULLY OPEN", col=CREAM, sz=40)
    label(d, t, 5.2, (1280, 412), "tss… tss…  = air going in", col=AMBER, sz=34)

def sc_air(d, t):
    title(d, t, "HOW MUCH AIR?", "stretch time depends on the drink")
    for i, (nm, grow, t0, how) in enumerate((("FLAT WHITE", 0.07, 3.4, "a few seconds"), ("LATTE", 0.13, 7.0, "a bit longer"), ("CAPPUCCINO", 0.27, 8.9, "the longest"))):
        cx = 470 + i * 520
        r = pitcher(d, t, cx, 900, 470, 300, 250, 0.40, grow * ramp(t, t0 + 0.2, 1.4), appear=0.3 + i * 0.25)
        label(d, t, t0, (cx - 20, 940), nm, col=AMBER, anchor="ma", sz=44)
        label(d, t, t0 + 0.3, (cx - 20, 998), how, col=CREAM, anchor="ma", sz=32)
        if r:
            y0, ym, yf, wid = r
            a = ramp(t, t0 + 1.4, 0.4)
            if a > 0 and yf < ym - 4:
                bracket(d, t, t0 + 1.4, cx + 140, yf, ym, 1)
    label(d, t, 10.8, (1440, 330), "thick cap", col=CREAM, anchor="ma", sz=34)
    label(d, t, 11.0, (1440, 374), "of foam", col=CREAM, anchor="ma", sz=34)

def sc_texture(d, t):
    title(d, t, "STEP 4 · TEXTURE", "the whirlpool")
    cx, base, h = 820, 960, 560
    r = pitcher(d, t, cx, base, h, 400, 330, 0.42, 0.12, appear=0.1)
    if not r: return
    y0, ym, yf, wid = r
    sink = 70 * ramp(t, 2.6, 1.4)
    xt, yt = cx + 60, yf + 8 + sink
    a = ramp(t, 0.4, 0.5); wand(d, a, xt, yt)
    if t > 3.6: swirl(d, t, ramp(t, 3.6, 0.6), cx, (yf + y0) / 2 + 40, wid(ym) / 2 - 60, (y0 - yf) / 2 - 60)
    label(d, t, 2.6, (1280, 380), "TIP A LITTLE DEEPER", col=AMBER, sz=44)
    label(d, t, 3.8, (1280, 440), "milk spins in a whirlpool", col=CREAM, sz=36)
    label(d, t, 5.6, (1280, 500), "no more hissing", col=CREAM, sz=36)

def thermo(d, t, cx, top, bot, temp, appear=0.0):
    a = ramp(t, appear, 0.5)
    if a <= 0: return None
    lo, hi = 0, 80
    def yv(v): return bot - (v - lo) / (hi - lo) * (bot - top)
    d.rounded_rectangle(P(cx - 34, top - 40, cx + 34, bot + 10), radius=34 * ca.S, fill=(40, 34, 30, int(255 * a)), outline=(230, 230, 230, int(255 * a)), width=5 * ca.S)
    d.ellipse(P(cx - 62, bot - 20, cx + 62, bot + 104), fill=(40, 34, 30, int(255 * a)), outline=(230, 230, 230, int(255 * a)), width=5 * ca.S)
    col = RED if temp > 70 else (GREEN if temp >= 55 else AMBER)
    d.ellipse(P(cx - 46, bot - 4, cx + 46, bot + 88), fill=col + (int(255 * a),))
    d.rectangle(P(cx - 16, yv(temp), cx + 16, bot + 10), fill=col + (int(255 * a),))
    for v in range(0, 81, 10):
        y = yv(v); d.line(P(cx + 40, y, cx + 70, y), fill=(230, 230, 230, int(255 * a)), width=3 * ca.S)
        text(d, (cx + 84, y), f"{v}°", 28, CREAM, "SemiBold", anchor="lm", a=a)
    return yv

def sc_temp(d, t):
    title(d, t, "STEP 5 · KNOW WHEN TO STOP")
    temp = 5 + 55 * ease((t - 1.0) / 4.0)
    yv = thermo(d, t, 760, 260, 860, temp, 0.2)
    if not yv: return
    a = ramp(t, 4.3, 0.6)
    if a > 0:
        d.rectangle(P(650, yv(65), 715, yv(55)), fill=GREEN + (int(90 * a),), outline=GREEN + (int(255 * a),), width=4 * ca.S)
    label(d, t, 4.3, (1040, (yv(65) + yv(55)) / 2 - 56), "55–65 °C", col=GREEN, sz=72)
    label(d, t, 4.6, (1040, (yv(65) + yv(55)) / 2 + 34), "the sweet spot for most baristas", col=CREAM, sz=34)

def sc_hot(d, t):
    title(d, t, "TOO HOT?")
    temp = 60 + 16 * ease((t - 0.6) / 2.2)
    yv = thermo(d, t, 600, 260, 860, temp, 0.0)
    if not yv: return
    a = ramp(t, 2.0, 0.5)
    if a > 0:
        d.rectangle(P(490, yv(80), 555, yv(70)), fill=RED + (int(90 * a),), outline=RED + (int(255 * a),), width=4 * ca.S)
    label(d, t, 2.0, (880, yv(75) - 40), "ABOVE ~70 °C", col=RED, sz=64)
    for i, (s, t0) in enumerate((("cooked taste", 3.8), ("less sweet", 5.4), ("foam breaks down", 7.2))):
        label(d, t, t0, (990, 500 + i * 90), s, col=CREAM, sz=48)
        a = ramp(t, t0, 0.4)
        if a > 0:
            y = 528 + i * 90
            d.line(P(925, y - 18, 961, y + 18), fill=RED + (int(255 * a),), width=8 * ca.S)
            d.line(P(925, y + 18, 961, y - 18), fill=RED + (int(255 * a),), width=8 * ca.S)

SCENES = {"m_microfoam": (sc_microfoam, 13.6), "m_pitcher": (sc_pitcher, 10.6), "m_stretch": (sc_stretch, 7.2),
          "m_air": (sc_air, 14.8), "m_texture": (sc_texture, 8.4), "m_temp": (sc_temp, 9.0), "m_hot": (sc_hot, 10.0)}
ca.SCENES = SCENES

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    names = sys.argv[2:] or list(SCENES)
    with Pool(min(4, len(names))) as pool:
        for n in pool.imap_unordered(ca.render, [(n, out) for n in names]): print("done", n, flush=True)
