#!/usr/bin/env python3
"""Animated explainers for Coffee Zone · Barista Academy Ep. 5: barista workflow. Same look as cup_anims.py.

Usage: python3 workflow_anims.py <out_dir> [name ...]   |   python3 workflow_anims.py <out_dir> --stills [name ...]

Reusable pieces: gantt() timeline bars that grow (sequential vs overlapping steps), pitcher(), cloth(), machine(),
ticket(), station() (top-down bar map), walker paths, check()/cross() marks, checklist().
Times inside a scene are seconds from the start of its voice line (estimated from the word position).
"""
import math, os, sys
from multiprocessing import Pool
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cup_anims as ca
import species_anims as sa
from cup_anims import P, ramp, ease, mix, text, AMBER, CREAM, RED, GREEN, ESP, MILK, FOAM, COFFEE
from species_anims import chip

S = ca.S
STEEL, STEEL_D = (196, 200, 206), (130, 136, 144)
DIM = (120, 100, 84)
BLUE = (110, 160, 235)

# ---------------- pieces ----------------
def check(d, x, y, a, col=GREEN, r=34):
    if a <= 0: return
    d.ellipse(P(x - r, y - r, x + r, y + r), fill=col + (int(255 * a),))
    d.line([tuple(P(x - r * .45, y)), tuple(P(x - r * .1, y + r * .38)), tuple(P(x + r * .5, y - r * .35))], fill=(255, 255, 255, int(255 * a)), width=7 * S, joint="curve")

def cross(d, x, y, a, col=RED, r=34):
    if a <= 0: return
    d.ellipse(P(x - r, y - r, x + r, y + r), fill=col + (int(255 * a),))
    k = r * .4
    for s in (1, -1): d.line(P(x - k, y - k * s, x + k, y + k * s), fill=(255, 255, 255, int(255 * a)), width=7 * S)

def pitcher(d, x, base, a, sc=1.0, milk=0.0, col=STEEL):
    """steel milk pitcher, spout to the right; milk = fill fraction"""
    if a <= 0: return
    al = int(255 * a); w0, w1, h = 70 * sc, 56 * sc, 150 * sc
    body = [(x - w0, base), (x + w0, base), (x + w1, base - h), (x - w1, base - h)]
    d.polygon([tuple(P(*p)) for p in body], fill=col + (al,))
    if milk > 0:
        mh = h * milk * 0.85
        k = mh / h; wl = w0 + (w1 - w0) * k
        d.polygon([tuple(P(*p)) for p in [(x - w0 + 6, base - 6), (x + w0 - 6, base - 6), (x + wl - 6, base - mh), (x - wl + 6, base - mh)]], fill=FOAM + (int(200 * a),))
    d.polygon([tuple(P(*p)) for p in [(x + w1 - 4, base - h), (x + w1 + 34 * sc, base - h - 18 * sc), (x + w1 + 6, base - h + 30 * sc)]], fill=col + (al,))
    d.arc(P(x - w0 - 46 * sc, base - h * .8, x - w0 + 20 * sc, base - h * .25), 90, 270, fill=STEEL_D + (al,), width=int(12 * sc * S))
    d.line(P(x - w1 + 10, base - h + 10, x - w0 + 14, base - 10), fill=(255, 255, 255, int(90 * a)), width=int(8 * sc * S))

def cloth(d, x, y, a, col=(90, 150, 200), sc=1.0):
    if a <= 0: return
    al = int(255 * a)
    d.rounded_rectangle(P(x - 70 * sc, y - 34 * sc, x + 70 * sc, y + 34 * sc), radius=int(14 * sc * S), fill=col + (al,))
    for k in (-1, 0, 1): d.line(P(x - 60 * sc, y + k * 16 * sc, x + 60 * sc, y + k * 16 * sc), fill=mix(col, (255, 255, 255), .3) + (al,), width=3 * S)

def machine(d, x, y, w, h, a):
    """front view of an espresso machine (generic, no brand)"""
    if a <= 0: return
    al = int(255 * a)
    d.rounded_rectangle(P(x, y, x + w, y + h), radius=24 * S, fill=(60, 52, 48, al), outline=STEEL_D + (al,), width=4 * S)
    d.rounded_rectangle(P(x + 30, y + 30, x + w - 30, y + 90), radius=12 * S, fill=(30, 26, 24, al))
    for i in range(2):
        gx = x + w * (0.3 + 0.4 * i)
        d.rectangle(P(gx - 34, y + h * .45, gx + 34, y + h * .58), fill=STEEL + (al,))
        d.rectangle(P(gx - 14, y + h * .58, gx + 14, y + h * .64), fill=STEEL_D + (al,))
    d.line(P(x + w - 20, y + h * .4, x + w + 30, y + h * .85), fill=STEEL + (al,), width=10 * S)
    d.rectangle(P(x + 20, y + h * .88, x + w - 20, y + h - 14), fill=(40, 36, 34, al))

