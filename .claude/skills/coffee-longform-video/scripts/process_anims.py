#!/usr/bin/env python3
"""Animated explainers for Coffee Zone · Coffee Knowledge: What is coffee processing? (Video 16).
Builds on barista_anims (at() word timing, pill, lock), connection_anims (photo_art cups), species_anims (Map, draw_map,
pin for the Indonesia map) and interview/specialty helpers (chip, heading, stamp, bean).

Usage: python3 process_anims.py <out_dir> [name ...]   |   python3 process_anims.py <out_dir> --stills [name ...]
Voice dir from PR_VOICE (lines.json + durs.json). New pieces: cherry()/dried() fruit, section() the cherry cut open with
labelled layers, tank() fermentation tank (open, sealed, CO2), fcard() a flavour card per process, sbean() a seed with
a coloured mucilage coat, coffee_bag() with a label.
"""
import math, os, sys
os.environ["BA_VOICE"] = os.environ.get("PR_VOICE", "/home/user/Coffeezone71/production/video16/voiceover")
from multiprocessing import Pool
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cup_anims as ca
from cup_anims import P, ramp, ease, mix, text, AMBER, CREAM, RED, GREEN
from workflow_anims import check, cross
from interview_anims import CX, heading, chip, wrap
from specialty_anims import stamp
from barista_anims import at, pill, lock, DUR, GREY, BLUE, TEAL, PURPLE, WHITE
from species_anims import Map, draw_map, pin
from latte_anims import topcup

S = ca.S
CHERRY = (200, 30, 40); MAROON = (140, 40, 45); DRIED = (112, 52, 44); PULP = (240, 190, 160); MUC = (238, 205, 120)
PARCH = (232, 220, 190); SILVER = (210, 210, 215); SEED = (150, 165, 120); HONEY = (232, 170, 50); EARTH = (160, 115, 70)
STEEL = (150, 158, 168); STEEL_D = (95, 102, 112)

# ---------------- pieces ----------------
def cherry(d, x, y, r, a, col=CHERRY, stem=True):
    if a <= 0: return
    al = int(255 * a)
    if stem: d.line(P(x, y - r * 0.9, x + r * 0.25, y - r * 1.5), fill=(70, 110, 50, al), width=int(max(3, r * 0.12) * S))
    d.ellipse(P(x - r, y - r, x + r, y + r), fill=col + (al,))
    d.ellipse(P(x - r * 0.55, y - r * 0.65, x - r * 0.1, y - r * 0.25), fill=mix(col, (255, 255, 255), 0.45) + (int(200 * a),))
    d.ellipse(P(x - r * 0.12, y + r * 0.72, x + r * 0.12, y + r * 0.9), fill=mix(col, (0, 0, 0), 0.5) + (al,))

def dried(d, x, y, r, a, k=1.0):
    """cherry drying: k 0 = fresh red, 1 = dark raisin"""
    if a <= 0: return
    col = mix(CHERRY, MAROON, min(1, k * 2)) if k < 0.5 else mix(MAROON, DRIED, (k - 0.5) * 2)
    rr = r * (1 - 0.15 * k)
    d.ellipse(P(x - rr - 4, y - rr - 4, x + rr + 4, y + rr + 4), outline=(225, 170, 150, int(150 * a)), width=3 * S)
    cherry(d, x, y, rr, a, col, stem=False)
    if k > 0.3:
        al = int(255 * a * min(1, (k - 0.3) / 0.4))
        for dx, dy in ((-0.3, -0.1), (0.2, 0.2), (0.05, -0.4)):
            d.arc(P(x + dx * r - r * 0.4, y + dy * r - r * 0.2, x + dx * r + r * 0.4, y + dy * r + r * 0.2), 200, 340, fill=(30, 12, 10, al), width=3 * S)

def sbean(d, x, y, r, a, coat=None, coat_k=1.0, col=PARCH, ang=0):
    """seed in parchment (oval), optionally with a glossy mucilage coat"""
    if a <= 0: return
    al = int(255 * a)
    if coat is not None and coat_k > 0:
        ca_ = int(200 * a * coat_k); g = r * 0.28
        d.ellipse(P(x - r * 0.75 - g, y - r - g, x + r * 0.75 + g, y + r + g), fill=coat + (ca_,))
    d.ellipse(P(x - r * 0.75, y - r, x + r * 0.75, y + r), fill=col + (al,), outline=mix(col, (0, 0, 0), 0.25) + (al,), width=2 * S)
    d.arc(P(x - r * 0.45, y - r * 0.9, x + r * 0.25, y + r * 0.9), -70, 70, fill=mix(col, (60, 40, 20), 0.45) + (al,), width=int(3 * S))

