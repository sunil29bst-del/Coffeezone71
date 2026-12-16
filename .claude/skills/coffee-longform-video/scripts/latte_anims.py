#!/usr/bin/env python3
"""Animated latte-art diagrams for Coffee Zone (Barista Academy Ep. 4: your first heart). Same look as cup_anims.py.

Usage: python3 latte_anims.py <out_dir> [name ...]

Side views: a tilted steel pitcher pouring into a cup (HIGH / LOW / LIFT), with a top-down inset of the surface.
Top-down: a cup whose white shape morphs from a growing circle into a heart; bad results for the mistakes.
Scene lengths are set per voice line in SCENES (seconds).
"""
import math, os, random, sys
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cup_anims as ca
from cup_anims import P, ramp, ease, mix, text, title, label, leader, bracket, darrow, AMBER, CREAM, RED, GREEN
import milk_anims as ma

S = ca.S
CREMA_D, CREMA_L, WHITE = (120, 66, 28), (178, 112, 58), (250, 246, 238)
STEELC = (196, 202, 210)

def layer():
    im = Image.new("RGBA", (ca.W * S, ca.H * S), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)

def paste_rot(d, im, angle, pivot, dest):
    """rotate layer `im` by angle (deg, counter-clockwise) around pivot (1920-space), move pivot to dest, composite onto d"""
    r = im.rotate(angle, resample=Image.BICUBIC, center=(pivot[0] * S, pivot[1] * S),
                  translate=((dest[0] - pivot[0]) * S, (dest[1] - pivot[1]) * S))
    d._image.alpha_composite(r)

# ---------------- top-down cup ----------------
def heart_pts(cx, cy, size, k, n=160, rot=0.0, sx=1.0):
    """k=0 circle, k=1 heart (point down)."""
    pts = []
    r0 = size
    for i in range(n):
        t = 2 * math.pi * i / n
        hx = 16 * math.sin(t) ** 3; hy = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        hx, hy = hx * size / 16.5, (hy - 2.5) * size / 16.5
        cxp, cyp = r0 * math.sin(t) * 0.92, -r0 * math.cos(t) * 0.92
        x = cxp + (hx - cxp) * k; y = cyp + (hy - cyp) * k
        x *= sx
        xr = x * math.cos(rot) - y * math.sin(rot); yr = x * math.sin(rot) + y * math.cos(rot)
        pts.append((cx + xr, cy + yr))
    return pts

def topcup(d, t, cx, cy, R, appear=0.0, a=None):
    a = ramp(t, appear, 0.45) if a is None else a
    if a <= 0: return 0
    hx = cx + R + 40
    d.ellipse(P(hx - 44, cy - 34, hx + 44, cy + 34), outline=(245, 243, 238, int(255 * a)), width=16 * S)
    d.ellipse(P(cx - R - 22, cy - R - 22, cx + R + 22, cy + R + 22), fill=(246, 244, 239, int(255 * a)))
    for i in range(10):
        rr = R - i * R / 10
        d.ellipse(P(cx - rr, cy - rr, cx + rr, cy + rr), fill=mix(CREMA_D, CREMA_L, i / 9) + (int(255 * a),))
    return a

def white(d, pts, a, fade=0.0):
    """white foam shape; fade 0..1 sinks it into the crema colour"""
    if a <= 0: return
    d.polygon([tuple(P(*p)) for p in pts], fill=mix(WHITE, (170, 112, 64), fade) + (int(255 * a),))

def blob_pts(cx, cy, r, seed=4, n=90, wob=0.12):
    rnd = random.Random(seed); ph = [rnd.uniform(0, 6.28) for _ in range(4)]
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        rr = r * (1 + wob * (math.sin(3 * t + ph[0]) * 0.6 + math.sin(5 * t + ph[1]) * 0.4))
        pts.append((cx + rr * math.cos(t), cy + rr * math.sin(t)))
    return pts

def stream_top(d, a, x, y, w=10):
    if a <= 0: return
    d.ellipse(P(x - w, y - w, x + w, y + w), fill=(255, 255, 255, int(200 * a)))

# ---------------- side view ----------------
def rot(p, c, ang):
    """rotate point p around c by ang degrees (positive = clockwise on screen)"""
    a = math.radians(ang); x, y = p[0] - c[0], p[1] - c[1]
    return (c[0] + x * math.cos(a) - y * math.sin(a), c[1] + x * math.sin(a) + y * math.cos(a))

