#!/usr/bin/env python3
"""Animated cup diagrams for Coffee Zone explainers (1920x1080, 30 fps, cinematic dark background).

Usage: python3 cup_anims.py <out_dir> [name ...]     # renders <name>.mp4 for each scene (default: all)

Each scene is a function f(t) -> list of draw calls; cups fill layer by layer, labels and brackets fade in.
Timings are seconds from the start of the voice line, so they line up with the words.
Add a scene: write `def scene_x(fr, t)` drawing with the helpers, register it in SCENES with its length.
"""
import os, sys, math, random, subprocess
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = 2                                   # supersampling
W, H, FPS = 1920, 1080, 30
FD = "/usr/share/fonts/opentype/inter/"
AMBER, CREAM, RED, GREEN = (242, 159, 5), (255, 244, 224), (229, 57, 53), (70, 190, 110)
ESP, CREMA, MILK, PMILK, FOAM = (58, 30, 14), (196, 128, 52), (214, 178, 128), (238, 226, 205), (252, 248, 240)
COFFEE, WATER, CHOC, CARAMEL = (84, 46, 22), (120, 160, 190), (66, 32, 18), (200, 130, 40)

_fc = {}
def font(sz, w="ExtraBold"):
    k = (sz, w)
    if k not in _fc: _fc[k] = ImageFont.truetype(FD + f"Inter-{w}.otf", int(sz * S))
    return _fc[k]

def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def ramp(t, a, d=0.6): return ease((t - a) / d)
def mix(c1, c2, k): return tuple(int(a + (b - a) * k) for a, b in zip(c1, c2))
def P(*v): return [int(x * S) for x in v]

# ---------- background ----------
def make_bg():
    bg = Image.new("RGB", (W * S, H * S))
    d = ImageDraw.Draw(bg)
    for y in range(0, H * S, 4):
        k = y / (H * S); d.rectangle([0, y, W * S, y + 4], fill=mix((34, 22, 14), (12, 8, 6), k))
    glow = Image.new("L", (W * S, H * S), 0); g = ImageDraw.Draw(glow)
    g.ellipse(P(360, 120, 1560, 1080), fill=70)
    rnd = random.Random(7)
    for _ in range(14):
        x, y, r = rnd.randint(0, W), rnd.randint(0, H), rnd.randint(20, 70)
        g.ellipse(P(x - r, y - r, x + r, y + r), fill=rnd.randint(18, 40))
    glow = glow.filter(ImageFilter.GaussianBlur(60 * S))
    bg.paste(Image.new("RGB", bg.size, (120, 70, 30)), (0, 0), glow)
    return bg

# ---------- primitives (all coordinates in 1920x1080 space) ----------
def text(d, xy, s, sz, col, w="ExtraBold", anchor="la", a=1.0):
    if a <= 0: return
    d.text(P(*xy), s, font=font(sz, w), fill=col + (int(255 * a),), anchor=anchor)

def title(d, t, s, sub=None, t0=0.0):
    a = ramp(t, t0, 0.5); dx = (1 - a) * -40
    text(d, (110 + dx, 70), s, 62, AMBER, "Black", a=a)
    if sub: text(d, (110 + dx, 150), sub, 34, CREAM, "Medium", a=a)

def label(d, t, t0, xy, s, sub=None, col=(255, 255, 255), anchor="la", sz=44):
    a = ramp(t, t0, 0.4); x, y = xy; dy = (1 - a) * 14
    text(d, (x, y + dy), s, sz, col, anchor=anchor, a=a)
    if sub: text(d, (x, y + dy + sz * 1.25), sub, int(sz * 0.72), CREAM, "Medium", anchor=anchor, a=a)

def leader(d, t, t0, x0, y0, x1, y1, col=CREAM):
    a = ramp(t, t0, 0.4)
    if a <= 0: return
    xe = x0 + (x1 - x0) * a; ye = y0 + (y1 - y0) * a
    d.line(P(x0, y0, xe, ye), fill=col + (220,), width=3 * S)
    d.ellipse(P(x0 - 6, y0 - 6, x0 + 6, y0 + 6), fill=col + (255,))

