#!/usr/bin/env python3
"""Animated explainers for Coffee Zone · Coffee Knowledge: the coffee tree life cycle, seed to harvest (Video 18).
Builds on roast_anims (rbean, card, dim_then idea), process_anims (cherry, sbean, arrow) and the barista_anims timing.

Usage: python3 tree_anims.py <out_dir> [name ...] | <out_dir> --stills [name ...] | --check
Voice dir from TR_VOICE (lines.json + durs.json). New pieces: leaf(), flower(), tree() (trunk, layered branches,
leaves, optional flowers and cherries of any ripeness), soil(), person(), wheel() (the life-cycle ring), bee(), rain().
Every scene draws its layout dimmed from the first frame (dim_then) over drifting leaves (ambient), so no screen is empty.
"""
import math, os, sys, random
V18 = os.environ.get("TR_VOICE", "/home/user/Coffeezone71/production/video18/voiceover")
os.environ["RO_VOICE"] = os.environ["PR_VOICE"] = os.environ["BA_VOICE"] = V18
from multiprocessing import Pool
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cup_anims as ca
from cup_anims import P, ramp, ease, mix, text, AMBER, CREAM, RED, GREEN
from workflow_anims import check, cross
from interview_anims import CX, heading, chip
from barista_anims import at as _at, pill, lock, DUR, LINES, GREY, BLUE, WHITE
from latte_anims import topcup
import process_anims as pa
from roast_anims import rbean, card, C_GREEN, C_DARK

S = ca.S
MISSING = []
def at(i, w, k=0):
    if LINES[i].lower().count(w.lower()) <= k: MISSING.append((i + 1, w, k))
    return _at(i, w, k)

LEAF = (62, 118, 58); LEAF2 = (96, 150, 74); TRUNK = (112, 82, 56); SOIL = (82, 56, 36); SAND = (176, 150, 108)
RIPE = (196, 32, 42); UNRIPE = (126, 172, 72); YEL = (232, 192, 64); ORANGE = (236, 128, 40); PARCH = (222, 200, 150)

def dim_then(t, t_word, early=0.2):
    return max(0.35 * ramp(t, early, 0.4), ramp(t, t_word, 0.35))

def cherry_col(k):
    """0 green → 0.5 yellow → 1 deep red"""
    return mix(UNRIPE, YEL, k * 2) if k < 0.5 else mix(YEL, RIPE, (k - 0.5) * 2)

# ---------------- pieces ----------------
def leaf(d, x, y, L, ang, a, col=LEAF):
    if a <= 0 or L <= 1: return
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang)); w = L * 0.3; pts = []
    for i in list(range(21)) + list(range(20, -1, -1)):
        u = i / 20; r = w * math.sin(math.pi * u) * (1 if len(pts) < 21 else -1)
        pts.append(((x + u * L * c - r * s) * S, (y + u * L * s + r * c) * S))
    d.polygon(pts, fill=col + (int(255 * a),))
    d.line(P(x, y, x + L * 0.9 * c, y + L * 0.9 * s), fill=mix(col, (20, 40, 10), 0.45) + (int(255 * a),), width=max(1, int(L * 0.035)) * S)

def flower(d, x, y, r, a):
    if a <= 0: return
    for k in range(5):
        an = math.radians(k * 72 - 90); px, py = x + r * 0.62 * math.cos(an), y + r * 0.62 * math.sin(an)
        d.ellipse(P(px - r * 0.42, py - r * 0.42, px + r * 0.42, py + r * 0.42), fill=(250, 248, 240, int(255 * a)))
    d.ellipse(P(x - r * 0.2, y - r * 0.2, x + r * 0.2, y + r * 0.2), fill=(236, 214, 120, int(255 * a)))

def soil(d, y, a, x0=0, x1=1920, col=SOIL):
    if a <= 0: return
    d.rectangle(P(x0, y, x1, 1080), fill=col + (int(230 * a),))
    d.line(P(x0, y, x1, y), fill=mix(col, (255, 255, 255), 0.25) + (int(255 * a),), width=3 * S)

def tree(d, x, gy, H, a, layers=6, cher=None, flow=0.0, seed=1, leaf_a=1.0, col=LEAF, trunk=TRUNK, sick=False):
    """cher: None | float ripeness 0..1 | 'mixed' ; flow: 0..1 share of nodes with flowers"""
    if a <= 0 or H < 4: return
    rnd = random.Random(seed); al = int(255 * a)
    d.line(P(x, gy, x, gy - H), fill=trunk + (al,), width=max(2, int(H * 0.025)) * S)
    for i in range(layers):
        y = gy - H * (0.22 + 0.74 * i / max(1, layers - 1)); bl = H * 0.42 * (1 - 0.55 * i / max(1, layers))
        for side in (-1, 1):
            ex, ey = x + side * bl, y + bl * 0.18
            d.line(P(x, y, ex, ey), fill=trunk + (al,), width=max(1, int(H * 0.012)) * S)
            n = max(2, int(bl / 34))
            for j in range(1, n + 1):
                u = j / (n + 0.4); nx, ny = x + side * bl * u, y + bl * 0.18 * u; Ll = max(8, H * 0.075)
                lc = mix(col, (130, 120, 90), 0.6) if sick else (col if (i + j) % 3 else LEAF2)
                leaf(d, nx, ny, Ll, -60 + rnd.uniform(-12, 12) if side > 0 else -120 + rnd.uniform(-12, 12), a * leaf_a, lc)
                leaf(d, nx, ny, Ll, 55 + rnd.uniform(-12, 12) if side > 0 else 125 + rnd.uniform(-12, 12), a * leaf_a, lc)
                r = max(4, H * 0.016)
                if flow > 0 and rnd.random() < flow: flower(d, nx, ny - r, r * 1.5, a)
                if cher is not None and rnd.random() < 0.7:
                    for q in range(2):
                        k = rnd.random() if cher == "mixed" else cher
                        pa.cherry(d, nx - r * 0.9 + q * r * 1.8, ny + r * 0.8, r, a, cherry_col(k), stem=False)

def person(d, x, gy, h, a, reach=0.0, col=(220, 200, 170)):
    if a <= 0: return
    al = int(255 * a); hr = h * 0.09; w = max(2, int(h * 0.05)) * S
    d.ellipse(P(x - hr, gy - h, x + hr, gy - h + 2 * hr), fill=col + (al,))
    top, hip = gy - h + 2 * hr, gy - h * 0.45
    d.line(P(x, top, x, hip), fill=col + (al,), width=w)
    for s in (-1, 1): d.line(P(x, hip, x + s * h * 0.12, gy), fill=col + (al,), width=w)
    d.line(P(x, top + h * 0.06, x - h * 0.18, top + h * 0.25), fill=col + (al,), width=w)
    d.line(P(x, top + h * 0.06, x + h * (0.2 + 0.1 * reach), top + h * (0.25 - 0.35 * reach)), fill=col + (al,), width=w)