def ticket(d, x, y, a, lab, col=CREAM, hl=False, w=230, h=150):
    if a <= 0: return
    al = int(255 * a); y += (1 - a) * 20
    d.rounded_rectangle(P(x - w / 2, y - h / 2, x + w / 2, y + h / 2), radius=10 * S, fill=(250, 246, 236, al),
                        outline=(AMBER if hl else (200, 190, 170)) + (al,), width=(7 if hl else 3) * S)
    for k in range(3): d.line(P(x - w / 2 + 24, y - 20 + k * 24, x + w / 2 - 24 - k * 30, y - 20 + k * 24), fill=(200, 190, 170, al), width=3 * S)
    text(d, (x, y - h / 2 + 30), lab, 30, (60, 36, 20), "Black", anchor="mm", a=a)

def gantt(d, t, rows, x0, y0, sx=70, rh=70, gap=26, t_axis=None):
    """rows: [(label, start_s, length_s, colour, t_show)] → bars grow from start; sx px per second"""
    for i, (lab, st, ln, col, ts) in enumerate(rows):
        y = y0 + i * (rh + gap); k = ease((t - ts) / 0.8)
        a = ramp(t, ts, 0.3)
        if a <= 0: continue
        text(d, (x0 - 24, y + rh / 2), lab, 34, CREAM, "Black", anchor="rm", a=a)
        if k > 0:
            d.rounded_rectangle(P(x0 + st * sx, y, x0 + st * sx + max(1, ln * sx * k), y + rh), radius=14 * S, fill=col + (int(230 * a),))
    if t_axis is not None:
        a = ramp(t, t_axis, 0.4)
        yb = y0 + len(rows) * (rh + gap) + 4
        d.line(P(x0, yb, x0 + 22 * sx, yb), fill=DIM + (int(255 * a),), width=3 * S)

def moving_bar(d, t, lab, y, x0, sx, st0, st1, tm0, tm1, ln, col, ts, rh=70):
    """a bar that appears at start st0 and slides to st1 between tm0 and tm1"""
    a = ramp(t, ts, 0.3)
    if a <= 0: return
    k = ease((t - ts) / 0.8); m = ease((t - tm0) / max(0.01, tm1 - tm0)); st = st0 + (st1 - st0) * m
    text(d, (x0 - 24, y + rh / 2), lab, 34, CREAM, "Black", anchor="rm", a=a)
    d.rounded_rectangle(P(x0 + st * sx, y, x0 + st * sx + max(1, ln * sx * k), y + rh), radius=14 * S, fill=col + (int(230 * a),))

def total(d, t, ts, x0, sx, end_s, y, s, col):
    a = ramp(t, ts, 0.4)
    if a <= 0: return
    x = x0 + end_s * sx
    d.line(P(x, y - 20, x, y + 40), fill=col + (int(255 * a),), width=5 * S)
    text(d, (x + 16, y + 10), s, 34, col, "Black", anchor="lm", a=a)

def figure(d, x, y, a, col=CREAM, sc=1.0):
    """simple standing barista seen from above-ish (head + body circle)"""
    if a <= 0: return
    al = int(255 * a)
    d.ellipse(P(x - 34 * sc, y - 34 * sc, x + 34 * sc, y + 34 * sc), fill=mix(col, (0, 0, 0), .35) + (al,))
    d.ellipse(P(x - 18 * sc, y - 18 * sc, x + 18 * sc, y + 18 * sc), fill=col + (al,))

def dotted_path(d, pts, k, col, width=6, dash=18):
    """draw the first fraction k of a polyline, dashed"""
    L = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]; tot = sum(L); lim = tot * k; acc = 0
    for i, l in enumerate(L):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        s = 0
        while s < l and acc + s < lim:
            e = min(l, s + dash, lim - acc)
            u0, u1 = s / l, e / l
            d.line(P(x0 + (x1 - x0) * u0, y0 + (y1 - y0) * u0, x0 + (x1 - x0) * u1, y0 + (y1 - y0) * u1), fill=col + (255,), width=width * S)
            s += dash * 2
        acc += l