def bracket(d, t, t0, x, ytop, ybot, side=1, col=AMBER):
    """vertical bracket at x spanning ytop..ybot; side=1 opens to the left (sits right of the cup)."""
    a = ramp(t, t0, 0.45)
    if a <= 0: return
    m = (ytop + ybot) / 2; h = (ybot - ytop) / 2 * a; w = 18 * side
    pts = [(x - w, m - h), (x, m - h), (x, m + h), (x - w, m + h)]
    d.line([tuple(P(*p)) for p in pts], fill=col + (255,), width=5 * S, joint="curve")

def darrow(d, t, t0, x, ytop, ybot, col=AMBER):
    a = ramp(t, t0, 0.5)
    if a <= 0: return
    m = (ytop + ybot) / 2; h = (ybot - ytop) / 2 * a
    d.line(P(x, m - h, x, m + h), fill=col + (255,), width=6 * S)
    for yy, s in ((m - h, 1), (m + h, -1)):
        d.polygon([tuple(P(x, yy)), tuple(P(x - 16, yy + 26 * s)), tuple(P(x + 16, yy + 26 * s))], fill=col + (255,))

def cup(d, t, cx, base, h, tw, bw, layers, appear=0.0, handle=False, glass=True, a_override=None):
    """layers: list of (height_fraction_of_h, colour, kind, fill_start, fill_dur). kind: liquid|foam|crema|cream|drizzle"""
    a = ramp(t, appear, 0.45) if a_override is None else a_override
    if a <= 0: return []
    dy = (1 - a) * 30; base = base + dy
    def wid(y): return bw + (tw - bw) * (base - y) / h
    inset = 9; y = base - inset; tops = []
    for frac, col, kind, fs, fd in layers:
        k = ramp(t, fs, fd) if fd > 0 else (1.0 if t >= fs else 0.0)
        hh = frac * (h - inset) * k
        if hh <= 0.5: tops.append((y, y)); continue
        y1 = y - hh
        if kind == "cream":      # whipped cream dome above the rim
            r = wid(base - h) / 2 - inset
            d.chord(P(cx - r, y - hh * 2, cx + r, y + hh * 0.2), 180, 360, fill=col + (int(255 * a),))
            for i in range(5):
                rr = r * (0.9 - i * 0.15)
                if hh * 2 - i * 10 > 4: d.arc(P(cx - rr, y - hh * 1.8 + i * 10, cx + rr, y + hh * 0.2), 200, 340, fill=(230, 220, 205, int(200 * a)), width=2 * S)
            tops.append((y, y1)); continue
        w0, w1 = wid(y) - 2 * inset, wid(y1) - 2 * inset
        poly = [(cx - w0 / 2, y), (cx + w0 / 2, y), (cx + w1 / 2, y1), (cx - w1 / 2, y1)]
        d.polygon([tuple(P(*p)) for p in poly], fill=col + (int(255 * a),))
        if kind == "foam":
            rnd = random.Random(int(cx * 7 + y))
            for _ in range(int(hh * w0 / 900) + 3):
                bx = cx + rnd.uniform(-w1 / 2 + 8, w1 / 2 - 8); by = rnd.uniform(y1 + 4, y - 4); r = rnd.uniform(2, 5)
                d.ellipse(P(bx - r, by - r, bx + r, by + r), outline=(215, 205, 190, int(160 * a)), width=S)
        if kind == "drizzle":
            for i in range(6):
                xx = cx - w1 / 2 + 15 + i * (w1 - 30) / 5
                d.line(P(xx - 25, y1 - 6, xx + 25, y1 + 10), fill=CARAMEL + (int(255 * a),), width=6 * S)
        tops.append((y, y1)); y = y1
    if glass:
        out = [(cx - bw / 2, base), (cx + bw / 2, base), (cx + tw / 2, base - h), (cx - tw / 2, base - h)]
        d.line([tuple(P(*p)) for p in out[1:] + out[:1]] + [tuple(P(*out[1]))], fill=(255, 255, 255, int(170 * a)), width=5 * S, joint="curve")
        d.line([tuple(P(*p)) for p in [out[3], out[2]]], fill=(255, 255, 255, int(60 * a)), width=3 * S)
        d.line(P(cx - bw / 2 + 18, base - 20, cx - tw / 2 + 22, base - h + 30), fill=(255, 255, 255, int(45 * a)), width=8 * S)
        d.rectangle(P(cx - bw / 2 + 4, base - inset, cx + bw / 2 - 4, base), fill=(255, 255, 255, int(70 * a)))
    else:
        out = [(cx - bw / 2, base), (cx + bw / 2, base), (cx + tw / 2, base - h), (cx - tw / 2, base - h)]
        d.line([tuple(P(*p)) for p in out[1:] + out[:1]] + [tuple(P(*out[1]))], fill=(250, 248, 244, int(255 * a)), width=10 * S, joint="curve")
    if handle:
        hx = cx + (tw + bw) / 4 + 4; hy = base - h * 0.55; r = h * 0.22
        d.arc(P(hx - r * 0.6, hy - r, hx + r * 0.9, hy + r), 270, 90, fill=(250, 248, 244, int(235 * a)), width=12 * S)
    return tops