def leader_label(d, t, t0, x0, y0, x1, y1, s, col=WHITE, sz=44):
    a = ramp(t, t0, 0.35)
    if a <= 0: return
    k = ease(min(1, (t - t0) / 0.35))
    d.line(P(x0, y0, x0 + (x1 - x0) * k, y0 + (y1 - y0) * k), fill=col + (int(255 * a),), width=3 * S)
    d.ellipse(P(x0 - 8, y0 - 8, x0 + 8, y0 + 8), fill=col + (int(255 * a),))
    text(d, (x1 + 18, y1), s, sz, WHITE, "Black", anchor="lm", a=a)

def section(d, t, L, cx=620, cy=570, R=300, labels=True):
    """the cherry cut open: skin · pulp · mucilage · parchment · silverskin · seed"""
    ts = [at(L, w) for w in ("skin", "pulp", "mucilage", "parchment", "silverskin", "seed")] if labels else [0] * 6
    a0 = ramp(t, 0.1, 0.5)
    if a0 <= 0: return
    d.ellipse(P(cx - R, cy - R, cx + R, cy + R), fill=CHERRY + (int(255 * a0),))
    d.ellipse(P(cx - R * 0.94, cy - R * 0.94, cx + R * 0.94, cy + R * 0.94), fill=PULP + (int(255 * a0),))
    d.ellipse(P(cx - R * 0.74, cy - R * 0.74, cx + R * 0.74, cy + R * 0.74), fill=MUC + (int(230 * a0),))
    for sx in (-1, 1):
        x = cx + sx * R * 0.31; w, h = R * 0.3, R * 0.55
        d.ellipse(P(x - w - 10, cy - h - 10, x + w + 10, cy + h + 10), fill=PARCH + (int(255 * a0),))
        d.ellipse(P(x - w - 2, cy - h - 2, x + w + 2, cy + h + 2), fill=SILVER + (int(255 * a0),))
        d.ellipse(P(x - w + 4, cy - h + 4, x + w - 4, cy + h - 4), fill=SEED + (int(255 * a0),))
        d.line(P(cx + sx * R * 0.05, cy - h * 0.8, cx + sx * R * 0.05, cy + h * 0.8), fill=mix(SEED, (40, 50, 30), 0.5) + (int(255 * a0),), width=4 * S)
    if not labels: return
    pts = [(cx + R * 0.7, cy - R * 0.72), (cx + R * 0.82, cy - R * 0.3), (cx + R * 0.66, cy + R * 0.05), (cx + R * 0.52, cy + R * 0.33),
           (cx + R * 0.44, cy + R * 0.45), (cx + R * 0.3, cy + R * 0.12)]
    names = [("SKIN", CHERRY), ("PULP", PULP), ("MUCILAGE", MUC), ("PARCHMENT", PARCH), ("SILVERSKIN", SILVER), ("SEED", SEED)]
    for i, ((x0, y0), (nm, col)) in enumerate(zip(pts, names)):
        leader_label(d, t, ts[i], x0, y0, 1180, 230 + i * 125, nm, col)

def fcard(d, t, L, title, col, chips, icon, warn=None, sub=None):
    """flavour card: process name, an icon on the left, flavour chips appearing on their words"""
    a = ramp(t, 0.1, 0.4)
    text(d, (CX(), 120), title, 80, col, "Black", anchor="mm", a=a)
    if sub: text(d, (CX(), 200), sub, 40, CREAM, "Bold", anchor="mm", a=a)
    icon(d, t, 560, 560)
    for i, (s, w) in enumerate(chips):
        pill(d, t, at(L, w), s, 1290, 340 + i * 125, col, 50)
    if warn:
        s, w = warn; aw = ramp(t, at(L, w), 0.4)
        if aw > 0:
            fw = ca.font(40).getlength(s) / S + 120
            d.rounded_rectangle(P(CX() - fw / 2, 900, CX() + fw / 2, 990), radius=24 * S, fill=(40, 22, 18, int(235 * aw)), outline=RED + (int(255 * aw),), width=4 * S)
            cross(d, CX() - fw / 2 + 50, 945, aw, RED, 24)
            text(d, (CX() + 30, 945), s, 40, WHITE, "Black", anchor="mm", a=aw)