def clip_below(poly, level):
    """part of polygon with y >= level (liquid stays level whatever the cup does)"""
    out = []
    for i in range(len(poly)):
        p, q = poly[i], poly[(i + 1) % len(poly)]
        pin, qin = p[1] >= level, q[1] >= level
        if pin: out.append(p)
        if pin != qin:
            k = (level - p[1]) / (q[1] - p[1]); out.append((p[0] + (q[0] - p[0]) * k, level))
    return out

def sidecup(d, t, cx, base, fill, white_w=0.0, a=1.0, swirl=False, tilt=0.0, land=None):
    """bowl-shaped cup in cross-section, tilted `tilt` deg clockwise (towards a pitcher on the right) about its base.
    fill 0..1 sets the (always horizontal) liquid level; white_w = width of white foam floating at the landing point.
    returns (level_y, x_left, x_right) of the liquid surface"""
    h, tw, bw = 290, 530, 290
    def wid(y): return bw + (tw - bw) * ((base - y) / h) ** 0.8
    ins = 10; ys = [base - h * i / 24 for i in range(25)]
    inner = [(cx - wid(y) / 2 + ins, y) for y in ys[::-1]] + [(cx - bw / 2 + ins, base - ins), (cx + bw / 2 - ins, base - ins)] + [(cx + wid(y) / 2 - ins, y) for y in ys]
    piv = (cx, base)
    inner = [rot(p, piv, tilt) for p in inner]
    ymax = max(p[1] for p in inner); rim = min(inner[0][1], inner[-1][1])
    level = ymax - (ymax - rim - 8) * fill
    liq = clip_below(inner, level) if fill > 0.01 else []
    xl = xr = cx
    if len(liq) > 2:
        d.polygon([tuple(P(*p)) for p in liq], fill=(150, 98, 55, int(255 * a)))
        xs = [p[0] for p in liq if abs(p[1] - level) < 0.5]; xl, xr = min(xs), max(xs)
        d.line(P(xl, level, xr, level), fill=CREMA_L + (int(255 * a),), width=10 * S)
        if swirl:
            for k in range(3):
                st = (t * 220 + k * 120) % 360
                d.arc(P(cx - 80, level + 18, cx + 80, ymax - 8), st, st + 60, fill=(235, 215, 190, int(200 * a)), width=5 * S)
        if white_w > 1:
            lx = (xl + xr) / 2 if land is None else land
            w = min(white_w, xr - xl - 16); x0 = max(xl + 8, lx - w / 2); x1 = min(xr - 8, x0 + w)
            d.rounded_rectangle(P(x0, level - 7, x1, level + 9), radius=7 * S, fill=WHITE + (int(255 * a),))
    outer = [(cx - wid(y) / 2, y) for y in ys[::-1]] + [(cx - bw / 2, base), (cx + bw / 2, base)] + [(cx + wid(y) / 2, y) for y in ys]
    outer = [rot(p, piv, tilt) for p in outer]
    d.line([tuple(P(*p)) for p in outer], fill=(250, 248, 244, int(255 * a)), width=12 * S, joint="curve")
    return level, xl, xr

def pitcher_layer():
    im, dl = layer()
    cx, base, h, bw, tw = 760, 820, 360, 245, 205
    top = base - h
    dl.polygon([tuple(P(*p)) for p in [(cx - tw / 2 - 38, top - 6), (cx - tw / 2, top + 40), (cx - bw / 2, base), (cx + bw / 2, base), (cx + tw / 2, top)]],
               fill=(88, 93, 101, 255))
    ma.pitcher(dl, 99, cx, base, h, bw, tw, 0.0, 0.0, a_override=1.0)
    lip = (cx - tw / 2 - 38, base - h - 6)
    return im, lip

_PL = None
def pour(d, t, lip_xy, surf_y, width, a=1.0, angle=58):
    """steel pitcher tipped `angle` deg with its spout lip at lip_xy; a stream of `width` px falls to surf_y"""
    global _PL
    if _PL is None: _PL = pitcher_layer()
    im, lip = _PL
    if a < 1:
        im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
    paste_rot(d, im, angle, lip, lip_xy)
    if width > 0 and a > 0 and surf_y > lip_xy[1]:
        x0, y0 = lip_xy
        d.line(P(x0 - 2, y0 + 2, x0 - 6, surf_y), fill=WHITE + (int(240 * a),), width=max(2, int(width * S)))