def rain(d, t, a, x0, x1, y0, y1, n=40):
    if a <= 0: return
    for i in range(n):
        x = x0 + (i * 97) % max(1, x1 - x0); ph = (t * 1.6 + i * 0.137) % 1; y = y0 + ph * (y1 - y0)
        d.line(P(x, y, x - 6, y + 34), fill=(160, 200, 240, int(170 * a)), width=3 * S)

def cloud(d, x, y, a, s=1.0):
    if a <= 0: return
    for dx, dy, r in ((-60, 10, 50), (0, -10, 65), (60, 10, 50), (-20, 25, 45), (30, 25, 45)):
        d.ellipse(P(x + dx * s - r * s, y + dy * s - r * s, x + dx * s + r * s, y + dy * s + r * s), fill=(150, 160, 175, int(220 * a)))

def bee(d, x, y, a):
    if a <= 0: return
    al = int(255 * a)
    d.ellipse(P(x - 10, y - 34, x + 14, y - 6), fill=(220, 230, 240, int(160 * a)))
    d.ellipse(P(x - 30, y - 16, x + 30, y + 16), fill=(240, 190, 40, al))
    for k in (-10, 8): d.line(P(x + k, y - 15, x + k, y + 15), fill=(30, 20, 10, al), width=6 * S)

def seed2(d, cx, cy, w, h, a, side):
    """half-oval seed: side -1 flat face on the right (left seed), +1 flat face on the left"""
    if a <= 0: return
    box = P(cx - w, cy - h, cx + w, cy + h)
    d.chord(box, 90, 270, fill=PARCH + (int(255 * a),)) if side < 0 else d.chord(box, 270, 90, fill=PARCH + (int(255 * a),))
    xx = cx - w * 0.35 if side < 0 else cx + w * 0.35
    d.arc(P(xx - w * 0.3, cy - h * 0.6, xx + w * 0.3, cy + h * 0.6), 60 if side > 0 else 240, 300 if side > 0 else 120, fill=(150, 120, 80, int(255 * a)), width=4 * S)

def cutcherry(d, cx, cy, R, a, n=2, col=RIPE):
    if a <= 0: return
    al = int(255 * a)
    d.ellipse(P(cx - R, cy - R, cx + R, cy + R), fill=col + (al,))
    d.ellipse(P(cx - R * 0.86, cy - R * 0.86, cx + R * 0.86, cy + R * 0.86), fill=(244, 196, 186, al))
    if n == 2:
        seed2(d, cx - R * 0.05, cy, R * 0.42, R * 0.62, a, -1); seed2(d, cx + R * 0.05, cy, R * 0.42, R * 0.62, a, 1)
    else:
        d.ellipse(P(cx - R * 0.42, cy - R * 0.58, cx + R * 0.42, cy + R * 0.58), fill=PARCH + (al,))
        d.arc(P(cx - R * 0.2, cy - R * 0.4, cx + R * 0.2, cy + R * 0.4), 250, 110, fill=(150, 120, 80, al), width=4 * S)

def wheel(d, t, cx, cy, R, labels, times, early=0.2, sz=30):
    n = len(labels)
    d.ellipse(P(cx - R, cy - R, cx + R, cy + R), outline=AMBER + (int(150 * ramp(t, early, 0.5)),), width=4 * S)
    for i, (s, tw) in enumerate(zip(labels, times)):
        an = math.radians(-90 + i * 360 / n); x, y = cx + R * math.cos(an), cy + R * math.sin(an)
        a = dim_then(t, tw, early + 0.05 * i); f = ca.font(sz); w = f.getlength(s) / S + 40
        d.rounded_rectangle(P(x - w / 2, y - 30, x + w / 2, y + 30), radius=30 * S, fill=(40, 26, 16, int(240 * a)), outline=(AMBER if ramp(t, tw, 0.3) > 0.5 else GREY) + (int(255 * a),), width=3 * S)
        text(d, (x, y), s, sz, WHITE, "Black", anchor="mm", a=a)

def yearlab(d, x, y, s, a, sz=60, col=AMBER):
    text(d, (x, y), s, sz, col, "Black", anchor="mm", a=a)

def ambient(d, t):
    """faint leaves drifting down behind every scene"""
    for i in range(9):
        ph = (t * 0.03 + i * 0.113) % 1
        x = 110 + (i * 233) % 1720 + 40 * math.sin(t * 0.5 + i); y = -80 + ph * 1240
        leaf(d, x, y, 40 + (i % 3) * 12, (t * 20 + i * 40) % 360, 0.10 + 0.04 * (i % 2), (90, 120, 70))

# ---------------- scenes (index = voice line - 1) ----------------
def sc_hook(d, t):  # V01
    L = 0; gy = 860
    soil(d, gy, ramp(t, 0.1, 0.4))
    a = dim_then(t, at(L, "a seed"), 0.1)
    k = ease(ramp(t, at(L, "Plant one"), at(L, "real harvest") - at(L, "Plant one") + 0.4))
    if k < 0.08: pa.sbean(d, 960, gy + 40, 34, a)
    tree(d, 960, gy, 60 + 520 * k, a, layers=max(1, int(1 + 6 * k)), cher=0.95 if k > 0.92 else None)
    yr = 1 + int(3.99 * k)
    if k > 0.02: yearlab(d, 1540, 260, f"YEAR {yr}", ramp(t, at(L, "Plant one"), 0.3), 72)
    pill(d, t, at(L, "three to four"), "3–4 YEARS TO A REAL HARVEST", 960, 960, AMBER, 46)
    text(d, (380, 260), "SEED → TREE", 64, CREAM, "Black", anchor="mm", a=ramp(t, 0.1, 0.4))

def sc_decades(d, t):  # V02
    L = 1; gy = 820
    soil(d, gy, ramp(t, 0.1, 0.4))
    pa.sbean(d, 420, gy - 40, 40, dim_then(t, at(L, "small seed"), 0.1)); text(d, (420, gy + 70), "ONE SEED", 40, CREAM, "Black", anchor="mm", a=dim_then(t, at(L, "small seed"), 0.1))
    pa.arrow(d, 560, gy - 120, 1120, gy - 120, ramp(t, at(L, "becomes"), 0.5))
    tree(d, 1400, gy, 560, dim_then(t, at(L, "a tree"), 0.2), layers=7, cher="mixed", seed=3)
    pill(d, t, at(L, "decades"), "GIVES COFFEE FOR DECADES", 1400, 960, GREEN, 46)