def tank(d, t, x, y, w, h, a, sealed=False, level=0.7):
    if a <= 0: return
    al = int(255 * a)
    d.rounded_rectangle(P(x - w / 2, y - h / 2, x + w / 2, y + h / 2), radius=30 * S, fill=(60, 66, 74, al), outline=STEEL + (al,), width=8 * S)
    top = y + h / 2 - h * level
    d.rounded_rectangle(P(x - w / 2 + 12, top, x + w / 2 - 12, y + h / 2 - 12), radius=22 * S, fill=(90, 120, 150, int(150 * a)))
    if sealed:
        d.rounded_rectangle(P(x - w / 2 - 20, y - h / 2 - 34, x + w / 2 + 20, y - h / 2 + 6), radius=14 * S, fill=STEEL_D + (al,), outline=STEEL + (al,), width=4 * S)
        d.rectangle(P(x + w * 0.25, y - h / 2 - 90, x + w * 0.25 + 26, y - h / 2 - 34), fill=STEEL + (al,))
        d.ellipse(P(x + w * 0.25 - 14, y - h / 2 - 110, x + w * 0.25 + 40, y - h / 2 - 70), fill=RED + (al,))
    return top

def beans_in(d, t, x, y, w, h, top, a, coat_k, n=28):
    for i in range(n):
        bx = x - w / 2 + 50 + (i * 97) % (w - 100); by = y + h / 2 - 40 - ((i * 53) % max(1, int(y + h / 2 - top - 60)))
        sbean(d, bx, by, 22, a, MUC, coat_k, ang=0)

def coffee_bag(d, t, x, y, a, rows, hl=None, t_hl=99):
    if a <= 0: return
    al = int(255 * a); w, h = 520, 700
    d.polygon(P(x - w / 2, y - h / 2 + 40, x + w / 2, y - h / 2 + 40, x + w / 2 - 10, y + h / 2, x - w / 2 + 10, y + h / 2), fill=(150, 112, 75, al))
    d.rectangle(P(x - w / 2, y - h / 2, x + w / 2, y - h / 2 + 50), fill=(120, 88, 58, al))
    d.rounded_rectangle(P(x - w / 2 + 50, y - 170, x + w / 2 - 50, y + 260), radius=18 * S, fill=(246, 240, 228, al))
    text(d, (x, y - 120), "SPECIALTY COFFEE", 34, (60, 40, 25), "Black", anchor="mm", a=a)
    for i, (k, v) in enumerate(rows):
        yy = y - 40 + i * 80
        if hl == i:
            hk = ramp(t, t_hl, 0.4)
            if hk > 0: d.rounded_rectangle(P(x - w / 2 + 62, yy - 32, x + w / 2 - 62, yy + 32), radius=12 * S, fill=AMBER + (int(255 * hk),))
        text(d, (x - w / 2 + 80, yy), k, 30, (110, 80, 55), "Bold", anchor="lm", a=a)
        text(d, (x + w / 2 - 80, yy), v, 32, (40, 25, 15), "Black", anchor="rm", a=a)

def arrow(d, x0, y0, x1, y1, a, col=AMBER, w=6):
    if a <= 0: return
    d.line(P(x0, y0, x1, y1), fill=col + (int(255 * a),), width=w * S)
    ang = math.atan2(y1 - y0, x1 - x0); hl = 26
    pts = [(x1, y1), (x1 - hl * math.cos(ang - 0.45), y1 - hl * math.sin(ang - 0.45)), (x1 - hl * math.cos(ang + 0.45), y1 - hl * math.sin(ang + 0.45))]
    d.polygon([tuple(P(*p)) for p in pts], fill=col + (int(255 * a),))

def ambient(d, t):
    """faint cherries and beans drifting up behind every scene, so no frame is an empty background"""
    for i in range(9):
        ph = (t * 0.035 + i * 0.113) % 1
        x = 110 + (i * 233) % 1720 + 30 * math.sin(t * 0.6 + i); y = 1140 - ph * 1260
        if i % 2: cherry(d, x, y, 22, 0.10, stem=False)
        else: sbean(d, x, y, 24, 0.12)

def dim_then(t, t_word, early=0.2):
    """alpha: 0.35 from `early`, full from the word"""
    return max(0.35 * ramp(t, early, 0.4), ramp(t, t_word, 0.35))

# ---------------- scenes (index = voice line - 1) ----------------
def sc_hook(d, t):  # V01
    L = 0
    chip(d, t, at(L, "same farm"), "SAME FARM · SAME DAY", 120, AMBER, 46)
    for k, (x, chips, w0) in enumerate(((CX() - 420, [("BLUEBERRY", "blueberries"), ("CHOCOLATE", "chocolate")], 0.3),
                                        (CX() + 420, [("LEMON", "lemon"), ("BLACK TEA", "black tea")], at(L, "The other")))):
        topcup(d, t, x, 470, 190, w0)
        for i, (s, w) in enumerate(chips): pill(d, t, at(L, w), s, x, 780 + i * 100, (PURPLE if k == 0 else (230, 200, 60)), 46)

