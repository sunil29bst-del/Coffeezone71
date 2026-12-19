#!/usr/bin/env python3
"""Animated explainers for Coffee Zone · Barista Academy Ep. 7: sour vs bitter espresso (extraction, taste, fixes, channeling).
Same look as cup_anims.py; builds on interview_anims.py (tips, chip, heading, compare, wrap).

Usage: python3 extraction_anims.py <out_dir> [name ...]   |   python3 extraction_anims.py <out_dir> --stills [name ...]

New pieces: shot() espresso cup + stream (fast/pale or slow/dark), dial() UNDER · BALANCED · OVER gauge with a needle,
grounds() particle bed with water flow speed, puck() side view with an optional channel, teacup() with a tea bag,
timeline() flavours coming out in order (acids → sweetness → bitterness), card() taste card with an icon.
"""
import math, os, random, sys
from multiprocessing import Pool
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cup_anims as ca
from cup_anims import P, ramp, ease, mix, text, AMBER, CREAM, RED, GREEN, ESP, CREMA
from workflow_anims import check, cross
from interview_anims import CARD, INK, CX, wrap, heading, chip, tips

S = ca.S
SOUR = (236, 205, 60); BITTER = (150, 70, 45); BAL = GREEN; WATER = (110, 170, 230)
PALE_ESP, PALE_CREMA = (120, 78, 40), (226, 190, 120)
DARK_ESP, DARK_CREMA = (34, 18, 10), (92, 52, 26)

# ---------------- pieces ----------------
def espresso_cup(d, x, base, a, esp=ESP, crema=CREMA, level=1.0, sc=1.0, label=None, lcol=CREAM):
    if a <= 0: return
    al = int(255 * a); w0, w1, h = 120 * sc, 95 * sc, 150 * sc
    d.polygon([tuple(P(*p)) for p in [(x - w0, base - h), (x + w0, base - h), (x + w1, base), (x - w1, base)]], fill=(245, 242, 236, al))
    d.arc(P(x + w0 - 30 * sc, base - h + 20 * sc, x + w0 + 50 * sc, base - 40 * sc), -80, 80, fill=(245, 242, 236, al), width=int(14 * sc * S))
    if level > 0:
        top = base - 14 * sc - (h - 34 * sc) * level; k = (base - top) / h
        wt = w1 + (w0 - w1) * (1 - (top - (base - h)) / h)
        d.polygon([tuple(P(*p)) for p in [(x - wt + 12 * sc, top), (x + wt - 12 * sc, top), (x + w1 - 12 * sc, base - 12 * sc), (x - w1 + 12 * sc, base - 12 * sc)]], fill=esp + (al,))
        d.rectangle(P(x - wt + 12 * sc, top, x + wt - 12 * sc, top + 16 * sc), fill=crema + (al,))
    d.ellipse(P(x - w1 - 40 * sc, base - 6 * sc, x + w1 + 40 * sc, base + 22 * sc), fill=(235, 230, 222, al))
    if label: text(d, (x, base + 60 * sc), label, int(44 * sc), lcol, "Black", anchor="mm", a=a)

def stream(d, t, x, y0, y1, t0, kind="fast", col=ESP):
    """kind fast = thick, steady; slow = thin drips"""
    a = ramp(t, t0, 0.3)
    if a <= 0: return
    if kind == "fast":
        d.rectangle(P(x - 9, y0, x + 9, y1), fill=col + (int(235 * a),))
    else:
        for k in range(4):
            yy = y0 + ((t * 160 + k * 60) % (y1 - y0))
            d.ellipse(P(x - 8, yy - 12, x + 8, yy + 12), fill=col + (int(255 * a),))