# ---------- scenes ----------
def sc_ingredients(d, t):
    title(d, t, "3 INGREDIENTS", "almost every café drink is built from these")
    cx, base, h = 900, 900, 560
    tops = cup(d, t, cx, base, h, 380, 290, [(0.24, ESP, "liquid", 4.2, 0.8), (0.016, CREMA, "liquid", 4.9, 0.2),
                                              (0.42, PMILK, "liquid", 5.3, 0.9), (0.24, FOAM, "foam", 6.3, 0.8)])
    if len(tops) == 4:
        for (y0, y1), (nm, st, col) in zip([tops[0], tops[2], tops[3]], [("ESPRESSO", 4.6, ESP), ("STEAMED MILK", 5.7, PMILK), ("MILK FOAM", 6.7, FOAM)]):
            m = (y0 + y1) / 2; xl = cx - 150
            if y0 - y1 > 2:
                leader(d, t, st, xl, m, 560, m)
                label(d, t, st, (540, m - 30), nm, col=(255, 255, 255), anchor="ra", sz=46)
    a2 = 8.0
    cup(d, t, 1330, 900, 260, 210, 170, [(0.45, ESP, "liquid", a2 + .2, .4), (0.45, PMILK, "liquid", a2 + .6, .4), (0.07, FOAM, "foam", a2 + 1, .3)], appear=a2)
    cup(d, t, 1640, 900, 420, 330, 260, [(0.16, ESP, "liquid", a2 + .5, .4), (0.62, PMILK, "liquid", a2 + .9, .5), (0.14, FOAM, "foam", a2 + 1.4, .3)], appear=a2 + .3, handle=True, glass=False)
    label(d, t, 8.2, (1485, 960), "HOW MUCH OF EACH", col=AMBER, anchor="ma", sz=40)
    label(d, t, 9.8, (1485, 1015), "+ THE SIZE OF THE CUP", col=CREAM, anchor="ma", sz=34)