def sc_promise(d, t):  # V03
    L = 2
    labels = ["SEED", "NURSERY", "PLANTING", "FLOWERS", "CHERRIES", "HARVEST"]
    tl = at(L, "life cycle")
    wheel(d, t, 560, 560, 300, labels, [tl + 0.25 * i for i in range(6)], 0.1, 30)
    text(d, (560, 560), "LIFE CYCLE", 48, AMBER, "Black", anchor="mm", a=ramp(t, tl, 0.4))
    a = max(0.8 * ramp(t, 0.2, 0.4), ramp(t, at(L, "branch"), 0.4))
    card(d, 1060, 220, 1800, 900, AMBER, a)
    text(d, (1430, 290), "AT THE END", 40, GREY, "Black", anchor="mm", a=a)
    d.line(P(1120, 520, 1740, 500), fill=TRUNK + (int(255 * a),), width=10 * S)
    for x, w, kind in ((1230, "flowers", "f"), (1430, "green cherries", "g"), (1630, "red cherries", "r")):
        b = ramp(t, at(L, w), 0.35)
        if kind == "f": flower(d, x, 480, 40, b)
        else: pa.cherry(d, x, 545, 34, b, UNRIPE if kind == "g" else RIPE)
    text(d, (1430, 610), "ON ONE BRANCH… WHY?", 46, WHITE, "Black", anchor="mm", a=ramp(t, at(L, "same time"), 0.4))
    lock(d, 1430, 820, a)
    topcup(d, t, 1700, 800, 60, at(L, "your cup"))

def sc_twoseeds(d, t):  # V05
    L = 4
    cutcherry(d, 700, 560, 300, dim_then(t, at(L, "coffee cherry"), 0.1))
    pill(d, t, at(L, "two seeds"), "USUALLY 2 SEEDS", 1400, 360, AMBER, 46)
    pill(d, t, at(L, "face to face"), "FACE TO FACE", 1400, 470, CREAM, 46)
    a = dim_then(t, at(L, "flat"), 0.3)
    card(d, 1150, 580, 1650, 920, AMBER, a)
    seed2(d, 1400, 720, 70, 100, a, 1)
    pa.arrow(d, 1220, 750, 1300, 750, ramp(t, at(L, "flat"), 0.4))
    text(d, (1400, 890), "THE FLAT SIDE", 38, WHITE, "Black", anchor="mm", a=ramp(t, at(L, "flat"), 0.4))

def sc_peaberry(d, t):  # V06
    L = 5
    cutcherry(d, 560, 540, 230, dim_then(t, 0.1, 0.1) * 0.6, 2)
    text(d, (560, 830), "USUAL: 2 SEEDS", 40, GREY, "Black", anchor="mm", a=ramp(t, 0.2, 0.4))
    cutcherry(d, 1360, 540, 230, dim_then(t, at(L, "only one"), 0.2), 1)
    pill(d, t, at(L, "one round"), "ONE ROUND SEED", 1360, 830, CREAM, 44)
    pill(d, t, at(L, "peaberry"), "PEABERRY", 1360, 940, AMBER, 56)

def sc_whichseed(d, t):  # V07
    L = 6
    cols = ((380, "roasted", "ROASTED BEAN"), (960, "green beans", "GREEN BEAN"), (1540, "fresh seed", "SEED IN PARCHMENT"))
    for i, (x, w, lab) in enumerate(cols):
        a = dim_then(t, at(L, w), 0.1 + 0.15 * i)
        card(d, x - 250, 220, x + 250, 760, GREEN if i == 2 else RED, a)
        if i == 0: rbean(d, x, 450, 110, a, C_DARK, oily=True)
        elif i == 1: rbean(d, x, 450, 110, a, C_GREEN)
        else: pa.sbean(d, x, 450, 110, a)
        text(d, (x, 650), lab, 38, WHITE, "Black", anchor="mm", a=a)
        b = ramp(t, at(L, w), 0.35)
        (check if i == 2 else cross)(d, x + 180, 280, b)
    pill(d, t, at(L, "healthy"), "FROM STRONG, HEALTHY TREES", 1440, 900, GREEN, 40)
    pill(d, t, at(L, "parchment"), "STILL IN ITS PARCHMENT SKIN", 560, 900, AMBER, 40)

def sc_fresh(d, t):  # V08
    L = 7
    a = dim_then(t, 0.1, 0.1)
    pa.sbean(d, 420, 520, 130, a)
    card(d, 760, 380, 1700, 660, AMBER, ramp(t, 0.2, 0.4))
    text(d, (1230, 430), "SEED STRENGTH", 40, GREY, "Black", anchor="mm", a=ramp(t, 0.2, 0.4))
    k = ease(ramp(t, at(L, "loses"), at(L, "matters") - at(L, "loses")))
    w = 820 * (1 - 0.8 * k); col = mix(GREEN, RED, k)
    d.rounded_rectangle(P(820, 500, 820 + 820, 580), radius=20 * S, outline=GREY + (200,), width=3 * S)
    d.rounded_rectangle(P(820, 500, 820 + w, 580), radius=20 * S, fill=col + (230,))
    for m in range(4):
        text(d, (820 + m * 273, 620), f"MONTH {m}", 28, GREY, "Bold", anchor="mm", a=ramp(t, at(L, "few months"), 0.4))
    pill(d, t, at(L, "fresh seed"), "PLANT IT FRESH", 1230, 820, GREEN, 54)

def sc_root(d, t):  # V09
    L = 8; gy = 520
    a0 = ramp(t, 0.1, 0.4)
    d.rectangle(P(300, 150, 1620, 190), fill=(30, 30, 30, int(200 * dim_then(t, at(L, "shaded"), 0.1))))
    for x in range(320, 1620, 60): d.line(P(x, 150, x + 40, 190), fill=(80, 80, 80, int(200 * a0)), width=2 * S)
    text(d, (960, 120), "SHADE NET", 34, GREY, "Black", anchor="mm", a=dim_then(t, at(L, "shaded"), 0.1))
    soil(d, gy, dim_then(t, at(L, "moist sand"), 0.1), 300, 1620, SAND)
    text(d, (420, gy + 50), "MOIST SAND", 34, (60, 40, 20), "Black", anchor="lm", a=dim_then(t, at(L, "moist sand"), 0.1))
    xs = (700, 960, 1220)
    for x in xs:
        pa.sbean(d, x, gy + 70, 44, a0)
        k = ease(ramp(t, at(L, "small root"), at(L, "grows down") - at(L, "small root") + 0.8))
        if k > 0:
            d.line(P(x, gy + 100, x + 10 * math.sin(k * 3), gy + 100 + 300 * k), fill=(240, 236, 220, 255), width=6 * S)
    pill(d, t, at(L, "three to six"), "ABOUT 3–6 WEEKS", 960, 330, AMBER, 48)
    pill(d, t, at(L, "small root"), "FIRST: A ROOT, GROWING DOWN", 960, 990, CREAM, 40)

def stem(d, x, gy, h, a, hook=0.0):
    if a <= 0 or h <= 0: return
    top = gy - h
    d.line(P(x, gy, x, top + 20 * hook), fill=(190, 210, 150, int(255 * a)), width=8 * S)
    return top