def along(pts, k):
    L = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]; tot = sum(L); tgt = tot * max(0, min(1, k)); acc = 0
    for i, l in enumerate(L):
        if acc + l >= tgt:
            u = (tgt - acc) / l if l else 0
            return (pts[i][0] + (pts[i + 1][0] - pts[i][0]) * u, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * u)
        acc += l
    return pts[-1]

def checklist(d, t, items, x, y, gap=96, sz=48):
    for i, (s, t0) in enumerate(items):
        a = ramp(t, t0, 0.35)
        if a <= 0: continue
        check(d, x, y + i * gap, a, r=28)
        text(d, (x + 56, y + i * gap), s, sz, (255, 255, 255), "ExtraBold", anchor="lm", a=a)

def station(d, t, ox, oy, sc, t_items):
    """top-down bar: counter, machine, cups by size, pitchers, two cloths. t_items: dict part -> t0"""
    a0 = ramp(t, t_items.get("counter", 0), 0.4)
    d.rounded_rectangle(P(ox, oy, ox + 1100 * sc, oy + 520 * sc), radius=int(30 * sc * S), fill=(92, 72, 56, int(255 * a0)), outline=(140, 110, 84, int(255 * a0)), width=4 * S)
    a = ramp(t, t_items.get("machine", 0), 0.4)
    if a > 0:
        d.rounded_rectangle(P(ox + 360 * sc, oy + 30 * sc, ox + 760 * sc, oy + 200 * sc), radius=int(20 * sc * S), fill=(54, 48, 44, int(255 * a)))
        text(d, (ox + 560 * sc, oy + 115 * sc), "MACHINE", int(34 * sc), CREAM, "Black", anchor="mm", a=a)
    a = ramp(t, t_items.get("cups", 99), 0.4)
    for i, r in enumerate((34, 42, 50)):
        for j in range(2):
            cx = ox + (120 + i * 105) * sc; cy = oy + (140 + j * 110) * sc - (1 - a) * 30
            if a > 0: d.ellipse(P(cx - r * sc, cy - r * sc, cx + r * sc, cy + r * sc), fill=(245, 240, 230, int(255 * a)), outline=(200, 190, 170, int(255 * a)), width=3 * S)
    if a > 0: text(d, (ox + 225 * sc, oy + 330 * sc), "CUPS BY SIZE", int(28 * sc), CREAM, "Black", anchor="mm", a=a)
    a = ramp(t, t_items.get("pitchers", 99), 0.4)
    for i in range(3):
        cx = ox + (850 + i * 80) * sc; cy = oy + 140 * sc - (1 - a) * 30
        if a > 0: d.ellipse(P(cx - 34 * sc, cy - 34 * sc, cx + 34 * sc, cy + 34 * sc), fill=STEEL + (int(255 * a),), outline=STEEL_D + (int(255 * a),), width=4 * S)
    if a > 0: text(d, (ox + 930 * sc, oy + 220 * sc), "CLEAN PITCHERS", int(28 * sc), CREAM, "Black", anchor="mm", a=a)
    a = ramp(t, t_items.get("wand_cloth", 99), 0.4)
    if a > 0:
        cloth(d, ox + 820 * sc, oy + 330 * sc, a, (90, 150, 200), sc * .8)
        text(d, (ox + 820 * sc, oy + 400 * sc), "STEAM WAND", int(26 * sc), CREAM, "Black", anchor="mm", a=a)
    a = ramp(t, t_items.get("counter_cloth", 99), 0.4)
    if a > 0:
        cloth(d, ox + 1000 * sc, oy + 330 * sc, a, (200, 110, 140), sc * .8)
        text(d, (ox + 1000 * sc, oy + 400 * sc), "COUNTER", int(26 * sc), CREAM, "Black", anchor="mm", a=a)
    a = ramp(t, t_items.get("you", 99), 0.4)
    if a > 0:
        figure(d, ox + 560 * sc, oy + 430 * sc, a, AMBER, sc * 1.2)
        text(d, (ox + 560 * sc, oy + 500 * sc), "YOU", int(26 * sc), AMBER, "Black", anchor="mm", a=a)