def sc_what(d, t):  # V02
    L = 1
    cherry(d, CX(), 560, 200, ramp(t, 0.1, 0.4))
    text(d, (CX() + 260, 330), "?", 200, AMBER, "Black", anchor="mm", a=ramp(t, at(L, "So what"), 0.3))
    chip(d, t, at(L, "Nobody"), "no flavour added", 900, GREEN, 50)

LANES = [("WASHED", BLUE), ("NATURAL", CHERRY), ("HONEY", HONEY)]
def lanes(d, t, ts, subs=None, x0=420, y0=560):
    cherry(d, x0 - 200, y0, 110, ramp(t, 0.1, 0.4))
    for i, ((s, col), t0) in enumerate(zip(LANES, ts)):
        a = dim_then(t, t0, 0.15 + 0.12 * i); y = y0 + (i - 1) * 230
        arrow(d, x0 - 60, y0, x0 + 260 * ease(a), y0 + (y - y0) * ease(a), a, col)
        if a <= 0: continue
        d.rounded_rectangle(P(x0 + 300, y - 70, x0 + 760, y + 70), radius=26 * S, fill=col + (int(60 * a),), outline=col + (int(255 * a),), width=4 * S)
        text(d, (x0 + 530, y), s, 56, WHITE, "Black", anchor="mm", a=a)
        if subs: text(d, (x0 + 800, y), subs[i][0], 42, CREAM, "Bold", anchor="lm", a=ramp(t, subs[i][1], 0.4))

def sc_paths(d, t):  # V03
    L = 2
    lanes(d, t, [at(L, "processing"), at(L, "processing") + 0.3, at(L, "processing") + 0.6], x0=380)
    a = ramp(t, at(L, "at the end"), 0.4)
    lock(d, 1610, 480, a)
    text(d, (1610, 680), "READ THE BAG", 48, AMBER, "Black", anchor="mm", a=a)

def sc_layers(d, t):  # V06
    section(d, t, 5)

def sc_water(d, t):  # V07
    L = 6
    a = ramp(t, 0.1, 0.4); x, y0, y1 = CX(), 260, 820
    cherry(d, 380, 520, 130, a); text(d, (380, 740), "about half water", 44, CREAM, "Black", anchor="mm", a=ramp(t, at(L, "half water"), 0.4))
    if a > 0:
        d.rounded_rectangle(P(x - 70, y0, x + 70, y1), radius=30 * S, outline=CREAM + (int(255 * a),), width=6 * S)
        k = ramp(t, at(L, "dry the seed"), 2.0); lvl = 0.5 - 0.39 * k
        d.rounded_rectangle(P(x - 58, y1 - 12 - (y1 - y0 - 24) * lvl, x + 58, y1 - 12), radius=22 * S, fill=(90, 150, 220, int(230 * a)))
        text(d, (x, y1 + 50), f"{round(lvl * 100)} % water", 44, WHITE, "Black", anchor="mm", a=a)
    sbean(d, 1500, 520, 90, ramp(t, at(L, "ten to twelve"), 0.4), col=(200, 205, 170))
    text(d, (1500, 700), "10–12 %", 70, GREEN, "Black", anchor="mm", a=ramp(t, at(L, "ten to twelve"), 0.4))
    pill(d, t, at(L, "remove the fruit"), "1 · REMOVE THE FRUIT", 560, 960, AMBER, 44)
    pill(d, t, at(L, "dry the seed"), "2 · DRY THE SEED", 1360, 960, AMBER, 44)

def sc_three(d, t):  # V08
    L = 7
    lanes(d, t, [0.2, 0.4, 0.6], [("fruit off before drying", at(L, "before drying")), ("fruit off after drying", at(L, "after drying")),
                                  ("in between", at(L, "in between"))], x0=360)
    chip(d, t, at(L, "changes"), "this choice changes the taste", 1000, GREEN, 46)

def sc_tank(d, t):  # V10
    L = 9
    a = ramp(t, 0.1, 0.4); x, y, w, h = 700, 600, 760, 520
    top = tank(d, t, x, y, w, h, a)
    if a > 0:
        coat = 1 - ramp(t, at(L, "loosens"), 2.0)
        beans_in(d, t, x, y, w, h, top, a, coat)
    pill(d, t, 0.2, "sticky mucilage", 1420, 360, MUC, 46)
    pill(d, t, at(L, "half a day"), "½ day → a few days", 1420, 520, AMBER, 46)
    pill(d, t, at(L, "loosens"), "fermentation loosens it", 1420, 680, TEAL, 46)
    pill(d, t, at(L, "washed away"), "then washed away", 1420, 840, BLUE, 46)