def sc_soldier(d, t):  # V10
    L = 9; gy = 760
    soil(d, gy, ramp(t, 0.1, 0.4))
    k = ease(ramp(t, at(L, "thin stem"), 2.0))
    h = 60 + 300 * k
    stem(d, 960, gy, h, ramp(t, 0.1, 0.4))
    pa.sbean(d, 960, gy - h - 40, 50, ramp(t, 0.1, 0.4))
    d.line(P(960, gy, 940, gy + 200), fill=(240, 236, 220, int(255 * ramp(t, 0.1, 0.4))), width=6 * S)
    pill(d, t, at(L, "helmet"), "THE OLD SEED ON TOP, LIKE A HELMET", 960, 200, CREAM, 42)
    a = dim_then(t, at(L, "soldier"), 0.3)
    card(d, 1300, 420, 1800, 640, AMBER, a); text(d, (1550, 530), "SOLDIER STAGE", 50, AMBER, "Black", anchor="mm", a=a)

def sc_butterfly(d, t):  # V11
    L = 10; gy = 780; h = 380; x = 960
    soil(d, gy, ramp(t, 0.1, 0.4))
    stem(d, x, gy, h, ramp(t, 0.1, 0.4))
    tf = at(L, "falls away"); kf = ease(ramp(t, tf, 0.9))
    pa.sbean(d, x + 160 * kf, gy - h - 40 + (h + 20) * kf, 50, (1 - kf) * ramp(t, 0.1, 0.4) + 0.0)
    ko = ease(ramp(t, at(L, "two round"), 1.0))
    for s in (-1, 1):
        cx = x + s * (20 + 110 * ko); cy = gy - h - 10 - 20 * ko
        d.ellipse(P(cx - 30 - 80 * ko, cy - 30 - 50 * ko, cx + 30 + 80 * ko, cy + 30 + 50 * ko), fill=LEAF2 + (int(255 * max(ko, 0.0)),))
    pill(d, t, at(L, "like wings"), "TWO ROUND FIRST LEAVES", 960, 200, CREAM, 42)
    a = dim_then(t, at(L, "butterfly"), 0.3)
    card(d, 1300, 420, 1800, 640, GREEN, a); text(d, (1550, 530), "BUTTERFLY STAGE", 46, GREEN, "Black", anchor="mm", a=a)
    card(d, 120, 420, 620, 640, GREY, ramp(t, 0.2, 0.4) * 0.6); text(d, (370, 530), "SOLDIER ✓", 46, GREY, "Black", anchor="mm", a=ramp(t, 0.2, 0.4) * 0.6)

def potplant(d, x, gy, pairs, a, h=None):
    al = int(255 * a)
    d.polygon([(int((x - 80) * S), int(gy * S)), (int((x + 80) * S), int(gy * S)), (int((x + 65) * S), int((gy + 150) * S)), (int((x - 65) * S), int((gy + 150) * S))], fill=(24, 24, 24, al))
    h = h or 80 + 45 * pairs
    d.line(P(x, gy, x, gy - h), fill=(120, 150, 90, al), width=7 * S)
    for i in range(int(pairs)):
        y = gy - 50 - i * 45; Ll = 70 + 15 * i
        leaf(d, x, y, Ll, -25, a); leaf(d, x, y, Ll, -155, a)

def sc_months(d, t):  # V13
    L = 12; gy = 700
    t0, t1 = at(L, "many months"), at(L, "strong leaves")
    k = ease(ramp(t, t0, t1 - t0 + 0.5))
    potplant(d, 960, gy, 1 + 4 * k, ramp(t, 0.1, 0.4))
    pill(d, t, at(L, "six months"), "OFTEN 6–12 MONTHS IN THE NURSERY", 960, 140, AMBER, 46)
    m = int(1 + 11 * k)
    yearlab(d, 1500, 400, f"MONTH {m}", ramp(t, t0, 0.3), 64, CREAM)
    pill(d, t, at(L, "few pairs"), "A FEW PAIRS OF STRONG LEAVES", 960, 940, GREEN, 40)
    b = ramp(t, at(L, "ready for the farm"), 0.4)
    check(d, 1500, 560, b); text(d, (1500, 650), "READY FOR THE FARM", 40, GREEN, "Black", anchor="mm", a=b)

def sc_height(d, t):  # V15 (joined from "In the wild")
    L = 14; gy = 930
    soil(d, gy, ramp(t, 0.1, 0.4))
    a1 = dim_then(t, at(L, "In the wild"), 0.1)
    tree(d, 520, gy, 760, a1, layers=8, seed=7)
    person(d, 760, gy, 180, a1)
    text(d, (600, 70), "IN THE WILD", 46, CREAM, "Black", anchor="mm", a=a1)
    b = ramp(t, at(L, "several metres"), 0.4)
    d.line(P(170, gy, 170, gy - 760), fill=AMBER + (int(255 * b),), width=4 * S)
    text(d, (190, gy - 790), "SEVERAL METRES", 34, AMBER, "Black", anchor="lm", a=b)
    a2 = dim_then(t, at(L, "keep it low"), 0.3)
    tree(d, 1420, gy, 300, a2, layers=5, cher=0.95, seed=8)
    person(d, 1640, gy, 180, ramp(t, at(L, "pickers"), 0.4), reach=1.0)
    text(d, (1450, 500), "ON THE FARM: KEPT LOW", 44, GREEN, "Black", anchor="mm", a=a2)
    pill(d, t, at(L, "reach"), "PICKERS CAN REACH THE CHERRIES", 1450, 1010, GREEN, 36)

def sc_years(d, t):  # V16
    L = 15; gy = 760
    soil(d, gy, ramp(t, 0.1, 0.4))
    k = ease(ramp(t, 0.3, at(L, "no harvest") - 0.3))
    a = ramp(t, 0.1, 0.4)
    tree(d, 700, gy, 140 + 260 * k, a, layers=int(2 + 4 * k), seed=9, leaf_a=ramp(t, at(L, "leaves"), 0.4) * 0.7 + 0.3)
    r = ramp(t, at(L, "roots"), 0.6)
    for s in (-3, -1, 1, 3): d.line(P(700, gy, 700 + s * 50 * r, gy + 160 * r), fill=(220, 210, 190, int(255 * r)), width=5 * S)
    yearlab(d, 700, 140, f"YEAR {1 + int(1.99 * k)}", a, 64)
    for i, (w, lab) in enumerate((("roots", "ROOTS"), ("branches", "BRANCHES"), ("leaves", "LEAVES"))):
        pill(d, t, at(L, w), lab, 1360, 260 + i * 100, GREEN, 44)
    b = dim_then(t, at(L, "no harvest"), 0.3)
    card(d, 1120, 590, 1600, 760, RED, b); text(d, (1360, 675), "NO HARVEST YET", 44, RED, "Black", anchor="mm", a=b)
    for i, w in enumerate(("patience", "weeding", "care")):
        pill(d, t, at(L, w), w.upper(), 1120 + i * 240, 860, CREAM, 36)