# ---------------- scenes ----------------
def sc_less(d, t):  # V02 (1.3 s)
    a = ramp(t, 0.0, 0.25)
    text(d, (960, 520), "THEY MOVE LESS.", 120, AMBER, "Black", anchor="mm", a=a)
    k = ease(t / 1.2)
    pts = [(560, 760), (760, 700), (1160, 760), (1360, 700)]
    dotted_path(d, pts, k, RED, 6)
    x, y = along(pts, k); figure(d, x, y, a, RED, 0.8)
    figure(d, 960, 860, a, GREEN, 0.8)
    d.arc(P(900, 800, 1020, 920), 200, 340, fill=GREEN + (int(255 * a),), width=6 * S)

def sc_steps(d, t):  # V03: the steps of one milk drink, then the one habit
    text(d, (960, 200), "THE ORDER OF STEPS", 70, AMBER, "Black", anchor="mm", a=ramp(t, 1.2, 0.4))
    steps = ["CUP", "SHOT", "MILK", "WIPE", "POUR", "SERVE"]
    for i, s in enumerate(steps):
        x = 260 + i * 280; t0 = 1.6 + i * 0.35; a = ramp(t, t0, 0.3)
        if a <= 0: continue
        d.rounded_rectangle(P(x - 115, 420, x + 115, 540), radius=22 * S, fill=AMBER + (int(50 * a),), outline=AMBER + (int(255 * a),), width=4 * S)
        text(d, (x, 480), s, 46, (255, 255, 255), "Black", anchor="mm", a=a)
        if i: text(d, (x - 140, 480), "›", 60, AMBER, "Black", anchor="mm", a=a)
    a = ramp(t, 4.3, 0.4)
    if a > 0:
        d.rounded_rectangle(P(440, 680, 1480, 820), radius=26 * S, fill=GREEN + (int(50 * a),), outline=GREEN + (int(255 * a),), width=4 * S)
        text(d, (960, 750), "+ THE ONE HABIT THAT KEEPS QUALITY", 40, (255, 255, 255), "Black", anchor="mm", a=a)

def sc_tease(d, t):  # V04
    a = ramp(t, 0.0, 0.4); sc = 0.9 + 0.1 * a
    d.rounded_rectangle(P(960 - 420 * sc, 300, 960 + 420 * sc, 700), radius=40 * S, fill=(40, 30, 22, int(230 * a)), outline=AMBER + (int(255 * a),), width=6 * S)
    text(d, (960, 420), "THE #1 HABIT", 90, AMBER, "Black", anchor="mm", a=a)
    text(d, (960, 560), "?", 150, (255, 255, 255), "Black", anchor="mm", a=a * (0.6 + 0.4 * abs(math.sin(t * 3))))
    chip(d, t, 1.8, (960, 790), "AT THE END · MOST BEGINNERS SKIP IT", RED, 36, anchor="m")

def sc_define(d, t):  # V06
    text(d, (960, 230), "WORKFLOW =", 110, AMBER, "Black", anchor="mm", a=ramp(t, 0.0, 0.4))
    a1 = ramp(t, 1.4, 0.4); a2 = ramp(t, 3.2, 0.4)
    text(d, (960, 430), "the ORDER of every step", 64, (255, 255, 255), "ExtraBold", anchor="mm", a=a1)
    text(d, (960, 540), "+ the PLACE of everything", 64, (255, 255, 255), "ExtraBold", anchor="mm", a=a2)
    a3 = ramp(t, 6.0, 0.4)
    if a3 > 0:
        d.rounded_rectangle(P(700, 680, 1220, 820), radius=30 * S, fill=GREEN + (int(60 * a3),), outline=GREEN + (int(255 * a3),), width=5 * S)
        text(d, (960, 750), "= SPEED", 70, GREEN, "Black", anchor="mm", a=a3)

def sc_chef(d, t):  # V07
    text(d, (960, 140), "LIKE A CHEF'S KITCHEN", 64, AMBER, "Black", anchor="mm", a=ramp(t, 0.4, 0.4))
    # a cook's board: bowls in a neat arc around a figure
    figure(d, 960, 640, ramp(t, 1.0, 0.4), CREAM, 1.4)
    cols = [(220, 80, 60), (90, 170, 80), (240, 200, 80), (240, 240, 230), (170, 110, 60), (110, 160, 235)]
    for i, c in enumerate(cols):
        ang = math.radians(200 + i * 28); x = 960 + 300 * math.cos(ang); y = 640 + 300 * math.sin(ang)
        a = ramp(t, 1.6 + i * 0.25, 0.3)
        if a > 0:
            d.ellipse(P(x - 50, y - 50, x + 50, y + 50), fill=(235, 230, 220, int(255 * a)))
            d.ellipse(P(x - 34, y - 34, x + 34, y + 34), fill=c + (int(255 * a),))
    a = ramp(t, 4.3, 0.4)
    if a > 0:
        d.arc(P(610, 290, 1310, 990), 190, 350, fill=GREEN + (int(200 * a),), width=5 * S)
        text(d, (960, 880), "everything within one step", 42, CREAM, "SemiBold", anchor="mm", a=a)
    text(d, (960, 990), "“MISE EN PLACE”", 64, (255, 255, 255), "BlackItalic", anchor="mm", a=ramp(t, 6.4, 0.4))
    chip(d, t, 7.5, (1500, 990), "= everything in its place", AMBER, 32, anchor="m")