def ic_washed(d, t, x, y):
    for i, (dx, dy) in enumerate(((-90, -60), (60, -90), (-20, 70), (120, 60))): sbean(d, x + dx, y + dy, 70, ramp(t, 0.2 + i * 0.1, 0.4))
def ic_natural(d, t, x, y):
    for i, (dx, dy) in enumerate(((-90, -60), (60, -90), (-20, 70), (120, 60))): dried(d, x + dx, y + dy, 80, ramp(t, 0.2 + i * 0.1, 0.4), 1.0)
def ic_honey(d, t, x, y):
    for i, (dx, dy) in enumerate(((-90, -60), (60, -90), (-20, 70), (120, 60))): sbean(d, x + dx, y + dy, 70, ramp(t, 0.2 + i * 0.1, 0.4), HONEY, 1.0)
def ic_wet(d, t, x, y):
    for i, (dx, dy) in enumerate(((-90, -60), (60, -90), (-20, 70), (120, 60))): sbean(d, x + dx, y + dy, 70, ramp(t, 0.2 + i * 0.1, 0.4), col=(90, 120, 110))
def ic_exp(d, t, x, y):
    tank(d, t, x, y + 40, 300, 380, ramp(t, 0.2, 0.4), sealed=True, level=0.6)

def sc_washed(d, t):  # V12
    fcard(d, t, 11, "WASHED", BLUE, [("CLEAN", "clean"), ("BRIGHT", "bright"), ("CLEAR ACIDITY", "acidity"), ("THE PLACE IT GREW", "place")],
          ic_washed, ("uses a lot of water", "lot of water"))

def sc_dark(d, t):  # V14
    L = 13
    k = min(1, max(0, (t - 0.3) / max(1, at(L, "raisins") - 0.3)))
    chip(d, t, 0.1, "NATURAL · drying in the fruit", 120, CHERRY, 46)
    for i in range(6):
        x = 360 + i * 240; ph = (t * 1.5 + i * 0.7)
        dried(d, x, 520 + 10 * math.sin(ph), 85, ramp(t, 0.1 + i * 0.06, 0.4), k)
    pill(d, t, at(L, "turned"), "turned many times a day", 560, 760, AMBER, 44)
    pill(d, t, at(L, "weeks"), "often several weeks", 1360, 760, AMBER, 44)
    pill(d, t, at(L, "removed"), "then the dried fruit is removed", CX(), 900, GREEN, 46)

def sc_natural(d, t):  # V15
    fcard(d, t, 14, "NATURAL", CHERRY, [("FRUITY", "fruity"), ("SWEET", "sweet"), ("HEAVIER BODY", "heavier body"), ("BERRIES · CHOCOLATE", "berries")],
          ic_natural, ("dried badly = boozy or mouldy", "risky"))

def sc_nohoney(d, t):  # V17
    L = 16
    a = ramp(t, 0.1, 0.4); x, y = 640, 540
    if a > 0:
        al = int(255 * a)
        d.rounded_rectangle(P(x - 130, y - 120, x + 130, y + 170), radius=40 * S, fill=(235, 170, 40, int(220 * a)), outline=(255, 230, 160, al), width=5 * S)
        d.rectangle(P(x - 100, y - 170, x + 100, y - 120), fill=(150, 100, 50, al))
        text(d, (x, y + 30), "HONEY", 44, (90, 50, 10), "Black", anchor="mm", a=a)
        cross(d, x + 150, y - 150, ramp(t, at(L, "no honey"), 0.3), RED, 50)
    k = ramp(t, at(L, "sticky"), 0.4)
    sbean(d, 1300, 540, 130, k, HONEY, 1.0)
    text(d, (1300, 790), "the sticky, golden layer", 46, CREAM, "Black", anchor="mm", a=k)
    chip(d, t, at(L, "no honey"), "NO HONEY ADDED", 960, RED, 50)