def height_marker(d, t, t0, x, y_top, y_bot, txt, col):
    a = ramp(t, t0, 0.4)
    if a <= 0 or y_bot - y_top < 20: return
    d.line(P(x, y_top, x, y_bot), fill=col + (int(255 * a),), width=4 * S)
    for y in (y_top, y_bot): d.line(P(x - 18, y, x + 18, y), fill=col + (int(255 * a),), width=4 * S)
    text(d, (x - 30, (y_top + y_bot) / 2), txt, 38, col, anchor="rm", a=a)

def inset(d, t, cx, cy, R, mode, k=0.0, size=0.0, a=1.0, dx=0.0):
    a = topcup(d, t, cx, cy, R, a=a)
    if mode == "brown":
        for i in range(5):
            rr = 14 + 9 * i
            d.ellipse(P(cx - rr, cy - rr, cx + rr, cy + rr), outline=(205, 150, 95, int(110 * a)), width=2 * S)
    elif mode == "heart" and size > 1:
        white(d, heart_pts(cx + dx, cy, size, k), a)

def plume(d, t, a, x, level, depth=120):
    """milk diving under the crema (seen through the cup wall)"""
    if a <= 0: return
    for i in range(6):
        ph = (t * 0.9 + i / 6) % 1.0
        y = level + 14 + ph * depth; r = 10 + ph * 26
        d.ellipse(P(x - r, y - r * 0.6, x + r, y + r * 0.6), fill=(232, 214, 190, int(150 * a * (1 - ph))))

# ---------------- scenes ----------------
def sc_hook(d, t):
    a1 = topcup(d, t, 560, 560, 250, 0.2)
    if t > 0.8: white(d, blob_pts(560, 570, 200 * ease((t - 0.8) / 1.6) + 1, seed=7, wob=0.14), a1)
    a2 = topcup(d, t, 1360, 560, 250, 0.5)
    g = ease((t - 0.9) / 1.7); k = ease((t - 3.0) / 1.2)
    if t > 0.9: white(d, heart_pts(1360, 560, 40 + 130 * g, k), a2)
    label(d, t, 2.2, (560, 860), "WHITE BLOB", col=RED, anchor="ma", sz=60)
    label(d, t, 4.1, (1360, 860), "HEART", col=GREEN, anchor="ma", sz=60)

def sc_physics(d, t):
    title(d, t, "THE IDEA BEHIND ALL LATTE ART")
    # left: high pour dives under
    a = ramp(t, 0.2, 0.5)
    lv, xl, xr = sidecup(d, t, 500, 960, 0.6, 0, a, swirl=t > 2.0)
    pour(d, t, (528, 330), lv, 6 * ramp(t, 1.0, 0.3), a=a)
    plume(d, t, ramp(t, 1.4, 0.5), 522, lv)
    label(d, t, 0.6, (250, 250), "HIGH", col=AMBER, anchor="ma", sz=60)
    label(d, t, 2.6, (500, 985), "milk dives under", anchor="ma", sz=38)
    label(d, t, 3.4, (500, 1030), "the top stays brown", col=CREMA_L, anchor="ma", sz=36)
    # right: low pour floats
    a2 = ramp(t, 5.6, 0.5)
    lv2, xl2, xr2 = sidecup(d, t, 1360, 960, 0.6, 30 + 230 * ease((t - 6.6) / 4.0), a2, land=1370)
    pour(d, t, (1384, lv2 - 26), lv2, 11 * ramp(t, 6.0, 0.3), a=a2)
    label(d, t, 5.8, (1700, 250), "LOW", col=AMBER, anchor="ma", sz=60)
    label(d, t, 7.6, (1360, 985), "the foam floats on top", anchor="ma", sz=38)
    label(d, t, 8.6, (1360, 1030), "you see white", col=WHITE, anchor="ma", sz=36)
    a3 = ramp(t, 11.6, 0.4)
    if a3 > 0:
        d.rounded_rectangle(P(610, 420, 1310, 580), radius=24 * S, fill=(20, 12, 8, int(225 * a3)), outline=AMBER + (int(255 * a3),), width=4 * S)
    label(d, t, 11.7, (960, 440), "HIGH HIDES THE MILK", col=AMBER, anchor="ma", sz=50)
    label(d, t, 13.0, (960, 505), "LOW SHOWS IT", col=WHITE, anchor="ma", sz=50)