def sc_longblack(d, t):
    title(d, t, "AMERICANO vs LONG BLACK", "same two ingredients, different order")
    # Americano: espresso, then water; crema breaks up
    k = ramp(t, 1.4, 1.2)
    cup(d, t, 620, 860, 420, 340, 250, [(0.12 + 0.62 * k, mix(ESP, COFFEE, k), "liquid", 0.3, 0.8), (0.02 * (1 - k * 0.8), CREMA, "liquid", 1.0, 0.3)],
        handle=True, glass=False)
    label(d, t, 0.2, (620, 900), "AMERICANO", col=(255, 255, 255), anchor="ma", sz=52)
    label(d, t, 0.6, (620, 968), "① espresso   ② hot water", col=CREAM, anchor="ma", sz=32)
    # Long black: water, then espresso on top; crema stays
    k2 = ramp(t, 3.3, 1.2)
    cup(d, t, 1300, 860, 420, 340, 250, [(0.6, mix(WATER, COFFEE, k2), "liquid", 2.0, 1.1), (0.12 * k2, COFFEE, "liquid", 3.3, 0.01), (0.045 * k2, CREMA, "liquid", 3.3, 0.01)],
        appear=1.8, handle=True, glass=False)
    label(d, t, 1.9, (1300, 900), "LONG BLACK", col=(255, 255, 255), anchor="ma", sz=52)
    label(d, t, 2.2, (1300, 968), "① hot water   ② espresso on top", col=CREAM, anchor="ma", sz=32)
    yb = 860 - 9 - (420 - 9) * 0.765
    leader(d, t, 6.6, 1480, yb, 1600, yb - 70, AMBER); label(d, t, 6.6, (1612, yb - 105), "MORE CREMA", col=AMBER, sz=40)
    ya = 860 - 9 - (420 - 9) * 0.75
    leader(d, t, 2.8, 460, ya, 360, ya - 60); label(d, t, 2.8, (350, ya - 94), "crema breaks up", col=CREAM, anchor="ra", sz=34)

def sc_macchiato(d, t):
    title(d, t, "SAME NAME, DIFFERENT CUP", "macchiato = \"marked\"")
    tops = cup(d, t, 560, 860, 190, 220, 160, [(0.62, ESP, "liquid", 0.2, 0.6), (0.06, CREMA, "liquid", 0.7, 0.2), (0.16, FOAM, "foam", 1.1, 0.5)],
               handle=True, glass=False)
    label(d, t, 0.4, (560, 900), "ESPRESSO MACCHIATO", anchor="ma", sz=44)
    label(d, t, 0.8, (560, 960), "espresso + a spoon of foam · tiny cup", col=CREAM, anchor="ma", sz=30)
    k = ramp(t, 6.0, 1.4)
    cup(d, t, 1320, 880, 620, 330, 250, [(0.62, PMILK, "liquid", 3.0, 1.8), (0.13 * k, mix(PMILK, COFFEE, 0.8), "liquid", 6.0, 0.01),
                                         (0.12, FOAM, "foam", 4.9, 0.6), (0.02, CARAMEL, "drizzle", 8.3, 0.4)], appear=2.8)
    label(d, t, 3.0, (1320, 912), "CHAIN-MENU \"MACCHIATO\"", anchor="ma", sz=44)
    label(d, t, 3.4, (1320, 972), "tall · milky · espresso poured on top", col=CREAM, anchor="ma", sz=30)
    ye = 880 - 9 - (620 - 9) * 0.69
    leader(d, t, 6.3, 1490, ye, 1600, ye - 50, AMBER); label(d, t, 6.3, (1610, ye - 84), "ESPRESSO", col=AMBER, sz=36)
    leader(d, t, 8.5, 1490, 880 - 620 + 14, 1600, 880 - 620 - 30, CARAMEL); label(d, t, 8.5, (1610, 880 - 620 - 66), "CARAMEL", col=CARAMEL, sz=36)

def sc_cortado(d, t):
    title(d, t, "CORTADO", "\"cut\" with warm milk")
    cx, base, h = 900, 860, 330
    cup(d, t, cx, base, h, 300, 240, [(0.44, ESP, "liquid", 0.3, 0.6), (0.44, MILK, "liquid", 0.9, 0.7), (0.06, FOAM, "foam", 1.6, 0.4)])
    y_mid = base - 9 - (h - 9) * 0.44
    bracket(d, t, 2.0, cx + 175, y_mid, base - 9, 1); label(d, t, 2.0, (cx + 200, (y_mid + base) / 2 - 26), "1 part espresso", col=CREAM, sz=34)
    bracket(d, t, 2.3, cx + 175, base - 9 - (h - 9) * 0.88, y_mid, 1); label(d, t, 2.3, (cx + 200, y_mid - (h - 9) * 0.22 - 26), "1 part milk", col=CREAM, sz=34)
    label(d, t, 0.4, (cx + 200, base - h - 30), "very little foam", col=AMBER, sz=34)
    darrow(d, t, 2.9, cx - 210, base - h, base)
    label(d, t, 3.1, (cx - 240, base - h / 2 - 50), "≈ 120–150", col=(255, 255, 255), anchor="ra", sz=48)
    label(d, t, 3.1, (cx - 240, base - h / 2 + 10), "ml glass", col=CREAM, anchor="ra", sz=34)
    label(d, t, 3.5, (cx, 920), "≈ 1 : 1", col=AMBER, anchor="ma", sz=64)