def sc_station(d, t):  # V08
    text(d, (960, 110), "SET UP YOUR STATION", 64, AMBER, "Black", anchor="mm", a=ramp(t, 0.2, 0.4))
    station(d, t, 410, 230, 1.0, {"counter": 0.0, "machine": 0.2, "cups": 1.4, "pitchers": 4.1, "wand_cloth": 6.1, "counter_cloth": 7.4, "you": 0.6})

def sc_walk(d, t):  # V09
    station(d, 99, 410, 180, 1.0, {"counter": 0, "machine": 0, "cups": 0, "pitchers": 0, "wand_cloth": 0, "counter_cloth": 0})
    # red: walking off the bar to fetch things
    pts = [(970, 610), (970, 820), (300, 900), (220, 980), (300, 900), (970, 820), (970, 610)]
    k = ease((t - 0.6) / 3.2)
    if k > 0:
        dotted_path(d, pts, k, RED, 7)
        x, y = along(pts, k); figure(d, x, y, 1, RED, 1.0)
    else:
        figure(d, 970, 610, 1, AMBER, 1.2)
    text(d, (220, 1030), "STOCK ROOM", 30, RED, "Black", anchor="mm", a=ramp(t, 1.0, 0.3))
    for i in range(3):
        a = ramp(t, 4.0 + i * 0.4, 0.3)
        if a > 0: text(d, (1700, 300 + i * 70), "+ a few seconds", 40, RED, "ExtraBold", anchor="mm", a=a)
    a = ramp(t, 6.6, 0.4)
    if a > 0:
        d.rounded_rectangle(P(1530, 560, 1890, 680), radius=24 * S, fill=RED + (int(60 * a),), outline=RED + (int(255 * a),), width=4 * S)
        text(d, (1710, 620), "IN A RUSH: MINUTES", 34, (255, 255, 255), "Black", anchor="mm", a=a)

X0, SX = 430, 62
ESP_C, MILK_C = (150, 90, 50), (225, 210, 185)
def sc_twoslow(d, t):  # V10
    text(d, (960, 180), "THE MOST IMPORTANT IDEA", 64, AMBER, "Black", anchor="mm", a=ramp(t, 0.2, 0.4))
    text(d, (960, 290), "a milk drink has two slow parts", 48, CREAM, "SemiBold", anchor="mm", a=ramp(t, 3.2, 0.4))
    gantt(d, t, [("SHOT", 0, 7, ESP_C, 4.8), ("MILK", 0, 7, MILK_C, 6.1)], X0, 460, SX)

def sc_overlap(d, t):  # V11: one after the other → together
    text(d, (960, 150), "ONE AFTER THE OTHER", 56, RED, "Black", anchor="mm", a=ramp(t, 0.6, 0.4) * (1 - ramp(t, 3.0, 0.4)))
    text(d, (960, 150), "AT THE SAME TIME", 56, GREEN, "Black", anchor="mm", a=ramp(t, 3.3, 0.4))
    moving_bar(d, t, "SHOT", 360, X0, SX, 0, 0, 0, 1, 7, ESP_C, 0.0)
    moving_bar(d, t, "MILK", 466, X0, SX, 7, 0.5, 4.4, 5.8, 7, MILK_C, 0.0)
    # totals
    a = ramp(t, 1.6, 0.4) * (1 - ramp(t, 4.2, 0.4))
    if a > 0:
        x = X0 + 14 * SX; d.line(P(x, 340, x, 560), fill=RED + (int(255 * a),), width=5 * S)
        text(d, (x - 10, 620), "you wait…", 40, RED, "Black", anchor="rm", a=a)
    a = ramp(t, 6.2, 0.4)
    if a > 0:
        x = X0 + 7.5 * SX; d.line(P(x, 340, x, 560), fill=GREEN + (int(255 * a),), width=5 * S)
        text(d, (x + 16, 620), "both finish together", 40, GREEN, "Black", anchor="lm", a=a)
        check(d, x, 650 + 60, a)
    text(d, (960, 1010), "Bar lengths are an example, not a timing standard", 26, CREAM, "Medium", anchor="mm", a=ramp(t, 0.5, 0.4) * .8)