def sc_cup(d, t):
    title(d, t, "STEP 1 · THE CUP", "for your first hearts")
    topcup(d, t, 620, 560, 250, 0.3)
    label(d, t, 0.8, (620, 860), "WIDE, ROUND CUP", col=GREEN, anchor="ma", sz=52)
    label(d, t, 0.9, (620, 925), "≈ 240–300 ml", anchor="ma", sz=38)
    label(d, t, 1.6, (620, 975), "more room to draw", col=CREAM, anchor="ma", sz=36)
    topcup(d, t, 1400, 560, 125, 4.4)
    label(d, t, 4.7, (1400, 860), "TALL, NARROW MUG", col=RED, anchor="ma", sz=48)
    label(d, t, 5.6, (1400, 925), "small, deep surface = harder", anchor="ma", sz=36)

def sc_tilt(d, t):
    title(d, t, "HOLD & TILT", "pitcher in your strong hand · cup in the other")
    ang = 40 * ease((t - 0.5) / 1.6)
    lv, xl, xr = sidecup(d, t, 680, 960, 0.28, 0, 1.0, tilt=ang)
    a = ramp(t, 2.2, 0.4)
    if a > 0:
        d.arc(P(580, 780, 820, 1020), 270, 270 + 40, fill=AMBER + (int(255 * a),), width=6 * S)
        d.line(P(700, 900, 700, 640), fill=AMBER + (int(120 * a),), width=3 * S)
        text(d, (400, 560), "≈ 45°", 64, AMBER, a=a)
    label(d, t, 3.2, (1220, 300), "the espresso pools", sz=42)
    label(d, t, 3.6, (1220, 355), "near the edge", sz=42)
    pour(d, t, (xr - 30, lv - 120 + 70 * ease((t - 6.0) / 1.5)), 0, 0, a=ramp(t, 5.6, 0.5))
    label(d, t, 6.4, (1220, 450), "surface closer to the spout", col=AMBER, sz=38)
    label(d, t, 7.0, (1220, 502), "= easier next steps", col=CREAM, sz=34)

def sc_high(d, t):
    title(d, t, "STEP 3 · HIGH", "build the canvas")
    tilt = 40 - 6 * ease(t / 6)
    lv, xl, xr = sidecup(d, t, 680, 960, 0.22 + 0.12 * ease(t / 6), 0, 1.0, swirl=t > 1.2, tilt=tilt)
    lx = (xl + xr) / 2 + 20; lip = (lx + 6, lv - 170)
    pour(d, t, lip, lv, 5 * ramp(t, 0.4, 0.3))
    plume(d, t, ramp(t, 0.8, 0.4), lx, lv, 80)
    height_marker(d, t, 1.0, lx - 300, lip[1], lv, "a few cm", AMBER)
    label(d, t, 2.0, (1540, 800), "thin, steady stream", anchor="ma", sz=36)
    label(d, t, 2.8, (1540, 850), "into the centre", col=CREAM, anchor="ma", sz=34)
    inset(d, t, 1540, 520, 170, "brown")
    label(d, t, 3.4, (1540, 740), "surface stays brown", col=CREMA_L, anchor="ma", sz=36)

def sc_level(d, t):
    title(d, t, "HIGH… UNTIL HALF FULL", "then slowly bring the cup back towards level")
    tilt = 34 - 26 * ease((t - 3.0) / 5.0)
    lv, xl, xr = sidecup(d, t, 680, 960, 0.34 + 0.18 * ease(t / 6), 0, 1.0, swirl=True, tilt=tilt)
    lx = (xl + xr) / 2 + 20; lip = (lx + 6, lv - 160)
    pour(d, t, lip, lv, 5)
    label(d, t, 0.8, (1360, 380), "≈ HALF FULL", col=AMBER, sz=50)
    label(d, t, 3.2, (1360, 460), "level the cup slowly", sz=42)
    a = ramp(t, 7.2, 0.4)
    if a > 0: d.rounded_rectangle(P(1330, 600, 1880, 780), radius=20 * S, outline=RED + (int(255 * a),), width=4 * S, fill=(30, 10, 8, int(200 * a)))
    label(d, t, 7.3, (1360, 620), "LEVEL TOO EARLY?", col=RED, sz=44)
    label(d, t, 8.2, (1360, 680), "the surface rises fast", sz=38)
    label(d, t, 8.8, (1360, 726), "→ no room to draw", sz=38)