def dial(d, t, cx, cy, r, val, a=1.0, labels=True):
    """semicircle gauge; val -1 (UNDER/SOUR) … 0 (BALANCED) … +1 (OVER/BITTER)"""
    if a <= 0: return
    al = int(255 * a)
    for i in range(60):
        f0, f1 = i / 60, (i + 1) / 60; col = mix(SOUR, BAL, f0 * 2) if f0 < 0.5 else mix(BAL, BITTER, (f0 - 0.5) * 2)
        d.arc(P(cx - r, cy - r, cx + r, cy + r), 180 + f0 * 180, 180 + f1 * 180 + 0.5, fill=col + (al,), width=int(34 * S))
    ang = math.radians(180 + (val + 1) / 2 * 180); nx, ny = cx + (r - 30) * math.cos(ang), cy + (r - 30) * math.sin(ang)
    d.line(P(cx, cy, nx, ny), fill=(255, 255, 255, al), width=10 * S); d.ellipse(P(cx - 22, cy - 22, cx + 22, cy + 22), fill=(255, 255, 255, al))
    if labels:
        text(d, (cx - r, cy + 50), "UNDER", 40, SOUR, "Black", anchor="mm", a=a); text(d, (cx - r, cy + 95), "sour", 34, CREAM, "Bold", anchor="mm", a=a)
        text(d, (cx, cy - r - 60), "BALANCED", 40, BAL, "Black", anchor="mm", a=a)
        text(d, (cx + r, cy + 50), "OVER", 40, BITTER if False else (230, 140, 100), "Black", anchor="mm", a=a); text(d, (cx + r, cy + 95), "bitter", 34, CREAM, "Bold", anchor="mm", a=a)

def grounds(d, t, x0, y0, w, h, size, a, flow_speed, t0):
    """particle bed; water drops fall through at flow_speed (px/s)"""
    if a <= 0: return
    rnd = random.Random(int(size)); al = int(255 * a)
    d.rounded_rectangle(P(x0, y0, x0 + w, y0 + h), radius=14 * S, fill=(60, 40, 28, al), outline=(150, 120, 90, al), width=3 * S)
    step = size * 2.2
    y = y0 + step / 2
    while y < y0 + h - size:
        x = x0 + step / 2 + (rnd.random() - .5) * 4
        while x < x0 + w - size:
            r = size * (0.85 + 0.3 * rnd.random())
            d.ellipse(P(x - r, y - r, x + r, y + r), fill=(120 + rnd.randint(-15, 15), 78, 44, al))
            x += step
        y += step
    if t > t0:
        for k in range(6):
            yy = y0 - 40 + ((t - t0) * flow_speed + k * (h + 80) / 6) % (h + 80); xx = x0 + w * (0.15 + 0.14 * k)
            d.ellipse(P(xx - 9, yy - 14, xx + 9, yy + 14), fill=WATER + (int(230 * a),))

def puck(d, t, cx, cy, a, channel=0.0, tint=0.0):
    """side view of the coffee bed in the basket; channel 0..1 grows a crack; tint 0..1 colours over/under zones"""
    if a <= 0: return
    al = int(255 * a); w, h = 520, 200; x0, y0 = cx - w / 2, cy - h / 2
    d.rounded_rectangle(P(x0 - 18, y0 - 10, x0 + w + 18, y0 + h + 18), radius=20 * S, fill=(150, 150, 158, al))
    base = mix((110, 72, 42), SOUR, 0.55 * tint)
    d.rectangle(P(x0, y0, x0 + w, y0 + h), fill=base + (al,))
    rnd = random.Random(3)
    for _ in range(260):
        x, y = x0 + rnd.random() * w, y0 + rnd.random() * h
        d.ellipse(P(x - 3, y - 3, x + 3, y + 3), fill=mix(base, (60, 38, 22), 0.5) + (al,))
    if channel > 0:
        pts = [(cx + 40, y0), (cx + 10, y0 + 50), (cx + 50, y0 + 110), (cx + 20, y0 + 160), (cx + 40, y0 + h)]
        n = max(2, int(len(pts) * channel + 0.99)); pts = pts[:n]
        ccol = mix((255, 255, 255), DARK_ESP, tint)
        if tint > 0:
            d.line([tuple(P(*p)) for p in pts], fill=mix(base, DARK_ESP, tint) + (al,), width=int(60 * S), joint="curve")
        d.line([tuple(P(*p)) for p in pts], fill=(WATER if tint < 0.5 else ccol) + (al,), width=int(16 * S), joint="curve")