def sc_together(d, t):  # V14
    gantt(d, 99, [("SHOT", 0, 7, ESP_C, 0), ("MILK", 0.5, 7, MILK_C, 0)], X0, 300, SX)
    x = X0 + 7.5 * SX
    a = ramp(t, 0.4, 0.4)
    d.line(P(x, 280, x, 500), fill=GREEN + (int(255 * a),), width=5 * S)
    check(d, x, 560, a)
    text(d, (x + 60, 560), "milk ready = shot ready", 44, GREEN, "Black", anchor="lm", a=a)
    chip(d, t, 2.5, (420, 720), "NO WAITING", GREEN, 44)
    chip(d, t, 5.3, (420, 830), "NO SHOT SITTING AND LOSING ITS CREMA", AMBER, 44)

def wand(d, x, y, a, dirty=0.0, sc=1.0):
    if a <= 0: return
    al = int(255 * a)
    d.line(P(x, y, x + 60 * sc, y + 360 * sc), fill=STEEL + (al,), width=int(26 * sc * S))
    d.ellipse(P(x + 46 * sc, y + 350 * sc, x + 76 * sc, y + 380 * sc), fill=STEEL_D + (al,))
    if dirty > 0:
        for i, (dx, dy, r) in enumerate(((44, 300, 20), (36, 250, 14), (52, 330, 16), (28, 200, 10), (58, 360, 12))):
            d.ellipse(P(x + dx * sc - r, y + dy * sc - r, x + dx * sc + r, y + dy * sc + r), fill=(236, 220, 180, int(255 * a * dirty)))

def sc_dirty(d, t):  # V16
    wand(d, 380, 200, ramp(t, 0, 0.4), dirty=ramp(t, 0.9, 0.8), sc=1.5)
    cross(d, 520, 860, ramp(t, 1.4, 0.3))
    text(d, (760, 220), "SKIP THE WIPE…", 64, RED, "Black", a=ramp(t, 0.2, 0.4))
    text(d, (760, 320), "milk dries on the wand", 46, CREAM, "SemiBold", a=ramp(t, 1.1, 0.4))
    chip(d, t, 2.9, (760, 470), "HARDER TO CLEAN", RED, 44)
    chip(d, t, 4.4, (760, 580), "UNHYGIENIC", RED, 44)
    chip(d, t, 7.3, (760, 690), "NEXT MILK CAN TASTE BURNT", RED, 44)

def sc_tickets(d, t):  # V18
    text(d, (960, 170), "READ AHEAD", 72, AMBER, "Black", anchor="mm", a=ramp(t, 0.2, 0.4))
    labs = ["LATTE", "CAPPUCCINO", "FLAT WHITE"]
    for i, s in enumerate(labs):
        x = 560 + i * 400; ts = 0.4 + i * 0.25
        hl = (i == 0 and t > 1.8) or (i > 0 and t > 3.8)
        ticket(d, x, 520, ramp(t, ts, 0.3), s, hl=hl, w=300, h=200)
    a = ramp(t, 3.8, 0.4)
    if a > 0:
        d.line(P(560, 690, 1360, 690), fill=AMBER + (int(255 * a),), width=5 * S)
        text(d, (960, 760), "look at the next two or three", 46, CREAM, "SemiBold", anchor="mm", a=a)

def sc_onepitcher(d, t):  # V19
    text(d, (960, 140), "SAME MILK? ONE BIGGER PITCHER", 60, AMBER, "Black", anchor="mm", a=ramp(t, 0.2, 0.4))
    a = ramp(t, 0.6, 0.3)
    ticket(d, 520, 380, a, "LATTE", w=260, h=170); ticket(d, 520, 600, a, "LATTE", w=260, h=170)
    text(d, (520, 720), "whole milk · same foam", 32, CREAM, "SemiBold", anchor="mm", a=ramp(t, 1.5, 0.4))
    k = ramp(t, 3.8, 0.6)
    if k > 0:
        d.line(P(680, 490, 680 + 240 * k, 490), fill=AMBER + (255,), width=6 * S)
        if k > 0.95: d.polygon([tuple(P(*p)) for p in ((940, 490), (912, 472), (912, 508))], fill=AMBER + (255,))
    pitcher(d, 1240, 720, ramp(t, 4.2, 0.4), 1.6, milk=ramp(t, 4.6, 1.0) * 0.8)
    text(d, (1240, 800), "steam for two", 40, (255, 255, 255), "Black", anchor="mm", a=ramp(t, 4.4, 0.4))
    chip(d, t, 6.2, (1240, 900), "IF THE FOAM FITS BOTH", GREEN, 36, anchor="m")