def sc_honeys(d, t):  # V18
    L = 17
    for i, (s, col, w) in enumerate((("YELLOW", (240, 205, 80), "yellow"), ("RED", (200, 80, 50), "red"), ("BLACK", (95, 55, 45), "black"))):
        x = 480 + i * 480; a = dim_then(t, at(L, w), 0.15 + 0.12 * i)
        sbean(d, x, 470, 110, a, col, 0.5 + 0.25 * i)
        text(d, (x, 680), s + " HONEY", 50, WHITE, "Black", anchor="mm", a=a)
    ka = ramp(t, at(L, "darker"), 0.5)
    arrow(d, 340, 790, 340 + 1240 * ease(ka), 790, ka, AMBER, 7)
    text(d, (CX(), 860), "more mucilage · slower drying", 46, AMBER, "Black", anchor="mm", a=ka)
    chip(d, t, at(L, "Each farm"), "names vary by farm", 980, GREY, 42)

def sc_honey(d, t):  # V19
    fcard(d, t, 18, "HONEY", HONEY, [("SWEET", "sweet"), ("ROUND", "round"), ("BALANCED", "balance")], ic_honey)

INDO = Map(94, 142, -11, 7, (60, 200, 1080, 700))
def sc_wethull(d, t):  # V20
    L = 19
    a = ramp(t, 0.1, 0.5)
    draw_map(d, t, INDO, {"Indonesia": ((200, 150, 90), at(L, "Indonesia"))}, a)
    pin(d, t, at(L, "Sumatra"), INDO.xy(99.5, 1.0), AMBER, "SUMATRA", sz=40)
    kp = ramp(t, at(L, "wet-hulling") - 0.3, 0.4)
    if kp > 0: d.rounded_rectangle(P(1050, 150, 1860, 900), radius=36 * S, fill=(26, 16, 10, int(235 * kp)), outline=(90, 70, 50, int(255 * kp)), width=3 * S)
    text(d, (600, 140), "INDONESIA", 60, AMBER, "Black", anchor="mm", a=ramp(t, at(L, "Indonesia"), 0.4))
    text(d, (1450, 230), "WET-HULLING", 60, WHITE, "Black", anchor="mm", a=ramp(t, at(L, "wet-hulling"), 0.4))
    pill(d, t, at(L, "parchment"), "1 · parchment off while still wet", 1450, 420, TEAL, 40)
    pill(d, t, at(L, "dried again"), "2 · then dried again", 1450, 560, TEAL, 40)
    sbean(d, 1350, 780, 80, ramp(t, at(L, "parchment"), 0.4), col=(90, 120, 110))
    sbean(d, 1560, 780, 80, ramp(t, at(L, "dried again"), 0.4), col=(110, 135, 120))

def sc_wetcard(d, t):  # V21
    L = 20
    fcard(d, t, L, "WET-HULLED", EARTH, [("EARTHY", "earthy"), ("SPICY", "spicy"), ("HEAVY BODY", "heavy body"), ("LOW ACIDITY", "low acidity")], ic_wet)
    chip(d, t, at(L, "full video"), "▶ full video: link in the description", 960, AMBER, 40)

def sc_anaer(d, t):  # V22
    L = 21
    a = ramp(t, 0.1, 0.4); x, y, w, h = 700, 620, 620, 560
    k = ramp(t, at(L, "sealed"), 0.6)
    top = tank(d, t, x, y, w, h, a, sealed=k > 0.5)
    if a > 0: beans_in(d, t, x, y, w, h, top, a, 1.0, n=20)
    text(d, (1420, 260), "ANAEROBIC", 74, PURPLE, "Black", anchor="mm", a=ramp(t, at(L, "anaerobic"), 0.4))
    pill(d, t, at(L, "sealed"), "sealed tanks or bags", 1420, 460, PURPLE, 46)
    ko = ramp(t, at(L, "oxygen"), 0.4)
    if ko > 0:
        text(d, (1420, 640), "O₂", 110, (140, 190, 240), "Black", anchor="mm", a=ko)
        cross(d, 1500, 590, ko, RED, 34)
        text(d, (1420, 760), "very little oxygen", 44, CREAM, "Black", anchor="mm", a=ko)