def sc_low(d, t):
    title(d, t, "STEP 4 · LOW", "spout almost touching · pour a little faster")
    tilt = 10 - 4 * ease(t / 5)
    drop = 1 - ease((t - 0.3) / 1.5)
    lv, xl, xr = sidecup(d, t, 680, 960, 0.55 + 0.08 * ease(t / 5), 40 + 180 * ease((t - 1.8) / 3.2), 1.0, tilt=tilt, land=(xl0 := 712))
    lip = (xl0 + 10, lv - 24 - 140 * drop)
    pour(d, t, lip, lv, 6 + 6 * (1 - drop))
    height_marker(d, t, 1.8, 480, lip[1], lv, "almost touching", AMBER)
    inset(d, t, 1540, 520, 170, "heart", 0, 20 + 70 * ease((t - 1.8) / 3.2))
    label(d, t, 2.0, (1540, 740), "a white circle appears", anchor="ma", sz=36)

def sc_circle(d, t):
    title(d, t, "LET THE CIRCLE GROW", "same spot · pitcher still")
    a = topcup(d, t, 820, 590, 320, 0.0)
    size = 70 + 150 * ease(t / 9.0)
    white(d, heart_pts(820, 590, size, 0), a)
    stream_top(d, a, 820, 590 - size * 0.35, 12)
    label(d, t, 4.2, (1300, 430), "like a puddle spreading:", sz=44)
    label(d, t, 5.6, (1300, 500), "don't push it,", sz=44)
    label(d, t, 6.8, (1300, 570), "just feed it", col=AMBER, sz=48)

def sc_drift(d, t):
    title(d, t, "DON'T CHASE IT", "let the cup level out under it")
    a = topcup(d, t, 820, 590, 320, 0.0)
    off = 80 * ease((t - 4.6) / 1.4) - 80 * ease((t - 7.4) / 2.0)
    white(d, heart_pts(820 + off, 590, 220, 0), a)
    stream_top(d, a, 820 + off * 0.2, 590 - 80, 12)
    label(d, t, 4.8, (1300, 430), "drifting to one side?", col=RED, sz=44)
    label(d, t, 7.2, (1300, 510), "tiny moves", col=GREEN, sz=46)
    label(d, t, 7.6, (1300, 570), "back to the centre", col=GREEN, sz=46)
    label(d, t, 8.4, (1300, 640), "not big ones", col=CREAM, sz=38)

def sc_lift(d, t):
    title(d, t, "STEP 5 · LIFT", "the cut-through")
    up = ease((t - 2.6) / 1.0); fwd = ease((t - 6.6) / 3.0)
    lv, xl, xr = sidecup(d, t, 680, 960, 0.72 + 0.16 * ease(t / 10), 240, 1.0)
    lip = (xr - 30 - (xr - xl - 60) * fwd, lv - 24 - 70 * up)
    pour(d, t, lip, lv, 10 - 6 * up)
    height_marker(d, t, 3.0, 430, lip[1], lv, "a little higher", AMBER)
    if fwd > 0.02:
        aa = ramp(t, 6.6, 0.3)
        d.line(P(xr - 30, lv - 50, lip[0], lv - 50), fill=AMBER + (int(255 * aa),), width=5 * S)
        d.polygon([tuple(P(*p)) for p in [(lip[0] - 4, lv - 50), (lip[0] + 18, lv - 62), (lip[0] + 18, lv - 38)]], fill=AMBER + (int(255 * aa),))
    k = fwd
    inset(d, t, 1540, 520, 170, "heart", k, 110)
    if 0.02 < k < 0.98:
        d.line(P(1540, 520 - 120, 1540, 520 - 120 + 240 * k), fill=WHITE + (230,), width=5 * S)
    label(d, t, 3.2, (1540, 740), "thin stream", anchor="ma", sz=36)
    label(d, t, 6.8, (1540, 790), "straight through to the far edge", col=CREAM, anchor="ma", sz=34)

def sc_cut(d, t):
    title(d, t, "THE THIN STREAM MAKES THE POINT")
    a = topcup(d, t, 960, 590, 320, 0.0)
    k = ease((t - 0.3) / 2.2)
    white(d, heart_pts(960, 590, 215, k), a)
    if k < 0.98: d.line(P(960, 370, 960, 370 + 440 * k), fill=WHITE + (220,), width=6 * S)
    label(d, t, 2.8, (960, 950), "YOUR FIRST HEART", col=GREEN, anchor="ma", sz=60)