def sc_fw_latte(d, t):
    title(d, t, "FLAT WHITE vs LATTE", "same ingredients, different amounts")
    fw = cup(d, t, 620, 860, 330, 330, 240, [(0.30, ESP, "liquid", 0.5, 0.7), (0.58, MILK, "liquid", 1.2, 0.9), (0.05, FOAM, "foam", 2.0, 0.3)], handle=True, glass=False)
    la = cup(d, t, 1300, 860, 470, 360, 260, [(0.18, ESP, "liquid", 0.5, 0.7), (0.66, MILK, "liquid", 1.2, 1.0), (0.11, FOAM, "foam", 2.1, 0.4)], handle=True, glass=False)
    label(d, t, 0.3, (620, 900), "FLAT WHITE", anchor="ma", sz=50); label(d, t, 0.3, (1300, 900), "LATTE", anchor="ma", sz=50)
    if len(la) == 3 and len(fw) == 3:
        bracket(d, t, 3.4, 1110, la[1][1], la[1][0], -1); label(d, t, 3.4, (1080, (la[1][0] + la[1][1]) / 2 - 24), "MORE MILK", col=AMBER, anchor="ra", sz=38)
        leader(d, t, 4.7, 1480, (la[2][0] + la[2][1]) / 2, 1580, (la[2][0] + la[2][1]) / 2 - 40); label(d, t, 4.7, (1590, (la[2][0] + la[2][1]) / 2 - 74), "≈ 1 cm foam", col=AMBER, sz=34)
        leader(d, t, 4.7, 470, (fw[2][0] + fw[2][1]) / 2, 380, (fw[2][0] + fw[2][1]) / 2 - 50); label(d, t, 4.7, (370, (fw[2][0] + fw[2][1]) / 2 - 84), "thin microfoam", col=AMBER, anchor="ra", sz=34)
    label(d, t, 6.2, (620, 966), "stronger coffee taste", col=CREAM, anchor="ma", sz=32)
    label(d, t, 6.2, (1300, 966), "softer, milkier", col=CREAM, anchor="ma", sz=32)

def sc_cappuccino(d, t):
    title(d, t, "CAPPUCCINO", "a thick, airy cap of foam")
    tr = cup(d, t, 620, 860, 360, 340, 240, [(0.31, ESP, "liquid", 2.4, 0.6), (0.31, MILK, "liquid", 3.5, 0.7), (0.31, FOAM, "foam", 4.9, 0.8)], handle=True, glass=False)
    label(d, t, 0.3, (620, 900), "TRADITIONAL", anchor="ma", sz=48)
    for (y0, y1), st, nm in zip(tr, (2.6, 3.7, 5.1), ("⅓ espresso", "⅓ milk", "⅓ foam")):
        if y0 - y1 > 2: label(d, t, st, (620, (y0 + y1) / 2 - 22), nm, col=(255, 255, 255) if nm != "⅓ foam" else (60, 40, 25), anchor="ma", sz=34)
    td = cup(d, t, 1300, 860, 360, 340, 240, [(0.22, ESP, "liquid", 6.6, 0.5), (0.48, MILK, "liquid", 7.1, 0.8), (0.24, FOAM, "foam", 8.0, 0.6)], appear=6.3, handle=True, glass=False)
    label(d, t, 6.3, (1300, 900), "TODAY", anchor="ma", sz=48)
    label(d, t, 7.0, (1300, 960), "a bit more milk", col=CREAM, anchor="ma", sz=32)
    if len(td) == 3:
        bracket(d, t, 11.0, 1495, td[2][1], td[2][0], 1); label(d, t, 11.0, (1520, (td[2][0] + td[2][1]) / 2 - 24), "≈ 1–2 cm foam", col=AMBER, sz=38)