def sc_twopitchers(d, t):  # V20
    text(d, (960, 140), "DIFFERENT? SEPARATE PITCHERS", 60, RED, "Black", anchor="mm", a=ramp(t, 0.0, 0.4))
    rows = [("WHOLE MILK", "OAT MILK", 0.4), ("DRY CAPPUCCINO", "FLAT WHITE", 3.0)]
    for j, (l, r, t0) in enumerate(rows):
        y = 380 + j * 330; a = ramp(t, t0, 0.4)
        if j == 1 and t0 > 0: a2 = ramp(t, 4.4, 0.4)
        else: a2 = a
        ticket(d, 460, y, a, l, w=330, h=150); ticket(d, 1460, y, a2, r, w=330, h=150)
        pitcher(d, 820, y + 110, ramp(t, 6.4, 0.4), 0.9, milk=0.6)
        pitcher(d, 1100, y + 110, ramp(t, 6.4, 0.4), 0.9, milk=0.6)
    text(d, (960, 360), "≠", 100, RED, "Black", anchor="mm", a=ramp(t, 1.0, 0.4) * (1 - ramp(t, 6.2, 0.3)))
    text(d, (960, 690), "≠", 100, RED, "Black", anchor="mm", a=ramp(t, 4.8, 0.4) * (1 - ramp(t, 6.2, 0.3)))
    chip(d, t, 6.6, (960, 1000), "ONE PITCHER EACH", AMBER, 40, anchor="m")

def sc_three(d, t):  # V21
    text(d, (960, 110), "THREE DRINKS, SAME RULE", 60, AMBER, "Black", anchor="mm", a=ramp(t, 0.2, 0.4))
    sx = 52; x0 = 470
    rows = [("SHOT 1", 0, 6, ESP_C, 2.3), ("SHOT 2", 1, 6, ESP_C, 2.5), ("SHOT 3", 2, 6, ESP_C, 2.7),
            ("MILK 1+2", 0.5, 7, MILK_C, 3.5), ("MILK 3", 2.5, 7, MILK_C, 3.8)]
    gantt(d, t, rows, x0, 200, sx, rh=58, gap=20)
    for i in range(3):
        st = 8 + i * 2.2; a = ramp(t, 4.9 + i * 0.3, 0.3)
        if a > 0:
            x = x0 + st * sx; y = 200 + 5 * 78 + 20
            d.rounded_rectangle(P(x, y, x + 2.0 * sx, y + 58), radius=12 * S, fill=AMBER + (int(230 * a),))
            text(d, (x + 1.0 * sx, y + 29), f"POUR {i + 1}", 24, (30, 20, 10), "Black", anchor="mm", a=a)
    text(d, (x0 - 24, 200 + 5 * 78 + 49), "POUR", 34, CREAM, "Black", anchor="rm", a=ramp(t, 4.9, 0.3))
    a = ramp(t, 6.1, 0.4)
    if a > 0:
        x = x0 + 15 * sx; d.line(P(x, 190, x, 700), fill=GREEN + (int(255 * a),), width=5 * S)
        text(d, (x + 20, 660), "SERVE", 44, GREEN, "Black", anchor="lm", a=a)
        text(d, (x + 20, 710), "together", 34, GREEN, "SemiBold", anchor="lm", a=a)
    text(d, (960, 1010), "An example order, not a timing standard", 26, CREAM, "Medium", anchor="mm", a=ramp(t, 0.5, 0.4) * .8)

def sc_fewer(d, t):  # V23
    a1 = ramp(t, 1.2, 0.4)
    text(d, (960, 330), "NOT FASTER HANDS", 84, RED, "Black", anchor="mm", a=a1)
    if a1 > 0:
        k = ramp(t, 2.6, 0.4)
        if k > 0: d.line(P(560, 330, 560 + 800 * k, 330), fill=RED + (255,), width=10 * S)
    text(d, (960, 560), "FEWER STEPS", 110, GREEN, "Black", anchor="mm", a=ramp(t, 4.1, 0.4))
    text(d, (960, 700), "in the right order", 60, (255, 255, 255), "ExtraBold", anchor="mm", a=ramp(t, 5.4, 0.4))