def hill(d, a, ky):
    if a <= 0: return
    pts = [(0, 1080)] + [(x, 640 - 160 * math.sin(x / 1920 * math.pi)) for x in range(0, 1921, 60)] + [(1920, 1080)]
    d.polygon([(int(x * S), int(y * S)) for x, y in pts], fill=(48, 76, 44, int(230 * a)))

def sc_flowers(d, t):  # V18 (joined from "A whole hillside")
    L = 17
    a = dim_then(t, at(L, "whole hillside"), 0.1)
    hill(d, a, 0)
    kw = ramp(t, at(L, "turn white"), 1.0) * (1 - ramp(t, at(L, "a few days"), 1.2))
    rnd = random.Random(4)
    for i in range(70):
        x = 40 + i * 27; y0 = 640 - 160 * math.sin(x / 1920 * math.pi); y = y0 + 40 + rnd.uniform(0, 300)
        d.ellipse(P(x - 16, y - 16, x + 16, y + 16), fill=(60, 110, 56, int(255 * a)))
        if kw > 0.05: flower(d, x, y - 6, 9, kw * a)
    pill(d, t, at(L, "small, white"), "SMALL · WHITE", 560, 160, CREAM, 44)
    pill(d, t, at(L, "jasmine"), "SMELLS LIKE JASMINE", 1360, 160, CREAM, 44)
    pill(d, t, at(L, "a few days"), "THE FLOWERS LAST ONLY A FEW DAYS", 960, 290, AMBER, 46)

def sc_pollen(d, t):  # V19
    L = 18; gy = 860
    soil(d, gy, ramp(t, 0.1, 0.4))
    a1 = dim_then(t, at(L, "Arabica"), 0.1); a2 = dim_then(t, at(L, "Robusta"), 0.3)
    card(d, 80, 140, 800, 1000, AMBER, a1 * 0.6); card(d, 900, 140, 1840, 1000, BLUE, a2 * 0.6)
    text(d, (440, 200), "ARABICA", 50, AMBER, "Black", anchor="mm", a=a1)
    text(d, (1370, 200), "ROBUSTA", 50, BLUE, "Black", anchor="mm", a=a2)
    flower(d, 440, 500, 110, a1)
    b = ramp(t, at(L, "pollinate themselves"), 0.4)
    if b > 0:
        an = t * 2.5
        d.arc(P(270, 330, 610, 670), math.degrees(an) % 360, (math.degrees(an) + 280) % 360, fill=AMBER + (int(255 * b),), width=6 * S)
    text(d, (440, 780), "POLLINATES ITSELF", 40, WHITE, "Black", anchor="mm", a=b)
    for x in (1110, 1630): tree(d, x, gy, 360, a2, layers=4, flow=0.6, seed=int(x))
    kp = ramp(t, at(L, "another plant"), 0.4)
    for i in range(14):
        ph = (t * 0.35 + i / 14) % 1; x = 1180 + 380 * ph; y = 560 - 120 * math.sin(ph * math.pi) + 20 * math.sin(i)
        d.ellipse(P(x - 7, y - 7, x + 7, y + 7), fill=(240, 210, 80, int(230 * kp)))
    kb = ramp(t, at(L, "insects"), 0.4); ph = (t * 0.3) % 1
    bee(d, 1180 + 380 * ph, 470 - 140 * math.sin(ph * math.pi), kb)
    kw = ramp(t, at(L, "wind"), 0.4)
    for i in range(4): d.arc(P(980 + 40 * i, 300 + 40 * i, 1180 + 40 * i, 380 + 40 * i), 200, 340, fill=(200, 220, 240, int(200 * kw)), width=4 * S)
    pill(d, t, at(L, "another plant"), "NEEDS POLLEN FROM ANOTHER PLANT", 1370, 940, BLUE, 36)

def sc_ripen(d, t):  # V21
    L = 20
    x0, x1 = 360, 1560
    a1 = dim_then(t, at(L, "arabica"), 0.1); a2 = dim_then(t, at(L, "Robusta"), 0.3)
    for y, a, lab, frac, w, col, note in ((420, a1, "ARABICA", 0.68, "six to nine", AMBER, "ABOUT 6–9 MONTHS"), (700, a2, "ROBUSTA", 1.0, "longer", BLUE, "USUALLY LONGER")):
        text(d, (x0 - 40, y), lab, 40, col, "Black", anchor="rm", a=a)
        flower(d, x0 + 30, y, 30, a)
        d.rounded_rectangle(P(x0 + 70, y - 22, x1, y + 22), radius=22 * S, outline=GREY + (int(200 * a),), width=3 * S)
        k = ease(ramp(t, at(L, w) - 0.6, 1.4)) * frac
        if k > 0:
            d.rounded_rectangle(P(x0 + 70, y - 22, x0 + 70 + (x1 - x0 - 70) * k, y + 22), radius=22 * S, fill=col + (220,))
            pa.cherry(d, x0 + 70 + (x1 - x0 - 70) * k + 40, y, 30, 1.0, cherry_col(min(1, k / frac)), stem=False)
        text(d, (x0 + 70 + (x1 - x0 - 70) * frac / 2, y - 70), note, 40, WHITE, "Black", anchor="mm", a=ramp(t, at(L, w), 0.4))
    text(d, (960, 150), "FROM FLOWER TO RIPE CHERRY", 48, AMBER, "Black", anchor="mm", a=ramp(t, 0.1, 0.4))
    text(d, (960, 900), "climate and altitude change these times", 32, GREY, "Bold", anchor="mm", a=ramp(t, 0.4, 0.4))

def sc_colours(d, t):  # V22
    L = 21
    tg, ty, tr = at(L, "green"), at(L, "yellow"), at(L, "deep red")
    k = 0.5 * ease(ramp(t, ty - 0.3, 0.6)) + 0.5 * ease(ramp(t, tr - 0.3, 0.6))
    pa.cherry(d, 700, 470, 200, ramp(t, 0.1, 0.4), cherry_col(k))
    for i, (w, lab, kk) in enumerate((("green", "GREEN", 0), ("yellow", "YELLOW", 0.5), ("deep red", "DEEP RED", 1))):
        a = dim_then(t, at(L, w), 0.15 + 0.1 * i); x = 400 + i * 300
        pa.cherry(d, x, 820, 50, a, cherry_col(kk), stem=False); text(d, (x, 900), lab, 32, WHITE, "Black", anchor="mm", a=a)
        if i < 2: pa.arrow(d, x + 80, 820, x + 220, 820, a * 0.8)
    a = dim_then(t, at(L, "Some varieties"), 0.3)
    card(d, 1200, 300, 1780, 760, AMBER, a)
    text(d, (1490, 360), "SOME VARIETIES", 40, GREY, "Black", anchor="mm", a=a)
    pa.cherry(d, 1380, 540, 80, a, YEL); pa.cherry(d, 1600, 540, 80, a, ORANGE)
    text(d, (1380, 680), "YELLOW", 34, YEL, "Black", anchor="mm", a=a); text(d, (1600, 680), "ORANGE", 34, ORANGE, "Black", anchor="mm", a=a)