def teacup(d, t, x, base, a, strength, label=None, sub=None):
    if a <= 0: return
    al = int(255 * a); col = mix((214, 170, 90), (92, 42, 18), strength)
    d.chord(P(x - 150, base - 260, x + 150, base + 40), 0, 180, fill=(245, 242, 236, al))
    d.chord(P(x - 135, base - 245, x + 135, base + 25), 0, 180, fill=col + (al,))
    d.line(P(x + 40, base - 300, x + 60, base - 110), fill=(220, 220, 220, al), width=3 * S)
    d.rectangle(P(x + 20, base - 360, x + 80, base - 300), fill=(250, 250, 250, al))
    d.ellipse(P(x - 220, base + 20, x + 220, base + 60), fill=(235, 230, 222, al))
    if label: text(d, (x, base + 120), label, 46, (255, 255, 255), "Black", anchor="mm", a=a)
    if sub: text(d, (x, base + 180), sub, 38, CREAM, "Bold", anchor="mm", a=a)

def card(d, t, t0, cx, cy, title, col, rows, w=620, h=600, icon=None):
    a = ramp(t, t0, 0.45)
    if a <= 0: return
    cy += (1 - a) * 30
    d.rounded_rectangle(P(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), radius=30 * S, fill=col + (int(45 * a),), outline=col + (int(255 * a),), width=6 * S)
    text(d, (cx, cy - h / 2 + 70), title, 70, col, "Black", anchor="mm", a=a)
    if icon: icon(d, cx, cy - h / 2 + 180, a)
    for i, (s, ts) in enumerate(rows):
        k = ramp(t, ts, 0.35)
        text(d, (cx, cy - h / 2 + 320 + i * 90), s, 56, (255, 255, 255), "ExtraBold", anchor="mm", a=k)

def lemon(d, x, y, a):
    d.ellipse(P(x - 80, y - 52, x + 80, y + 52), fill=SOUR + (int(255 * a),))
    d.ellipse(P(x + 68, y - 12, x + 98, y + 12), fill=SOUR + (int(255 * a),))

def toast(d, x, y, a):
    d.rounded_rectangle(P(x - 75, y - 70, x + 75, y + 60), radius=30 * S, fill=(70, 40, 22, int(255 * a)))
    d.rounded_rectangle(P(x - 58, y - 50, x + 58, y + 46), radius=20 * S, fill=(40, 22, 12, int(255 * a)))

def timeline(d, t, x0, y, w, shows):
    """flavours come out in order: acids, sweetness, bitterness"""
    a = ramp(t, 0.2, 0.4)
    d.line(P(x0, y, x0 + w, y), fill=CREAM + (int(200 * a),), width=5 * S)
    text(d, (x0 + w, y + 180), "time →", 38, CREAM, "Bold", anchor="rm", a=a)
    for i, (lab, sub, col, ts) in enumerate((("ACIDS", "sour", SOUR, shows[0]), ("SWEETNESS", "balanced", BAL, shows[1]), ("BITTERNESS", "bitter", (230, 140, 100), shows[2]))):
        k = ramp(t, ts, 0.4)
        if k <= 0: continue
        x = x0 + w * (0.17 + 0.33 * i); r = 70 * (0.6 + 0.4 * ease(k))
        d.ellipse(P(x - r, y - 160 - r, x + r, y - 160 + r), fill=col + (int(255 * k),))
        text(d, (x, y - 160), str(i + 1), 60, (30, 18, 8), "Black", anchor="mm", a=k)
        text(d, (x, y + 60), lab, 46, col, "Black", anchor="mm", a=k)
        text(d, (x, y + 110), sub, 36, CREAM, "Bold", anchor="mm", a=k)

# ---------------- scenes ----------------
def sc_hook(d, t):  # V01
    heading(d, t, "SAME BEANS · SAME MACHINE", 0.0)
    espresso_cup(d, CX() - 380, 720, ramp(t, 0.3, 0.4), PALE_ESP, PALE_CREMA, 0.8, 1.6)
    espresso_cup(d, CX() + 380, 720, ramp(t, 0.5, 0.4), DARK_ESP, DARK_CREMA, 0.8, 1.6)
    for x, s, col, ts in ((CX() - 380, "SOUR", SOUR, 2.7), (CX() + 380, "BITTER", (230, 140, 100), 3.6)):
        a = ramp(t, ts, 0.35); text(d, (x, 860), s, 80, col, "Black", anchor="mm", a=a)
        cross(d, x + 180, 420, ramp(t, 4.8, 0.3), r=40)

def sc_dial_intro(d, t):  # V02
    a = ramp(t, 0.2, 0.4); v = -0.85 + 0.85 * ease((t - 3.0) / 1.2)
    dial(d, t, CX(), 700, 330, v, a)
    chip(d, t, 2.4, "TELL THEM APART IN ONE SIP", 200, AMBER, 50)