def sc_habit(d, t):  # V24
    a = ramp(t, 0.0, 0.3)
    text(d, (960, 460), "THE #1 HABIT", 130, AMBER, "Black", anchor="mm", a=a)
    for i in range(3):
        r = 260 + 80 * ((t * 1.5 + i / 3) % 1); al = (1 - ((t * 1.5 + i / 3) % 1)) * a
        d.ellipse(P(960 - r * 2.2, 460 - r * .8, 960 + r * 2.2, 460 + r * .8), outline=AMBER + (int(120 * al),), width=3 * S)
    text(d, (960, 640), "…is not a speed trick", 48, CREAM, "SemiBold", anchor="mm", a=ramp(t, 1.0, 0.4))

def sc_reset(d, t):  # V25
    text(d, (960, 150), "RESET YOUR STATION", 76, GREEN, "Black", anchor="mm", a=ramp(t, 0.1, 0.4))
    text(d, (960, 240), "after every drink", 50, (255, 255, 255), "ExtraBold", anchor="mm", a=ramp(t, 1.0, 0.4))
    checklist(d, t, [("Pitcher rinsed", 2.4), ("Wand clean", 3.5), ("Cloth back in its place", 4.4), ("Cups ready", 6.1)], 620, 400, 120, 54)
    pitcher(d, 1480, 560, ramp(t, 2.4, 0.4), 0.9)
    cloth(d, 1500, 720, ramp(t, 4.4, 0.4), (90, 150, 200), 0.9)

def sc_recap(d, t):  # V27
    text(d, (960, 120), "QUICK RECAP", 70, AMBER, "Black", anchor="mm", a=ramp(t, 0.1, 0.4))
    items = [("1", "Set up your station", 0.8), ("2", "Start the shot first", 2.4), ("3", "Clean as you go", 4.0), ("4", "Read ahead", 5.2), ("5", "Reset after every drink", 6.4)]
    for i, (n, s, t0) in enumerate(items):
        a = ramp(t, t0, 0.35); y = 270 + i * 150
        if a <= 0: continue
        col = GREEN if i == 4 else AMBER
        d.ellipse(P(500, y - 50, 600, y + 50), fill=col + (int(255 * a),))
        text(d, (550, y), n, 56, (20, 14, 8), "Black", anchor="mm", a=a)
        text(d, (650, y), s, 60, (255, 255, 255), "ExtraBold", anchor="lm", a=a)

SCENES = {
    "w_less": (sc_less, 1.7), "w_steps": (sc_steps, 7.7), "w_tease": (sc_tease, 4.0), "w_define": (sc_define, 8.2),
    "w_chef": (sc_chef, 9.7), "w_station": (sc_station, 8.7), "w_walk": (sc_walk, 7.8), "w_twoslow": (sc_twoslow, 7.3),
    "w_overlap": (sc_overlap, 9.2), "w_together": (sc_together, 6.6), "w_dirty": (sc_dirty, 8.4), "w_tickets": (sc_tickets, 5.6),
    "w_onepitcher": (sc_onepitcher, 8.1), "w_twopitchers": (sc_twopitchers, 7.9), "w_three": (sc_three, 8.1), "w_fewer": (sc_fewer, 6.9),
    "w_habit": (sc_habit, 3.1), "w_reset": (sc_reset, 7.6), "w_recap": (sc_recap, 8.7),
}

def still(name, t, out):
    fn, _ = SCENES[name]; bg = ca.make_bg()
    ov = Image.new("RGBA", bg.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov); fn(d, t)
    bg.paste(ov, (0, 0), ov); bg.resize((960, 540), Image.LANCZOS).save(out)

if __name__ == "__main__":
    ca.SCENES = SCENES
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    if len(sys.argv) > 2 and sys.argv[2] == "--stills":
        for n in (sys.argv[3:] or list(SCENES)):
            still(n, SCENES[n][1] * 0.97, f"{out}/{n}.png")
        sys.exit()
    names = sys.argv[2:] or list(SCENES)
    with Pool(min(4, len(names))) as pool:
        for n in pool.imap_unordered(ca.render, [(n, out) for n in names]): print("done", n, flush=True)