def sc_sweet(d, t):  # V23
    L = 22
    cutcherry(d, 760, 540, 330, ramp(t, 0.1, 0.4))
    pill(d, t, at(L, "sweet"), "RIPE = SWEET", 1450, 300, RED, 52)
    b = ramp(t, at(L, "thin fruit"), 0.4)
    pa.arrow(d, 1200, 560, 1060, 560, b, CREAM)
    text(d, (1220, 560), "THIN FRUIT", 42, WHITE, "Black", anchor="lm", a=b)
    pill(d, t, at(L, "sugar"), "FULL OF SUGAR", 1450, 760, AMBER, 52)

def sc_harvests(d, t):  # V24
    L = 23; gy = 560
    soil(d, gy, ramp(t, 0.1, 0.4), 120, 1080)
    th = at(L, "first small harvest")
    for i in range(4):
        x = 230 + i * 250; a = dim_then(t, 0.2 + 0.25 * i, 0.1)
        tree(d, x, gy, 90 + 60 * i, a, layers=2 + i, cher=0.95 if i >= 2 and ramp(t, th, 0.4) > 0.5 else None, seed=20 + i)
        text(d, (x, gy + 60), f"YEAR {i + 1}", 32, AMBER if i >= 2 else GREY, "Black", anchor="mm", a=a)
    pill(d, t, th, "FIRST SMALL HARVEST: YEAR 3–4", 600, 720, GREEN, 42)
    a = dim_then(t, at(L, "one main harvest"), 0.3)
    card(d, 1160, 200, 1820, 860, AMBER, a)
    text(d, (1490, 250), "ONE YEAR", 38, GREY, "Black", anchor="mm", a=a)
    for m in range(12):
        x = 1200 + m * 50
        d.rounded_rectangle(P(x, 300, x + 40, 380), radius=8 * S, outline=GREY + (int(200 * a),), width=2 * S)
        text(d, (x + 20, 340), "JFMAMJJASOND"[m], 24, GREY, "Bold", anchor="mm", a=a)
    b1 = ramp(t, at(L, "one main harvest"), 0.4); b2 = ramp(t, at(L, "some have two"), 0.4)
    d.rounded_rectangle(P(1200 + 9 * 50, 420, 1200 + 12 * 50 - 10, 480), radius=14 * S, fill=GREEN + (int(220 * b1),))
    text(d, (1490, 540), "MANY REGIONS: ONE MAIN HARVEST", 30, WHITE, "Black", anchor="mm", a=b1)
    d.rounded_rectangle(P(1200 + 3 * 50, 620, 1200 + 6 * 50 - 10, 680), radius=14 * S, fill=BLUE + (int(220 * b2),))
    d.rounded_rectangle(P(1200 + 9 * 50, 620, 1200 + 12 * 50 - 10, 680), radius=14 * S, fill=BLUE + (int(220 * b2),))
    text(d, (1490, 740), "SOME HAVE TWO", 30, WHITE, "Black", anchor="mm", a=b2)