def sc_both(d, t, t0=2.9):  # V03 / V22
    espresso_cup(d, CX(), 700, ramp(t, 0.2, 0.4), mix(PALE_ESP, DARK_ESP, 0.5), mix(PALE_CREMA, DARK_CREMA, 0.5), 0.8, 1.8)
    k = ramp(t, t0, 0.4)
    text(d, (CX() - 560, 600), "SOUR", 84, SOUR, "Black", anchor="mm", a=k)
    text(d, (CX() + 560, 600), "BITTER", 84, (230, 140, 100), "Black", anchor="mm", a=ramp(t, t0 + 0.3, 0.4))
    text(d, (CX(), 280), "AT THE SAME TIME?", 70, (255, 255, 255), "Black", anchor="mm", a=ramp(t, t0 + 0.6, 0.4))

def sc_word(d, t):  # V05
    a = ramp(t, 0.3, 0.45)
    text(d, (CX(), 420), "EXTRACTION", 130, AMBER, "Black", anchor="mm", a=a)
    k = ramp(t, 1.5, 0.45)
    text(d, (CX(), 580), "= how much flavour the water", 56, (255, 255, 255), "ExtraBold", anchor="mm", a=k)
    text(d, (CX(), 660), "pulls out of the coffee", 56, (255, 255, 255), "ExtraBold", anchor="mm", a=k)

def sc_tea(d, t):  # V06
    heading(d, t, "THINK OF TEA", 0.0)
    teacup(d, t, CX() - 420, 720, ramp(t, 1.6, 0.4), 0.15, "10 SECONDS", None)
    text(d, (CX() - 420, 900), "weak & sharp", 44, SOUR, "ExtraBold", anchor="mm", a=ramp(t, 3.4, 0.4))
    teacup(d, t, CX() + 420, 720, ramp(t, 4.3, 0.4), 0.95, "10 MINUTES", None)
    text(d, (CX() + 420, 900), "harsh & bitter", 44, (230, 140, 100), "ExtraBold", anchor="mm", a=ramp(t, 6.1, 0.4))

def sc_timeline(d, t):  # V07
    heading(d, t, "FLAVOURS COME OUT IN ORDER", 0.0)
    timeline(d, t, CX() - 760, 700, 1520, (3.5, 5.5, 7.1))

def sc_dial(d, t):  # V08
    v = 0.0
    if t > 1.4: v = -0.85 * ease((t - 1.4) / 0.6)
    if t > 4.0: v = -0.85 + 1.7 * ease((t - 4.0) / 1.2)
    dial(d, t, CX(), 640, 330, v, ramp(t, 0.1, 0.4))
    text(d, (CX() - 560, 880), "didn't pull out enough", 40, SOUR, "ExtraBold", anchor="mm", a=ramp(t, 2.0, 0.4))
    text(d, (CX() + 560, 880), "pulled out too much", 40, (230, 140, 100), "ExtraBold", anchor="mm", a=ramp(t, 5.6, 0.4))

def sc_sour(d, t):  # V09
    card(d, t, 1.2, CX(), 560, "SOUR", SOUR, [("sharp, like lemon", 2.4), ("mouth waters", 4.2), ("feels thin", 6.0)], w=760, h=720, icon=lemon)

def sc_bitter(d, t):  # V10
    card(d, t, 0.3, CX(), 560, "BITTER", (230, 140, 100), [("harsh, like burnt toast", 0.8), ("dries your mouth", 4.3), ("the taste stays", 5.4)], w=760, h=720, icon=toast)