LINEUP = [  # name, h, tw, bw, layers(frac,col,kind), handle, glass
    ("ESPRESSO", 120, 150, 110, [(0.6, ESP, "liquid"), (0.08, CREMA, "liquid")], True, False),
    ("MACCHIATO", 130, 160, 115, [(0.55, ESP, "liquid"), (0.06, CREMA, "liquid"), (0.16, FOAM, "foam")], True, False),
    ("CORTADO", 190, 175, 140, [(0.44, ESP, "liquid"), (0.44, MILK, "liquid"), (0.06, FOAM, "foam")], False, True),
    ("FLAT WHITE", 240, 225, 165, [(0.3, ESP, "liquid"), (0.58, MILK, "liquid"), (0.05, FOAM, "foam")], True, False),
    ("CAPPUCCINO", 260, 235, 170, [(0.22, ESP, "liquid"), (0.46, MILK, "liquid"), (0.25, FOAM, "foam")], True, False),
    ("AMERICANO", 300, 225, 170, [(0.82, COFFEE, "liquid"), (0.02, CREMA, "liquid")], True, False),
    ("LATTE", 340, 255, 185, [(0.18, ESP, "liquid"), (0.66, MILK, "liquid"), (0.11, FOAM, "foam")], True, False),
    ("MOCHA", 340, 250, 185, [(0.1, CHOC, "liquid"), (0.16, ESP, "liquid"), (0.56, mix(MILK, CHOC, .25), "liquid"), (0.12, FOAM, "cream")], False, True),
]

def sc_lineup(d, t):
    title(d, t, "THE WHOLE FAMILY", "from small and strong to big and milky")
    for i, (nm, h, tw, bw, lay, hd, gl) in enumerate(LINEUP):
        cx = 150 + i * 232; ap = 0.15 + i * 0.42
        cup(d, t, cx, 830, h, tw * 0.85, bw * 0.85, [(f, c, k, ap + 0.15 + j * 0.15, 0.25) for j, (f, c, k) in enumerate(lay)], appear=ap, handle=hd, glass=gl)
        label(d, t, ap + 0.2, (cx, 870), nm, anchor="ma", sz=30)
    a = ramp(t, 3.8, 0.8)
    if a > 0:
        d.line(P(150, 960, 150 + 1620 * a, 960), fill=AMBER + (230,), width=5 * S)
        label(d, t, 3.8, (150, 975), "SMALLER", col=CREAM, sz=28); label(d, t, 4.4, (1770, 975), "BIGGER", col=CREAM, anchor="ra", sz=28)

def sc_trick(d, t):
    title(d, t, "THE 2-QUESTION TRICK")
    cx, base, h = 820, 880, 500
    tops = cup(d, t, cx, base, h, 380, 270, [(0.2, ESP, "liquid", 0.5, 0.5), (0.58, MILK, "liquid", 0.9, 0.8), (0.16, FOAM, "foam", 1.6, 0.5)], appear=0.3, handle=True, glass=False)
    darrow(d, t, 4.6, cx - 260, base - h, base)
    label(d, t, 4.6, (cx - 300, base - h / 2 - 70), "① HOW BIG", col=AMBER, anchor="ra", sz=52)
    label(d, t, 4.8, (cx - 300, base - h / 2 - 4), "IS THE CUP?", col=AMBER, anchor="ra", sz=52)
    label(d, t, 7.0, (cx - 300, base - h / 2 + 70), "→ how much milk", col=CREAM, anchor="ra", sz=36)
    if len(tops) == 3:
        y0, y1 = tops[2]
        bracket(d, t, 8.4, cx + 235, y1, y0, 1)
        label(d, t, 8.4, (cx + 270, y1 - 40), "② HOW THICK", col=AMBER, sz=52)
        label(d, t, 8.6, (cx + 270, y1 + 26), "IS THE FOAM?", col=AMBER, sz=52)
        label(d, t, 10.9, (cx + 270, y1 + 100), "→ which drink", col=CREAM, sz=36)