def sc_carbonic(d, t):  # V23
    L = 22
    a = ramp(t, 0.1, 0.4); x, y, w, h = 700, 620, 620, 560
    top = tank(d, t, x, y, w, h, a, sealed=True)
    if a > 0: beans_in(d, t, x, y, w, h, top, a, 1.0, n=20)
    kc = ramp(t, at(L, "carbon dioxide"), 0.5)
    if kc > 0:
        d.line(P(x - w / 2 - 200, y + 150, x - w / 2, y + 150), fill=STEEL + (int(255 * kc),), width=14 * S)
        text(d, (x - w / 2 - 120, y + 100), "CO₂", 48, WHITE, "Black", anchor="mm", a=kc)
        for i in range(24):
            ph = ((t - at(L, "carbon dioxide")) * 0.6 + i / 24) % 1
            bx = x - w / 2 + 60 + (i * 131) % (w - 120); by = y + h / 2 - 40 - ph * (h - 120)
            r = 8 + (i % 3) * 4
            d.ellipse(P(bx - r, by - r, bx + r, by + r), outline=(220, 235, 255, int(200 * kc)), width=3 * S)
    text(d, (1450, 280), "CARBONIC", 70, PURPLE, "Black", anchor="mm", a=ramp(t, 0.2, 0.4))
    text(d, (1450, 360), "MACERATION", 70, PURPLE, "Black", anchor="mm", a=ramp(t, 0.2, 0.4))
    kw = ramp(t, at(L, "winemaking"), 0.4)
    if kw > 0:
        al = int(255 * kw); gx, gy = 1450, 560
        d.chord(P(gx - 70, gy - 90, gx + 70, gy + 50), 0, 180, fill=(150, 20, 50, al))
        d.arc(P(gx - 70, gy - 90, gx + 70, gy + 50), 180, 360, fill=(230, 230, 235, al), width=4 * S)
        d.line(P(gx - 70, gy - 20, gx + 70, gy - 20), fill=(230, 230, 235, al), width=3 * S)
        d.line(P(gx, gy + 50, gx, gy + 150), fill=(230, 230, 235, al), width=6 * S)
        d.line(P(gx - 50, gy + 150, gx + 50, gy + 150), fill=(230, 230, 235, al), width=6 * S)
        text(d, (gx, gy + 220), "borrowed from winemaking", 42, CREAM, "Black", anchor="mm", a=kw)
    pill(d, t, at(L, "filled"), "tank filled with CO₂ first", 1450, 900, TEAL, 42)

def sc_exp(d, t):  # V24
    fcard(d, t, 23, "EXPERIMENTAL", PURPLE, [("INTENSE", "intense"), ("TROPICAL FRUIT", "tropical"), ("WINE-LIKE", "wine"), ("EVEN CINNAMON", "cinnamon")],
          ic_exp, ("labels are used loosely", "loosely"))

def sc_roaster(d, t):  # V25
    L = 24
    a = ramp(t, 0.1, 0.4)
    top = tank(d, t, 960, 620, 520, 480, a, sealed=True, level=0.6)
    for i, (col, lab, w, x, y) in enumerate((((240, 160, 40), "FRUIT", "fruit", 430, 420), ((230, 60, 80), "FRUIT", "fruit", 430, 680),
                                            ((170, 100, 60), "SPICES", "spices", 1490, 550))):
        k = ramp(t, at(L, w) + 0.25 * (i % 2), 0.4)
        if k <= 0: continue
        if i < 2: cherry(d, x, y, 60, k, col)
        else:
            for j in range(3): d.rounded_rectangle(P(x - 70, y - 40 + j * 28, x + 70, y - 20 + j * 28), radius=10 * S, fill=col + (int(255 * k),))
        text(d, (x, y + 110), lab, 36, WHITE, "Black", anchor="mm", a=k)
        tx = 960 + (-280 if x < 960 else 280)
        arrow(d, x + (90 if x < 960 else -90), y, tx, 560, k, AMBER, 5)
    chip(d, t, at(L, "fermented"), "CO-FERMENTED / INFUSED", 160, PURPLE, 50)
    pill(d, t, at(L, "fun"), "can be fun", 500, 920, GREEN, 46)
    pill(d, t, at(L, "ask your roaster"), "ask your roaster how it was made", 1300, 920, AMBER, 46)

def sc_same(d, t):  # V30
    L = 29
    cherry(d, CX(), 330, 110, ramp(t, 0.1, 0.4))
    for k, (x, s, col) in enumerate(((CX() - 420, "WASHED", BLUE), (CX() + 420, "NATURAL", CHERRY))):
        a = ramp(t, 0.5 + 0.3 * k, 0.4)
        arrow(d, CX() + (-1 if k == 0 else 1) * 80, 420, x, 560, a, col)
        topcup(d, t, x, 700, 150, 0.5 + 0.3 * k)
        text(d, (x, 900), s, 52, col, "Black", anchor="mm", a=a)
    chip(d, t, at(L, "different cup"), "different process = different cup", 1010, AMBER, 46)