def sc_timer(d, t):  # V11
    heading(d, t, "TAKE A SIP · WAIT 5 SECONDS", 0.6)
    cx, cy, r = CX(), 560, 170
    a = ramp(t, 1.8, 0.4)
    d.ellipse(P(cx - r, cy - r, cx + r, cy + r), outline=(80, 60, 45, int(255 * a)), width=20 * S)
    k = ease((t - 2.0) / 4.5)
    if k > 0 and a > 0: d.arc(P(cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * k, fill=AMBER + (255,), width=20 * S)
    text(d, (cx, cy), f"{min(5, max(0, int(5 * k))):d}", 110, (255, 255, 255), "Black", anchor="mm", a=a)
    for x, s, sub, col, ts in ((CX() - 560, "SOUR", "fades quickly", SOUR, 3.4), (CX() + 560, "BITTER", "stays", (230, 140, 100), 5.2)):
        q = ramp(t, ts, 0.35)
        text(d, (x, 520), s, 80, col, "Black", anchor="mm", a=q); text(d, (x, 610), sub, 48, (255, 255, 255), "ExtraBold", anchor="mm", a=q)

def sc_fast(d, t):  # V12
    heading(d, t, "A SOUR SHOT OFTEN…", 0.0)
    lv = min(0.85, max(0, (t - 0.8) / 3.0))
    stream(d, t, CX() - 300, 330, 600, 0.6, "fast", PALE_ESP)
    espresso_cup(d, CX() - 300, 760, 1.0 * ramp(t, 0.2, 0.4), PALE_ESP, PALE_CREMA if t < 4.9 else mix(PALE_CREMA, PALE_ESP, ease((t - 4.9) / 1.2)), lv, 1.5)
    for i, (s, ts) in enumerate((("RUNS FAST", 2.6), ("LOOKS PALE & THIN", 3.6), ("CREMA FADES QUICKLY", 4.9))):
        k = ramp(t, ts, 0.35); text(d, (CX() + 100, 430 + i * 130), s, 56, SOUR, "Black", anchor="lm", a=k)

def sc_slow(d, t):  # V13
    heading(d, t, "A BITTER SHOT OFTEN…", 0.0)
    lv = min(0.7, max(0, (t - 0.8) / 6.0))
    stream(d, t, CX() - 300, 330, 600, 0.6, "slow", DARK_ESP)
    espresso_cup(d, CX() - 300, 760, ramp(t, 0.2, 0.4), DARK_ESP, DARK_CREMA, lv, 1.5)
    for i, (s, ts) in enumerate((("RUNS SLOWLY", 1.3), ("DRIPS AT THE START", 1.8), ("VERY DARK CREMA", 3.2))):
        k = ramp(t, ts, 0.35); text(d, (CX() + 100, 430 + i * 130), s, 56, (230, 140, 100), "Black", anchor="lm", a=k)

def grinder_dial(d, cx, cy, r, a, ang):
    al = int(255 * a)
    d.ellipse(P(cx - r, cy - r, cx + r, cy + r), fill=(70, 70, 76, al), outline=(200, 200, 205, al), width=8 * S)
    for i in range(12):
        th = math.radians(i * 30); d.line(P(cx + (r - 30) * math.cos(th), cy + (r - 30) * math.sin(th), cx + (r - 8) * math.cos(th), cy + (r - 8) * math.sin(th)), fill=(220, 220, 225, al), width=4 * S)
    th = math.radians(ang - 90); d.line(P(cx, cy, cx + (r - 40) * math.cos(th), cy + (r - 40) * math.sin(th)), fill=AMBER + (al,), width=12 * S)
    text(d, (cx - r - 30, cy), "FINER", 38, CREAM, "Black", anchor="rm", a=a); text(d, (cx + r + 30, cy), "COARSER", 38, CREAM, "Black", anchor="lm", a=a)

def sc_grind(d, t):  # V14
    heading(d, t, "THE MOST COMMON FIX", 0.0)
    a = ramp(t, 0.5, 0.4); grinder_dial(d, CX(), 560, 200, a, 25 * math.sin(t * 2.2) if t > 1 else 0)
    text(d, (CX(), 870), "GRIND SIZE", 80, AMBER, "Black", anchor="mm", a=ramp(t, 2.4, 0.4))

def sc_finer(d, t):  # V15
    text(d, (CX() - 480, 150), "SOUR & FAST", 60, SOUR, "Black", anchor="mm", a=ramp(t, 0.0, 0.4))
    text(d, (CX() - 480, 230), "→ GRIND FINER", 60, (255, 255, 255), "Black", anchor="mm", a=ramp(t, 0.7, 0.4))
    grounds(d, t, CX() + 40, 300, 620, 520, 22 if t < 1.4 else 11, ramp(t, 0.2, 0.4), 420 if t < 1.4 else 140, 0.3)
    chip(d, t, 1.5, "smaller particles → water slows → more flavour", 930, GREEN, 44)
    text(d, (CX() + 350, 270), "coffee bed", 34, CREAM, "Bold", anchor="mm", a=ramp(t, 0.2, 0.4))

def sc_coarser(d, t):  # V16
    text(d, (CX() - 480, 150), "BITTER & SLOW", 60, (230, 140, 100), "Black", anchor="mm", a=ramp(t, 0.0, 0.4))
    text(d, (CX() - 480, 230), "→ GRIND COARSER", 60, (255, 255, 255), "Black", anchor="mm", a=ramp(t, 0.8, 0.4))
    grounds(d, t, CX() + 40, 300, 620, 520, 11 if t < 1.6 else 22, ramp(t, 0.2, 0.4), 140 if t < 1.6 else 420, 0.3)
    chip(d, t, 1.7, "bigger particles → water flows faster → less flavour", 930, GREEN, 44)
    text(d, (CX() + 350, 270), "coffee bed", 34, CREAM, "Bold", anchor="mm", a=ramp(t, 0.2, 0.4))

def sc_onechange(d, t):  # V17
    heading(d, t, "ONE CHANGE AT A TIME", 0.0)
    tips(d, t, [("One change", 0.3, True), ("Small steps", 1.4, True), ("Taste after every change", 2.4, True),
                ("Grind + dose + time all at once", 3.7, False)], 360, gap=130, sz=60)
    text(d, (CX(), 940), "…you'll never know what fixed it", 48, (255, 205, 195), "ExtraBold", anchor="mm", a=ramp(t, 6.8, 0.4))

def sc_recipe(d, t):  # V18
    heading(d, t, "A COMMON STARTING POINT · DOUBLE SHOT", 0.0)
    for i, (big, small, ts) in enumerate((("18 g", "coffee in", 2.6), ("36 g", "espresso out", 4.4), ("25–32 s", "shot time", 6.0))):
        a = ramp(t, ts, 0.4)
        if a <= 0: continue
        x = CX() + (i - 1) * 540; y = 520 + (1 - a) * 20
        d.rounded_rectangle(P(x - 230, y - 160, x + 230, y + 160), radius=30 * S, fill=CARD + (int(245 * a),), outline=AMBER + (int(255 * a),), width=6 * S)
        text(d, (x, y - 30), big, 96, INK, "Black", anchor="mm", a=a); text(d, (x, y + 80), small, 42, (120, 90, 60), "ExtraBold", anchor="mm", a=a)
    chip(d, t, 8.3, "a starting point, not a rule: follow your café's recipe", 900, AMBER, 44)

def sc_other(d, t):  # V19
    heading(d, t, "OTHER THINGS MATTER TOO", 0.0)
    rows = [("Old, stale beans", "taste flat", CREAM, 1.4), ("Water too cool", "can push it sour", SOUR, 5.2), ("Water too hot", "can push it bitter", (230, 140, 100), 7.0)]
    for i, (a_, b_, col, ts) in enumerate(rows):
        k = ramp(t, ts, 0.35); y = 360 + i * 170
        text(d, (CX() - 60, y), a_, 60, (255, 255, 255), "Black", anchor="rm", a=k)
        text(d, (CX() + 0, y), "→", 60, AMBER, "Black", anchor="mm", a=k)
        text(d, (CX() + 60, y), b_, 60, col, "Black", anchor="lm", a=k)
    chip(d, t, 3.6, "WATER TEMPERATURE", 520 - 12, (110, 170, 230), 40) if False else None

def sc_auto(d, t):  # V21
    heading(d, t, "ON AN AUTOMATIC MACHINE", 0.0)
    tips(d, t, [("Taste", 0.7, True), ("Notice when shots change", 1.1, True), ("Tell your shift lead or technician", 2.7, True)], 380, gap=140, sz=62)
    chip(d, t, 4.6, "a good barista tastes the espresso every day", 930, GREEN, 46)

def sc_promise(d, t):  # V22
    sc_both(d, t, 1.6)

def sc_channel(d, t):  # V23
    heading(d, t, "CHANNELING", 0.0)
    puck(d, t, CX(), 560, ramp(t, 0.3, 0.4), channel=ease((t - 2.2) / 1.8))
    for k in range(5):
        x = CX() - 200 + k * 100; yy = 360 + ((t * 120 + k * 30) % 60)
        if t > 0.6: d.ellipse(P(x - 8, yy - 12, x + 8, yy + 12), fill=WATER + (200,))
    text(d, (CX() + 330, 420), "a weak spot", 44, CREAM, "ExtraBold", anchor="lm", a=ramp(t, 2.2, 0.4))
    text(d, (CX(), 860), "the water rushes through it", 54, (255, 255, 255), "Black", anchor="mm", a=ramp(t, 5.0, 0.4))

def sc_channel2(d, t):  # V24
    puck(d, t, CX(), 520, 1.0, channel=1.0, tint=ease((t - 0.8) / 1.5))
    k = ramp(t, 2.4, 0.4)
    text(d, (CX() + 120, 300), "channel: OVER → bitter", 50, (230, 140, 100), "Black", anchor="lm", a=k)
    text(d, (CX() - 300, 300), "the rest: UNDER → sour", 50, SOUR, "Black", anchor="rm", a=ramp(t, 2.9, 0.4))
    chip(d, t, 5.1, "so you taste both", 860, AMBER, 56)

def sc_prep(d, t):  # V25
    for i, (title, col, items, ts) in enumerate((("MANUAL MACHINE", AMBER, [("an even dose", 2.4), ("no clumps", 3.2), ("a level, firm tamp", 4.1)], 1.1),
                                                  ("AUTOMATIC MACHINE", (110, 170, 230), [("keeps happening?", 5.8), ("report it", 7.8), ("cleaning or a service", 8.6)], 5.2))):
        a = ramp(t, ts, 0.4)
        if a <= 0: continue
        x = CX() + (i * 2 - 1) * 440
        d.rounded_rectangle(P(x - 400, 200, x + 400, 880), radius=30 * S, fill=col + (int(35 * a),), outline=col + (int(255 * a),), width=5 * S)
        text(d, (x, 280), title, 56, col, "Black", anchor="mm", a=a)
        for j, (s, tt) in enumerate(items):
            k = ramp(t, tt, 0.35)
            check(d, x - 300, 430 + j * 140, k, r=28); text(d, (x - 250, 430 + j * 140), s, 52, (255, 255, 255), "ExtraBold", anchor="lm", a=k)

def sc_recap(d, t):  # V26
    heading(d, t, "QUICK RECAP", 0.0)
    rows = (("SOUR", "under-extracted", "grind finer", SOUR, 0.9, 2.9), ("BITTER", "over-extracted", "grind coarser", (230, 140, 100), 4.1, 6.0),
            ("BOTH", "sour + bitter", "look for channeling", (110, 170, 230), 7.3, 8.9))
    for i, (a_, b_, c_, col, t1, t2) in enumerate(rows):
        y = 340 + i * 200; k = ramp(t, t1, 0.35); k2 = ramp(t, t2, 0.35)
        text(d, (CX() - 820, y), a_, 80, col, "Black", anchor="lm", a=k)
        text(d, (CX() - 420, y), b_, 50, CREAM, "Bold", anchor="lm", a=k)
        text(d, (CX() + 120, y), "→", 70, AMBER, "Black", anchor="mm", a=k2)
        text(d, (CX() + 200, y), c_, 60, (255, 255, 255), "Black", anchor="lm", a=k2)

SCENES = {
    "x_hook": (sc_hook, 7.8), "x_dialintro": (sc_dial_intro, 6.2), "x_both": (sc_both, 5.9), "x_word": (sc_word, 6.1),
    "x_tea": (sc_tea, 8.5), "x_timeline": (sc_timeline, 9.6), "x_dial": (sc_dial, 9.0), "x_sour": (sc_sour, 7.7),
    "x_bitter": (sc_bitter, 8.0), "x_timer": (sc_timer, 7.5), "x_fast": (sc_fast, 7.3), "x_slow": (sc_slow, 5.6),
    "x_grind": (sc_grind, 4.6), "x_finer": (sc_finer, 6.4), "x_coarser": (sc_coarser, 6.5), "x_onechange": (sc_onechange, 9.4),
    "x_recipe": (sc_recipe, 13.3), "x_other": (sc_other, 9.5), "x_auto": (sc_auto, 8.5), "x_promise": (sc_promise, 5.6),
    "x_channel": (sc_channel, 7.3), "x_channel2": (sc_channel2, 7.4), "x_prep": (sc_prep, 12.6), "x_recap": (sc_recap, 11.0),
}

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