CHEAT = [  # top line, bottom line, answer, h, tw, bw, layers, handle, glass, t
    ("SMALL", "NO MILK", "espresso / macchiato", 130, 160, 115, [(0.6, ESP, "liquid"), (0.08, CREMA, "liquid")], True, False, 0.2),
    ("SMALL GLASS", "LITTLE FOAM", "cortado", 200, 180, 145, [(0.44, ESP, "liquid"), (0.44, MILK, "liquid"), (0.06, FOAM, "foam")], False, True, 3.5),
    ("MEDIUM", "THIN FOAM", "flat white", 250, 230, 170, [(0.3, ESP, "liquid"), (0.58, MILK, "liquid"), (0.05, FOAM, "foam")], True, False, 6.5),
    ("MEDIUM", "THICK FOAM", "cappuccino", 260, 235, 170, [(0.22, ESP, "liquid"), (0.46, MILK, "liquid"), (0.25, FOAM, "foam")], True, False, 9.3),
    ("BIG", "THIN FOAM", "latte", 340, 255, 185, [(0.18, ESP, "liquid"), (0.66, MILK, "liquid"), (0.11, FOAM, "foam")], True, False, 12.3),
]

def sc_cheat(d, t):
    title(d, t, "CUP SIZE + FOAM = YOUR DRINK")
    for i, (l1, l2, ans, h, tw, bw, lay, hd, gl, ap) in enumerate(CHEAT):
        cx = 260 + i * 350
        cup(d, t, cx, 700, h, tw, bw, [(f, c, k, ap + 0.2 + j * 0.15, 0.3) for j, (f, c, k) in enumerate(lay)], appear=ap, handle=hd, glass=gl)
        label(d, t, ap + 0.2, (cx, 740), l1, anchor="ma", sz=34); label(d, t, ap + 0.3, (cx, 786), l2, anchor="ma", sz=34)
        label(d, t, ap + 0.9, (cx, 860), "↓", col=AMBER, anchor="ma", sz=40)
        label(d, t, ap + 1.0, (cx, 920), ans, col=AMBER, anchor="ma", sz=36)

SCENES = {"a_ingredients": (sc_ingredients, 13.0), "a_longblack": (sc_longblack, 11.0), "a_macchiato": (sc_macchiato, 15.0),
          "a_cortado": (sc_cortado, 7.0), "a_fw_latte": (sc_fw_latte, 10.0), "a_cappuccino": (sc_cappuccino, 15.5),
          "a_lineup": (sc_lineup, 7.0), "a_trick": (sc_trick, 13.5), "a_cheat": (sc_cheat, 17.5)}

BG = None
def render(args):
    name, out = args; fn, dur = SCENES[name]
    global BG
    if BG is None: BG = make_bg()
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", f"{out}/{name}.mp4"], stdin=subprocess.PIPE)
    for i in range(int(dur * FPS)):
        t = i / FPS
        ov = Image.new("RGBA", BG.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        fn(d, t)
        fr = BG.copy(); fr.paste(ov, (0, 0), ov)
        z = 1 + 0.03 * t / dur                       # slow push-in
        cw, ch = int(W * S / z), int(H * S / z)
        fr = fr.crop(((W * S - cw) // 2, (H * S - ch) // 2, (W * S + cw) // 2, (H * S + ch) // 2)).resize((W, H), Image.BILINEAR)
        if t < 0.3: fr = Image.blend(Image.new("RGB", (W, H)), fr, t / 0.3)
        p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait(); return name

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    names = sys.argv[2:] or list(SCENES)
    with Pool(min(4, len(names))) as pool:
        for n in pool.imap_unordered(render, [(n, out) for n in names]): print("done", n, flush=True)