def basket(d, x, y, a, ks, sc=1.0):
    if a <= 0: return
    d.chord(P(x - 170 * sc, y - 120 * sc, x + 170 * sc, y + 120 * sc), 0, 180, fill=(150, 110, 60, int(255 * a)))
    rnd = random.Random(3)
    for i, k in enumerate(ks):
        pa.cherry(d, x + (-130 + (i % 9) * 32) * sc, y + (-12 + (i // 9) * 18 + rnd.uniform(-4, 4)) * sc, 18 * sc, a, cherry_col(k), stem=False)

def sc_strip(d, t):  # V26
    L = 25
    a0 = ramp(t, 0.1, 0.4); ts = at(L, "strip")
    d.line(P(260, 330, 1100, 300), fill=TRUNK + (int(255 * a0),), width=12 * S)
    rnd = random.Random(11); ks = [rnd.random() for _ in range(18)]
    kf = ease(ramp(t, ts, 1.0))
    for i, k in enumerate(ks):
        x = 320 + i * 44; y = 345 - i * 1.5 + kf * (420 + (i % 5) * 20)
        pa.cherry(d, x - kf * (x - 680) * 0.6, y, 20, a0 * (1 - 0.9 * ramp(t, ts + 0.9, 0.2)), cherry_col(k), stem=False)
    for i in range(10): leaf(d, 320 + i * 80, 320, 70, -60 + (i % 2) * 120, a0)
    d.line(P(260 + kf * 840, 280, 260 + kf * 840, 400), fill=(230, 200, 170, int(255 * ramp(t, ts, 0.2) * (1 - ramp(t, ts + 1.1, 0.3)))), width=26 * S)
    basket(d, 680, 860, dim_then(t, ts, 0.2), ks if kf > 0.9 else [])
    text(d, (680, 560), "STRIP PICKING", 44, CREAM, "Black", anchor="mm", a=dim_then(t, ts, 0.2))
    a = dim_then(t, at(L, "machines"), 0.3)
    card(d, 1250, 200, 1780, 560, GREY, a)
    d.rounded_rectangle(P(1360, 300, 1660, 450), radius=20 * S, fill=(200, 140, 40, int(255 * a)))
    for x in (1400, 1620): d.ellipse(P(x - 40, 430, x + 40, 510), fill=(40, 40, 40, int(255 * a)))
    text(d, (1515, 250), "MACHINES ON FLAT LAND", 32, WHITE, "Black", anchor="mm", a=a)
    pill(d, t, at(L, "faster"), "FASTER", 1515, 680, GREEN, 46)
    pill(d, t, at(L, "mixes"), "MIXES RIPE + UNRIPE", 1515, 800, RED, 46)

def sc_process(d, t):  # V27 (joined from "washed")
    L = 26
    for i, (w, lab, col) in enumerate((("washed", "WASHED", BLUE), ("natural", "NATURAL", RED), ("honey", "HONEY", AMBER))):
        x = 420 + i * 540; a = dim_then(t, at(L, w), 0.1 + 0.12 * i)
        card(d, x - 230, 200, x + 230, 640, col, a)
        if i == 0: pa.sbean(d, x, 420, 90, a)
        elif i == 1: pa.cherry(d, x, 420, 90, a, (120, 30, 30))
        else: pa.sbean(d, x, 420, 90, a, coat=(220, 160, 60))
        text(d, (x, 580), lab, 44, col, "Black", anchor="mm", a=a)
    b = dim_then(t, at(L, "processing video"), 0.4)
    card(d, 560, 740, 1360, 920, AMBER, b)
    text(d, (960, 800), "▶ WATCH NEXT", 32, GREY, "Black", anchor="mm", a=b)
    text(d, (960, 860), "What Is Coffee Processing?", 44, WHITE, "Black", anchor="mm", a=b)

def sc_loop(d, t):  # V28
    L = 27; cx, cy, R = 960, 580, 300
    yearlab(d, 960, 120, "MANY YEARS", dim_then(t, at(L, "many years"), 0.1), 56, GREEN)
    ang0 = t * 40
    d.arc(P(cx - R, cy - R, cx + R, cy + R), ang0 % 360, (ang0 + 300) % 360, fill=AMBER + (int(160 * ramp(t, 0.2, 0.4)),), width=5 * S)
    items = (("rain", "RAIN"), ("flowers", "FLOWERS"), ("cherries", "CHERRIES"), ("harvest", "HARVEST"))
    for i, (w, lab) in enumerate(items):
        an = math.radians(-90 + i * 90); x, y = cx + R * math.cos(an), cy + R * math.sin(an)
        a = dim_then(t, at(L, w), 0.2 + 0.1 * i)
        d.ellipse(P(x - 110, y - 110, x + 110, y + 110), fill=(40, 26, 16, int(240 * a)), outline=AMBER + (int(255 * a),), width=4 * S)
        if i == 0: cloud(d, x, y - 20, a, 0.6); rain(d, t, a, x - 50, x + 50, y + 10, y + 70, 8)
        elif i == 1: flower(d, x, y - 10, 50, a)
        elif i == 2: pa.cherry(d, x - 25, y - 10, 34, a, RIPE, False); pa.cherry(d, x + 25, y, 34, a, RIPE, False)
        else: basket(d, x, y - 20, a * 0.9, [1] * 9, 0.5)
        text(d, (x, y + 80), lab, 28, WHITE, "Black", anchor="mm", a=a)
    tree(d, cx, cy + 130, 230, ramp(t, 0.1, 0.4), layers=5, cher=0.95, seed=80)
    text(d, (cx, cy - 150), "EVERY SEASON", 40, AMBER, "Black", anchor="mm", a=ramp(t, at(L, "Every season"), 0.4))

def sc_prune(d, t):  # V29
    L = 28; gy = 860
    soil(d, gy, ramp(t, 0.1, 0.4))
    a1 = dim_then(t, at(L, "old branches"), 0.1)
    card(d, 120, 160, 900, 760, GREY, a1 * 0.7)
    d.line(P(200, 420, 820, 400), fill=(100, 80, 60, int(255 * a1)), width=14 * S)
    for i in range(3): pa.cherry(d, 330 + i * 200, 440, 22, a1, RIPE, False)
    for i in range(5): leaf(d, 240 + i * 120, 410, 60, -70 + (i % 2) * 140, a1, mix(LEAF, (120, 110, 80), 0.5))
    text(d, (510, 220), "OLD BRANCH: LESS FRUIT", 38, WHITE, "Black", anchor="mm", a=ramp(t, at(L, "less fruit"), 0.4))
    kp = ramp(t, at(L, "prune"), 0.4)
    if kp > 0:
        x, y = 700, 400; o = 0.4 * (1 + math.sin(t * 8))
        for s in (-1, 1): d.line(P(x - 80, y + s * 40 * o, x + 60, y - s * 10), fill=(220, 220, 230, int(255 * kp)), width=10 * S)
        text(d, (510, 620), "FARMERS PRUNE IT", 40, AMBER, "Black", anchor="mm", a=kp)
    a2 = dim_then(t, at(L, "cut back hard"), 0.3)
    tree(d, 1420, gy, 520, a2 * (1 - ramp(t, at(L, "close to the ground"), 0.6)), layers=6, seed=31)
    d.line(P(1420, gy, 1420, gy - 90), fill=TRUNK + (int(255 * a2),), width=22 * S)
    b = ramp(t, at(L, "close to the ground"), 0.4)
    d.line(P(1330, gy - 90, 1510, gy - 90), fill=RED + (int(255 * b),), width=5 * S)
    pill(d, t, at(L, "close to the ground"), "CUT BACK CLOSE TO THE GROUND", 1420, 980, RED, 38)

def sc_stump(d, t):  # V30
    L = 29; gy = 620
    soil(d, gy, ramp(t, 0.1, 0.4), 0, 1920)
    a = ramp(t, 0.1, 0.4)
    d.line(P(520, gy, 520, gy - 90), fill=TRUNK + (int(255 * a),), width=24 * S)
    text(d, (520, 130), "STUMPING", 56, AMBER, "Black", anchor="mm", a=dim_then(t, at(L, "stumping"), 0.1))
    k = ease(ramp(t, at(L, "New shoots"), at(L, "productive again") - at(L, "New shoots")))
    for s in (-1, 1):
        tree(d, 520 + s * 30, gy - 80, 40 + 330 * k, ramp(t, at(L, "New shoots"), 0.3), layers=max(1, int(1 + 4 * k)), cher=0.95 if k > 0.95 else None, seed=40 + s)
    pill(d, t, at(L, "couple of years"), "≈ A COUPLE OF YEARS", 520, 720, GREEN, 40)
    rows = 4; tsec = at(L, "one section")
    for r in range(rows):
        x0 = 1040 + r * 200; act = ramp(t, tsec + 0.5 * r, 0.3) * (1 - ramp(t, tsec + 0.5 * r + 0.5, 0.3))
        b = dim_then(t, tsec, 0.4)
        d.rounded_rectangle(P(x0, 300, x0 + 180, 600), radius=16 * S, outline=(RED if act > 0.5 else GREY) + (int(255 * b),), width=3 * S)
        for j in range(3):
            if act > 0.5: d.line(P(x0 + 50 + j * 40, 560, x0 + 50 + j * 40, 520), fill=TRUNK + (int(255 * b),), width=8 * S)
            else: tree(d, x0 + 50 + j * 40, 560, 160, b, layers=3, seed=50 + r * 3 + j)
    text(d, (1430, 250), "ONE SECTION AT A TIME", 38, WHITE, "Black", anchor="mm", a=dim_then(t, tsec, 0.4))
    pill(d, t, at(L, "never lose"), "NEVER LOSE THE WHOLE CROP", 1430, 720, GREEN, 40)

def sc_replant(d, t):  # V31
    L = 30; gy = 820
    soil(d, gy, ramp(t, 0.1, 0.4))
    ko = ramp(t, at(L, "too old"), 0.4); kr = ramp(t, at(L, "replaced"), 0.8)
    tree(d, 560, gy, 520, dim_then(t, at(L, "too old"), 0.1) * (1 - 0.85 * kr), layers=6, sick=ko > 0.5, seed=60)
    pill(d, t, at(L, "too old"), "TOO OLD OR SICK", 560, 140, RED, 42)
    a = dim_then(t, at(L, "new seedling"), 0.3)
    potplant(d, 1040, gy - 150, 3, a)
    text(d, (1040, gy + 80), "NEW SEEDLING", 38, GREEN, "Black", anchor="mm", a=a)
    b = ramp(t, at(L, "starts again"), 0.5)
    pa.arrow(d, 1180, 560, 1440, 560, b)
    pa.sbean(d, 1560, 560, 70, dim_then(t, at(L, "from a seed"), 0.4))
    text(d, (1560, 680), "BACK TO A SEED", 38, AMBER, "Black", anchor="mm", a=b)

def sc_branch(d, t):  # V32
    L = 31
    a = ramp(t, 0.1, 0.3)
    lock(d, 960, 140, a * (1 - ramp(t, 1.0, 0.4)), opened=ramp(t, 0.3, 0.6))
    for i, w in enumerate(("more than once", "different rains")):
        b = dim_then(t, at(L, w), 0.2 + 0.1 * i); x = 520 + i * 880
        cloud(d, x, 230, b, 0.8); rain(d, t, b * ramp(t, at(L, w), 0.4), x - 70, x + 70, 270, 360, 10)
        text(d, (x, 380), ("1ST RAIN → FLOWERS", "2ND RAIN → MORE FLOWERS")[i], 30, WHITE, "Black", anchor="mm", a=b)
    ab = ramp(t, at(L, "one branch"), 0.5) * 0.7 + 0.3 * a
    d.line(P(150, 640, 1770, 600), fill=TRUNK + (int(255 * ab),), width=14 * S)
    for i in range(14): leaf(d, 200 + i * 115, 630 - i * 2.8, 90, -65 + (i % 2) * 130, ab)
    for i, (w, lab, kind) in enumerate((("flowers", "FLOWERS", "f"), ("green cherries", "GREEN", 0.0), ("red cherries", "RED", 1.0))):
        b = dim_then(t, at(L, w), 0.4); x = 420 + i * 540
        for j in range(4):
            xx = x - 120 + j * 80
            if kind == "f": flower(d, xx, 600 - i * 13, 26, b)
            else: pa.cherry(d, xx, 670 - i * 13, 26, b, cherry_col(kind), False)
        text(d, (x, 790), lab, 40, WHITE, "Black", anchor="mm", a=b)
    pill(d, t, at(L, "same time"), "ALL ON ONE BRANCH, AT THE SAME TIME", 960, 920, AMBER, 44)

def sc_unripe(d, t):  # V33
    L = 32
    ks = [1] * 14 + [0.05, 1, 1, 0.1, 1, 1, 1, 0.3]
    a = ramp(t, 0.1, 0.4)
    basket(d, 520, 600, a, ks)
    pill(d, t, at(L, "careful picking"), "PICK ONLY RIPE", 520, 240, GREEN, 46)
    b = ramp(t, at(L, "Unripe"), 0.4)
    for i in (14, 17, 21):
        x = 520 - 130 + (i % 9) * 32; y = 600 - 12 + (i // 9) * 18
        d.ellipse(P(x - 30, y - 30, x + 30, y + 30), outline=RED + (int(255 * b),), width=4 * S)
    text(d, (520, 820), "UNRIPE CHERRIES IN THE BATCH", 34, RED, "Black", anchor="mm", a=b)
    pa.arrow(d, 820, 560, 1080, 560, ramp(t, at(L, "into your cup") - 0.4, 0.4))
    topcup(d, t, 1300, 560, 160, at(L, "can bring") - 0.2)
    pill(d, t, at(L, "sour"), "SOUR", 1620, 470, RED, 46)
    pill(d, t, at(L, "grassy"), "GRASSY", 1620, 620, (120, 170, 70), 46)

def sc_recap(d, t):  # V34
    L = 33
    words = ["seed", "soldier", "butterfly", "nursery", "planting", "first flowers", "cherries", "harvest", "pruning"]
    labels = ["SEED", "SOLDIER", "BUTTERFLY", "NURSERY", "PLANTING", "FLOWERS", "CHERRIES", "HARVEST", "PRUNING"]
    wheel(d, t, 960, 590, 380, labels, [at(L, w) for w in words], 0.15, 30)
    heading(d, t, "THE COFFEE TREE LIFE CYCLE", 0.0)
    tree(d, 960, 760, 300, ramp(t, at(L, "harvest"), 0.6), layers=5, cher=0.95, seed=70)
    pa.sbean(d, 960, 600, 50, ramp(t, 0.2, 0.4) * (1 - ramp(t, at(L, "harvest"), 0.4)))

def D(i): return round(DUR[i] + 1.4, 1)
SCENES = {
    "t_hook": (sc_hook, D(0)), "t_decades": (sc_decades, D(1)), "t_promise": (sc_promise, D(2)),
    "t_twoseeds": (sc_twoseeds, D(4)), "t_peaberry": (sc_peaberry, D(5)), "t_whichseed": (sc_whichseed, D(6)),
    "t_fresh": (sc_fresh, D(7)), "t_root": (sc_root, D(8)), "t_soldier": (sc_soldier, D(9)), "t_butterfly": (sc_butterfly, D(10)),
    "t_months": (sc_months, D(12)), "t_height": (sc_height, D(14)), "t_years": (sc_years, D(15)), "t_flowers": (sc_flowers, D(17)),
    "t_pollen": (sc_pollen, D(18)), "t_ripen": (sc_ripen, D(20)), "t_colours": (sc_colours, D(21)), "t_sweet": (sc_sweet, D(22)),
    "t_harvests": (sc_harvests, D(23)), "t_strip": (sc_strip, D(25)), "t_process": (sc_process, D(26)), "t_loop": (sc_loop, D(27)),
    "t_prune": (sc_prune, D(28)), "t_stump": (sc_stump, D(29)), "t_replant": (sc_replant, D(30)), "t_branch": (sc_branch, D(31)),
    "t_unripe": (sc_unripe, D(32)), "t_recap": (sc_recap, D(33)),
}
def _amb(fn):
    def g(d, t):
        ambient(d, t); fn(d, t)
    return g
SCENES = {k: (_amb(f), dur) for k, (f, dur) in SCENES.items()}

def still(name, t, out):
    fn, _ = SCENES[name]; bg = ca.make_bg()
    ov = Image.new("RGBA", bg.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov); fn(d, t)
    bg.paste(ov, (0, 0), ov); bg.resize((ca.W // 2, ca.H // 2), Image.LANCZOS).save(out)

if __name__ == "__main__":
    ca.SCENES = SCENES; args = sys.argv[1:]
    if args and args[0] == "--check":
        for n, (fn, dur) in SCENES.items():
            bg = Image.new("RGBA", (ca.W * S, ca.H * S)); fn(ImageDraw.Draw(bg), dur * 0.9)
        print(sorted(set(MISSING)) or "all words found"); sys.exit()
    out = args.pop(0); os.makedirs(out, exist_ok=True)
    if args and args[0] == "--stills":
        for n in (args[1:] or list(SCENES)): still(n, SCENES[n][1] * 0.97, f"{out}/{n}.png")
        sys.exit()
    names = args or list(SCENES)
    with Pool(min(4, len(names))) as pool:
        for n in pool.imap_unordered(ca.render, [(n, out) for n in names]): print("done", n, flush=True)