def mistake(d, t, n, ttl, cause, fix, draw, t_cause, t_fix):
    title(d, t, f"MISTAKE {n}", ttl)
    a = topcup(d, t, 620, 590, 300, 0.0)
    draw(d, t, a)
    aa = ramp(t, 0.6, 0.4)
    if aa > 0:
        d.line(P(810, 300, 900, 390), fill=RED + (int(255 * aa),), width=14 * S)
        d.line(P(810, 390, 900, 300), fill=RED + (int(255 * aa),), width=14 * S)
    label(d, t, t_cause, (1110, 430), "WHY", col=RED, sz=40)
    label(d, t, t_cause + 0.2, (1110, 485), cause, sz=44)
    label(d, t, t_fix[0], (1110, 620), "FIX", col=GREEN, sz=40)
    for i, line in enumerate(fix):
        label(d, t, t_fix[i], (1110, 675 + i * 58), line, sz=42)

def m1(d, t):
    def dr(d, t, a):
        for i in range(6):
            rr = 18 + 9 * i
            d.ellipse(P(620 - rr, 590 - rr, 620 + rr, 590 + rr), outline=(200, 150, 100, int(110 * a)), width=2 * S)
    mistake(d, t, 1, "no white ever appears", "you stayed too high", ["get the spout closer,", "almost touching"], dr, 5.4, [7.4, 8.0])

def m2(d, t):
    def dr(d, t, a): white(d, blob_pts(620, 600, 40 + 225 * ease((t - 0.4) / 1.8), seed=3, wob=0.08), a)
    mistake(d, t, 2, "a big white blob", "low too early (before half full)", ["stay \"high\" longer:", "your circle needs a canvas"], dr, 4.0, [7.4, 8.2])

def m3(d, t):
    def dr(d, t, a): white(d, heart_pts(675, 565, 175, 1.0, rot=0.5, sx=0.78), a)
    mistake(d, t, 3, "a lopsided heart", "pitcher drifted or cup moved", ["keep both steady,", "pour into the centre"], dr, 2.2, [4.6, 5.2])

def m4(d, t):
    def dr(d, t, a):
        white(d, heart_pts(620, 580, 195, 0.22), a)
        at = ramp(t, 11.8, 0.6)
        d.line(P(620, 790, 620, 790 + 100 * max(at, 0.01)), fill=WHITE + (int(230 * a),), width=7 * S)
    mistake(d, t, 4, "no point (and a tail)", "cut-through too low or too slow", ["lift a little, thin stream,", "straight through in one go,", "lift away at the edge"], dr, 4.5, [7.0, 8.4, 11.8])

def m5(d, t):
    def dr(d, t, a):
        white(d, heart_pts(620, 590, 205, 1.0), a, fade=0.75 * ease((t - 0.6) / 3.0))
    mistake(d, t, 5, "the white sinks or fades", "milk too thin, or it sat and separated", ["silky milk (Episode 3),", "pour right after you swirl"], dr, 2.6, [6.6, 7.4])

SCENES = {"l_hook": (sc_hook, 6.4), "l_physics": (sc_physics, 16.8), "l_cup": (sc_cup, 10.4), "l_tilt": (sc_tilt, 11.4),
          "l_high": (sc_high, 6.0), "l_level": (sc_level, 12.8), "l_low": (sc_low, 5.4), "l_circle": (sc_circle, 10.2),
          "l_drift": (sc_drift, 10.8), "l_lift": (sc_lift, 11.6), "l_cut": (sc_cut, 5.4),
          "l_m1": (m1, 11.5), "l_m2": (m2, 13.3), "l_m3": (m3, 8.9), "l_m4": (m4, 18.0), "l_m5": (m5, 12.3)}

def still(name, t, out):
    """one frame for checking a layout"""
    fn, _ = SCENES[name]; bg = ca.make_bg()
    ov = Image.new("RGBA", bg.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov); fn(d, t)
    bg.paste(ov, (0, 0), ov); bg.resize((960, 540), Image.LANCZOS).save(out)

if __name__ == "__main__":
    ca.SCENES = SCENES
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    if len(sys.argv) > 2 and sys.argv[2] == "--stills":
        for n, (fn, dur) in SCENES.items():
            for i, f in enumerate((0.45, 0.97)): still(n, dur * f, f"{out}/{n}_{i}.png")
        sys.exit()
    names = sys.argv[2:] or list(SCENES)
    with Pool(min(4, len(names))) as pool:
        for n in pool.imap_unordered(ca.render, [(n, out) for n in names]): print("done", n, flush=True)