def sc_label(d, t):  # V31
    L = 30
    a = ramp(t, 0.1, 0.4)
    lock(d, 1450, 400, a, ramp(t, at(L, "promised"), 0.6))
    coffee_bag(d, t, 700, 560, a, [("ORIGIN", "· · ·"), ("VARIETY", "· · ·"), ("PROCESS", "NATURAL"), ("ROAST", "· · ·")], hl=2, t_hl=at(L, "process"))
    text(d, (1450, 650), "ONE WORD:", 56, WHITE, "Black", anchor="mm", a=ramp(t, at(L, "one word"), 0.4))
    text(d, (1450, 740), "THE PROCESS", 70, AMBER, "Black", anchor="mm", a=ramp(t, at(L, "process"), 0.4))

def sc_choose(d, t):  # V32
    L = 31
    heading(d, t, "PICK BY YOUR TASTE", 0.0)
    for i, (like, s, col, w) in enumerate((("Clean & bright", "WASHED", BLUE, "clean"), ("Fruity & sweet", "NATURAL", CHERRY, "fruity"),
                                           ("Somewhere in between", "HONEY", HONEY, "in between"))):
        a = dim_then(t, at(L, w), 0.15 + 0.12 * i); y = 330 + i * 200; aw = ramp(t, at(L, w), 0.35)
        d.rounded_rectangle(P(300, y - 70, 1620, y + 70), radius=30 * S, fill=(36, 24, 16, int(235 * a)), outline=col + (int(255 * a),), width=4 * S)
        text(d, (360, y), like, 56, WHITE, "Black", anchor="lm", a=aw)
        text(d, (1080, y), "→", 60, AMBER, "Black", anchor="mm", a=a)
        text(d, (1560, y), s, 64, col, "Black", anchor="rm", a=a)

def sc_recap(d, t):  # V33
    L = 32
    heading(d, t, "RECAP", 0.0)
    a = ramp(t, 0.2, 0.4)
    for x, s in ((420, "METHOD"), (900, "FRUIT OFF"), (1420, "TASTE")): text(d, (x, 240), s, 40, GREY, "Black", anchor="mm", a=a)
    rows = [("WASHED", "first", "clean & bright", BLUE, "Washed:"), ("NATURAL", "after drying", "fruity & heavy", CHERRY, "Natural:"),
            ("HONEY", "partly", "sweet & round", HONEY, "Honey:"), ("NEWER", "sealed tanks", "even further", PURPLE, "newer")]
    for i, (m, f, tt, col, w) in enumerate(rows):
        ar = dim_then(t, at(L, w), 0.3 + 0.12 * i); y = 360 + i * 150
        d.rounded_rectangle(P(200, y - 60, 1720, y + 60), radius=24 * S, fill=col + (int(45 * ar),), outline=col + (int(255 * ar),), width=3 * S)
        text(d, (420, y), m, 52, col, "Black", anchor="mm", a=ar)
        text(d, (900, y), f, 46, WHITE, "Black", anchor="mm", a=ar)
        text(d, (1420, y), tt, 46, WHITE, "Black", anchor="mm", a=ar)

def D(i): return round(DUR[i] + 1.4, 1)
SCENES = {
    "p_hook": (sc_hook, D(0)), "p_what": (sc_what, D(1)), "p_paths": (sc_paths, D(2)), "p_layers": (sc_layers, D(5)),
    "p_water": (sc_water, D(6)), "p_three": (sc_three, D(7)), "p_tank": (sc_tank, D(9)), "p_washed": (sc_washed, D(11)),
    "p_dark": (sc_dark, D(13)), "p_natural": (sc_natural, D(14)), "p_nohoney": (sc_nohoney, D(16)), "p_honeys": (sc_honeys, D(17)),
    "p_honey": (sc_honey, D(18)), "p_wethull": (sc_wethull, D(19)), "p_wetcard": (sc_wetcard, D(20)), "p_anaer": (sc_anaer, D(21)),
    "p_carbonic": (sc_carbonic, D(22)), "p_exp": (sc_exp, D(23)), "p_roaster": (sc_roaster, D(24)), "p_same": (sc_same, D(29)),
    "p_label": (sc_label, D(30)), "p_choose": (sc_choose, D(31)), "p_recap": (sc_recap, D(32)),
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
    ca.SCENES = SCENES; args = sys.argv[1:]; out = args.pop(0); os.makedirs(out, exist_ok=True)
    if args and args[0] == "--stills":
        for n in (args[1:] or list(SCENES)): still(n, SCENES[n][1] * 0.97, f"{out}/{n}.png")
        sys.exit()
    names = args or list(SCENES)
    with Pool(min(4, len(names))) as pool:
        for n in pool.imap_unordered(ca.render, [(n, out) for n in names]): print("done", n, flush=True)
