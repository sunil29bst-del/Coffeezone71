#!/usr/bin/env python3
"""Animated explainers for Coffee Zone · Barista Academy Ep. 8: Americano vs long black vs lungo (black coffee done properly).
Same look as cup_anims.py; builds on interview_anims.py (tips, chip, heading) and extraction_anims.py (dial).

Usage: python3 blackcoffee_anims.py <out_dir> [name ...]   |   python3 blackcoffee_anims.py <out_dir> --stills [name ...]
Set PHOTO (env BC_PHOTO) to Sunil's three-glasses photo for the hook scene.

New pieces: glass() tumbler that fills with water and/or espresso (colour blends water → coffee, crema band on top, optional ice),
xcard() mistake card with a ✗, thermo() thermometer, step_head() "STEP n · …" header, photo_bg() a photo as the scene background.
"""
import math, os, sys
from multiprocessing import Pool
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cup_anims as ca
from cup_anims import P, ramp, ease, mix, text, AMBER, CREAM, RED, GREEN, ESP, CREMA
from workflow_anims import check, cross
from interview_anims import CARD, INK, CX, heading, chip
from extraction_anims import dial, BITTER

S = ca.S
WATER = (150, 195, 235); BLUE = (110, 170, 230); WARM = (230, 140, 100)
PHOTO = os.environ.get("BC_PHOTO", "/root/.claude/uploads/8bfbf637-501a-5165-b07b-d0f9d9bf48a7/4c76fa15-image.jpg")
_photo = None

# ---------------- pieces ----------------
def glass(d, x, base, a, level=0.0, dark=1.0, crema=0.0, sc=1.0, label=None, lcol=CREAM, ice=False):
    """tumbler; level 0..1 liquid height, dark 0 (water) .. 1 (coffee), crema = band thickness in px"""
    if a <= 0: return
    al = int(255 * a); tw, bw, h = 130 * sc, 105 * sc, 300 * sc
    pts = [(x - tw, base - h), (x + tw, base - h), (x + bw, base), (x - bw, base)]
    d.polygon([tuple(P(*p)) for p in pts], fill=(255, 255, 255, int(28 * a)))
    if level > 0:
        top = base - 16 * sc - (h - 36 * sc) * level
        wt = bw + (tw - bw) * (base - top) / h
        col = mix(WATER, ESP, dark)
        d.polygon([tuple(P(*p)) for p in [(x - wt + 10 * sc, top), (x + wt - 10 * sc, top), (x + bw - 10 * sc, base - 14 * sc), (x - bw + 10 * sc, base - 14 * sc)]],
                  fill=col + (int((150 + 105 * dark) * a),))
        if ice:
            for i, (ix, iy) in enumerate(((-50, 70), (30, 120), (-10, 190), (55, 40))):
                yy = top + iy * sc
                if yy < base - 40 * sc:
                    d.rounded_rectangle(P(x + ix * sc - 34 * sc, yy - 30 * sc, x + ix * sc + 34 * sc, yy + 30 * sc), radius=int(10 * sc * S),
                                        fill=(235, 245, 255, int(120 * a)), outline=(255, 255, 255, int(200 * a)), width=2 * S)
        if crema > 0:
            d.rectangle(P(x - wt + 10 * sc, top, x + wt - 10 * sc, top + crema * sc), fill=CREMA + (al,))
    d.line([tuple(P(*p)) for p in pts + [pts[0]]], fill=(235, 235, 240, al), width=int(6 * S))
    d.rectangle(P(x - bw, base - 14 * sc, x + bw, base), fill=(235, 235, 240, int(140 * a)))
    if label: text(d, (x, base + 60 * sc), label, int(46 * sc), lcol, "Black", anchor="mm", a=a)

def pour(d, t, x, y0, y1, t0, t1, col):
    if not (t0 < t < t1): return
    a = min(1, (t - t0) / 0.2, (t1 - t) / 0.2)
    d.rectangle(P(x - 8, y0, x + 8, y1), fill=col + (int(235 * a),))

def xcard(d, t, t0, cx, cy, title, sub, w=500, h=420, red=True, show_x=True):
    a = ramp(t, t0, 0.4)
    if a <= 0: return
    cy += (1 - a) * 30; col = RED if red else AMBER
    d.rounded_rectangle(P(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), radius=30 * S, fill=col + (int(40 * a),), outline=col + (int(255 * a),), width=6 * S)
    if show_x: cross(d, cx, cy - h / 2 + 90, a, r=46)
    for i, ln in enumerate(title.split("\n")):
        text(d, (cx, cy + 10 + i * 66), ln, 54, (255, 255, 255), "Black", anchor="mm", a=a)
    if sub: text(d, (cx, cy + h / 2 - 60), sub, 38, CREAM, "Bold", anchor="mm", a=a)

def step_head(d, t, n, s):
    a = ramp(t, 0.0, 0.4)
    text(d, (CX(), 150), f"STEP {n}", 46, AMBER, "Black", anchor="mm", a=a)
    text(d, (CX(), 225), s, 66, (255, 255, 255), "Black", anchor="mm", a=a)

def thermo(d, x, y, a, k):
    """vertical thermometer, k 0..1 fill"""
    al = int(255 * a)
    d.rounded_rectangle(P(x - 34, y - 300, x + 34, y + 60), radius=34 * S, fill=(240, 240, 240, al))
    d.ellipse(P(x - 64, y + 10, x + 64, y + 138), fill=(240, 240, 240, al)); d.ellipse(P(x - 50, y + 24, x + 50, y + 124), fill=RED + (al,))
    top = y + 40 - 320 * k
    d.rounded_rectangle(P(x - 18, top, x + 18, y + 60), radius=18 * S, fill=RED + (al,))

def row(d, t, ts, y, a_, b_, col, xm=None):
    k = ramp(t, ts, 0.35); xm = CX() - 60 if xm is None else xm
    text(d, (xm, y), a_, 62, col, "Black", anchor="rm", a=k)
    text(d, (xm + 60, y), "→", 62, AMBER, "Black", anchor="mm", a=k)
    text(d, (xm + 120, y), b_, 56, (255, 255, 255), "ExtraBold", anchor="lm", a=k)

def photo_bg(d):
    global _photo
    if _photo is None:
        im = Image.open(PHOTO).convert("RGB"); w, h = im.size; ch = round(w * 9 / 16); top = max(0, (h - ch) // 2)
        _photo = im.crop((0, top, w, top + ch)).resize((ca.W * S, ca.H * S), Image.LANCZOS).convert("RGBA")
    d._image.paste(_photo, (0, 0))

def label_chip(d, t, t0, x, y, s, col=CREAM):
    a = ramp(t, t0, 0.3)
    if a <= 0: return
    f = ca.font(46, "Black"); w = f.getlength(s) / S + 50; y += (1 - a) * -20
    d.rounded_rectangle(P(x - w / 2 - 5, y - 39, x + w / 2 + 5, y + 39), radius=20 * S, fill=(0, 0, 0, int(255 * a)))
    d.rounded_rectangle(P(x - w / 2, y - 34, x + w / 2, y + 34), radius=17 * S, fill=col + (int(255 * a),))
    text(d, (x, y + 1), s, 46, INK, "Black", anchor="mm", a=a)
    d.polygon([tuple(P(*p)) for p in [(x - 16, y + 38), (x + 16, y + 38), (x, y + 60)]], fill=(0, 0, 0, int(255 * a)))

# ---------------- scenes ----------------
def sc_hook(d, t):  # V01: the real photo, labels pop
    photo_bg(d)
    d.rectangle(P(0, 0, ca.W, 210), fill=(10, 6, 3, 190))
    text(d, (CX(), 105), "SAME BEANS · SAME MACHINE", 72, (255, 206, 40), "Black", anchor="mm", a=ramp(t, 0.3, 0.4))
    for x, s, ts in ((534, "AMERICANO", 3.1), (954, "LONG BLACK", 4.0), (1444, "LUNGO", 4.8)):
        label_chip(d, t, ts, x, 300, s)
    k = ramp(t, 6.0, 0.4)
    if k > 0:
        d.rectangle(P(0, 900, ca.W, ca.H), fill=(10, 6, 3, int(200 * k)))
        text(d, (CX() - 40, 990), "LOOK THE SAME…", 66, (255, 255, 255), "Black", anchor="rm", a=k)
        text(d, (CX() + 40, 990), "TASTE DIFFERENT", 66, (255, 206, 40), "Black", anchor="lm", a=ramp(t, 7.0, 0.4))

def sc_plan(d, t):  # V02
    for i, (s, sub, ts) in enumerate((("WHAT", "each one is", 0.6), ("HOW", "to make it properly", 1.8), ("WHICH", "one to choose", 3.0))):
        a = ramp(t, ts, 0.4)
        if a <= 0: continue
        x = CX() + (i - 1) * 560; y = 540 + (1 - a) * 30
        d.rounded_rectangle(P(x - 240, y - 190, x + 240, y + 190), radius=30 * S, fill=CARD + (int(245 * a),), outline=AMBER + (int(255 * a),), width=6 * S)
        text(d, (x, y - 40), s, 100, INK, "Black", anchor="mm", a=a); text(d, (x, y + 80), sub, 42, (120, 90, 60), "ExtraBold", anchor="mm", a=a)

def sc_tease(d, t, reveal=False):  # V03 (and V23 with reveal)
    heading(d, t, "THE 3 MISTAKES" if reveal else "3 SMALL MISTAKES", 0.2 if reveal else 1.0, RED)
    for i in range(3):
        x = CX() + (i - 1) * 560
        if reveal:
            xcard(d, t, 0.4 + 0.4 * i, x, 580, f"MISTAKE\n{i + 1}", None, w=440, h=420)
        else:
            a = ramp(t, 0.3 + 0.2 * i, 0.4)
            if a <= 0: continue
            d.rounded_rectangle(P(x - 220, 370, x + 220, 790), radius=30 * S, fill=RED + (int(35 * a),), outline=RED + (int(200 * a),), width=6 * S)
            text(d, (x, 580), "?", 200, (255, 255, 255), "Black", anchor="mm", a=a * 0.85)
    if not reveal: chip(d, t, 2.6, "flat · harsh", 900, RED, 48)
    else: chip(d, t, 2.0, "they make black coffee taste flat or harsh", 900, RED, 46)

def sc_reveal(d, t): sc_tease(d, t, True)  # V23

def sc_black(d, t):  # V05
    glass(d, CX() - 420, 820, ramp(t, 0.2, 0.4), 0.8, 1.0, 14, 1.5)
    text(d, (CX() + 60, 380), "BLACK COFFEE", 100, AMBER, "Black", anchor="lm", a=ramp(t, 0.3, 0.4))
    k = ramp(t, 1.8, 0.4); text(d, (CX() + 60, 510), "= no milk", 72, (255, 255, 255), "Black", anchor="lm", a=k)
    if k > 0: cross(d, CX() + 470, 510, k, r=36)
    chip(d, t, 3.9, "in a café, it usually starts with espresso", 900, AMBER, 46)

def sc_three(d, t):  # V07
    heading(d, t, "3 WAYS TO A BIGGER CUP", 0.0)
    for i in range(3):
        x = CX() + (i - 1) * 520
        glass(d, x, 760, ramp(t, 0.2 + 0.3 * i, 0.4), 0, 0, 0, 1.3)
        text(d, (x, 860), str(i + 1), 80, AMBER, "Black", anchor="mm", a=ramp(t, 1.3 + 0.2 * i, 0.3))
    chip(d, t, 2.7, "they look alike, but they're made differently", 970, AMBER, 46)

def sc_amer(d, t):  # V08
    heading(d, t, "1 · AMERICANO", 0.0)
    x = CX() - 420; lv = 0.0; crema = 0.0
    if t > 2.0: lv = 0.22 * ease((t - 2.0) / 1.0); crema = 22
    if t > 3.2: lv = 0.22 + 0.6 * ease((t - 3.2) / 1.4); crema = 22 - 14 * ease((t - 3.2) / 1.4)
    pour(d, t, x, 260, 760, 2.0, 3.0, ESP); pour(d, t, x, 260, 760, 3.2, 4.6, WATER)
    glass(d, x, 860, ramp(t, 0.2, 0.4), lv, 1.0, crema, 1.5)
    for i, (s, ts) in enumerate((("① espresso", 2.0), ("② hot water", 3.2))):
        text(d, (CX() + 0, 400 + i * 120), s, 70, (255, 255, 255), "Black", anchor="lm", a=ramp(t, ts, 0.35))
    text(d, (CX() + 0, 650), "some cafés pour the water first", 46, CREAM, "Bold", anchor="lm", a=ramp(t, 4.6, 0.4))
    chip(d, t, 6.8, "what matters most: the ratio", 960, GREEN, 50)

def sc_ratio(d, t):  # V10
    heading(d, t, "A COMMON STARTING POINT", 0.0)
    for i, (big, small, ts) in enumerate((("DOUBLE SHOT", "espresso", 1.0), ("150–200 ml", "hot water", 2.6))):
        a = ramp(t, ts, 0.4)
        if a <= 0: continue
        x = CX() + (i * 2 - 1) * 330; y = 460 + (1 - a) * 20
        d.rounded_rectangle(P(x - 280, y - 150, x + 280, y + 150), radius=30 * S, fill=CARD + (int(245 * a),), outline=AMBER + (int(255 * a),), width=6 * S)
        text(d, (x, y - 25), big, 68, INK, "Black", anchor="mm", a=a); text(d, (x, y + 75), small, 42, (120, 90, 60), "ExtraBold", anchor="mm", a=a)
    text(d, (CX(), 470), "+", 90, AMBER, "Black", anchor="mm", a=ramp(t, 2.6, 0.3))
    text(d, (CX() - 60, 760), "less water → stronger", 54, (255, 255, 255), "Black", anchor="rm", a=ramp(t, 4.8, 0.35))
    text(d, (CX() + 60, 760), "more water → lighter", 54, WATER, "Black", anchor="lm", a=ramp(t, 6.4, 0.35))

def sc_story(d, t):  # V11
    a = ramp(t, 0.2, 0.4); cx, cy = CX(), 520
    d.rounded_rectangle(P(cx - 620, cy - 300, cx + 620, cy + 300), radius=30 * S, fill=(232, 214, 180, int(240 * a)), outline=(120, 90, 60, int(255 * a)), width=6 * S)
    text(d, (cx, cy - 210), "THE STORY", 70, (120, 70, 30), "Black", anchor="mm", a=a)
    for i, (s, ts) in enumerate((("American soldiers in Italy", 0.8), ("added water to espresso", 2.4), ("to taste like coffee at home", 3.8))):
        text(d, (cx, cy - 70 + i * 90), s, 58, INK, "ExtraBold", anchor="mm", a=ramp(t, ts, 0.4))
    k = ramp(t, 6.0, 0.3)
    if k > 0:
        L = Image.new("RGBA", d._image.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(L); sx, sy = cx + 200, cy + 230
        f = ca.font(52, "Black"); s = "A STORY, NOT A PROVEN FACT"; w = f.getlength(s) / S + 60
        dl.rounded_rectangle(P(sx - w / 2, sy - 50, sx + w / 2, sy + 50), radius=14 * S, outline=RED + (int(255 * k),), width=8 * S, fill=(255, 255, 255, int(200 * k)))
        text(dl, (sx, sy), s, 52, RED, "Black", anchor="mm", a=k)
        L = L.rotate(-6, center=tuple(P(sx, sy)), resample=Image.BICUBIC); d._image.alpha_composite(L)

def sc_crema(d, t):  # V13
    for i, (lab, cr, lv, ts) in enumerate((("AMERICANO", 5, 0.85, 0.3), ("LONG BLACK", 26, 0.62, 0.3))):
        x = CX() + (i * 2 - 1) * 380
        glass(d, x, 800, ramp(t, ts, 0.4), lv, 1.0, cr if i == 0 else cr * ease((t - 0.6) / 1.0), 1.5, label=lab, lcol=AMBER if i else CREAM)
    text(d, (CX() + 380, 230), "more crema on top", 52, (255, 206, 40), "Black", anchor="mm", a=ramp(t, 1.5, 0.4))
    chip(d, t, 4.0, "less water → stronger, fuller", 1000, AMBER, 48)

def sc_lungo(d, t):  # V14 (first ~4 s, then Sunil's long pull)
    a = ramp(t, 0.2, 0.4)
    text(d, (CX(), 420), "LUNGO", 150, AMBER, "Black", anchor="mm", a=a)
    text(d, (CX(), 560), "= \"long\" in Italian", 62, (255, 255, 255), "ExtraBold", anchor="mm", a=ramp(t, 0.9, 0.4))
    k = ramp(t, 1.95, 0.35); text(d, (CX() + 30, 740), "espresso + water", 60, (235, 200, 190), "Black", anchor="mm", a=k)
    if k > 0:
        cross(d, CX() - 290, 740, k, r=36); w = ca.font(60, "Black").getlength("espresso + water") / S
        kk = ease((t - 2.4) / 0.4); d.line(P(CX() + 30 - w / 2, 742, CX() + 30 - w / 2 + w * kk, 742), fill=RED + (255,), width=6 * S)

def sc_bitter(d, t):  # V15
    heading(d, t, "REMEMBER EPISODE 7?", 0.0)
    v = 0.0 if t < 1.8 else 0.75 * ease((t - 1.8) / 1.2)
    dial(d, t, CX(), 620, 300, v, ramp(t, 0.2, 0.4))
    chip(d, t, 1.6, "more water through the coffee = more extraction", 830, AMBER, 44)
    text(d, (CX(), 950), "a lungo: often more bitter and drier", 56, WARM, "Black", anchor="mm", a=ramp(t, 4.4, 0.4))

def sc_memory(d, t):  # V16
    heading(d, t, "AN EASY WAY TO REMEMBER", 0.0)
    row(d, t, 1.5, 400, "AMERICANO", "water after", (255, 255, 255))
    row(d, t, 3.4, 560, "LONG BLACK", "water first", AMBER)
    row(d, t, 5.5, 720, "LUNGO", "water through the coffee", WARM)

def sc_step1(d, t):  # V17
    step_head(d, t, 1, "START WITH A GOOD SHOT")
    x0, x1 = CX() - 450, CX() + 450
    glass(d, x0, 760, ramp(t, 4.0, 0.4), 0.25, 1.0, 10, 1.0, label="sour shot", lcol=(236, 205, 60))
    text(d, (CX(), 600), "+ water =", 60, (255, 255, 255), "Black", anchor="mm", a=ramp(t, 4.8, 0.35))
    glass(d, x1, 800, ramp(t, 5.6, 0.4), 0.85, 0.85, 4, 1.5, label="a BIGGER sour cup", lcol=(236, 205, 60))
    k = ramp(t, 6.6, 0.3)
    if k > 0: cross(d, x1 + 230, 380, k, r=44)
    chip(d, t, 4.0, "water won't fix a sour or bitter shot", 1010, RED, 46)

def sc_step2(d, t):  # V18
    step_head(d, t, 2, "HOT WATER, NOT BOILING")
    thermo(d, CX() - 380, 620, ramp(t, 0.3, 0.4), 0.55 + 0.35 * ease((t - 0.6) / 1.2) - (0.12 * ease((t - 3.0) / 0.8)))
    k = ramp(t, 1.9, 0.35); text(d, (CX() - 180, 470), "100 °C boiling", 66, (235, 200, 190), "Black", anchor="lm", a=k)
    if k > 0: cross(d, CX() + 400, 470, k, r=36)
    k2 = ramp(t, 3.0, 0.35); text(d, (CX() - 180, 640), "about 90–96 °C", 66, (255, 255, 255), "Black", anchor="lm", a=k2)
    if k2 > 0: check(d, CX() + 400, 640, k2, r=36)
    chip(d, t, 6.6, "most espresso machines have a hot-water tap", 950, BLUE, 46)

def sc_step3(d, t):  # V19
    step_head(d, t, 3, "PUT IT TOGETHER FRESH")
    cr = 26 if t < 4.4 else 26 - 22 * ease((t - 4.4) / 2.0)
    glass(d, CX() - 400, 820, ramp(t, 0.3, 0.4), 0.35, 1.0, cr, 1.5)
    text(d, (CX() - 60, 450), "pull the shot right", 58, (255, 255, 255), "Black", anchor="lm", a=ramp(t, 0.9, 0.35))
    text(d, (CX() - 60, 530), "before you serve it", 58, (255, 255, 255), "Black", anchor="lm", a=ramp(t, 0.9, 0.35))
    k = ramp(t, 4.4, 0.35)
    if k > 0:
        cx_, cy_ = CX() + 120, 720; d.ellipse(P(cx_ - 60, cy_ - 60, cx_ + 60, cy_ + 60), outline=(255, 255, 255, int(255 * k)), width=6 * S)
        ang = math.radians(-90 + 360 * ease((t - 4.4) / 2.0)); d.line(P(cx_, cy_, cx_ + 44 * math.cos(ang), cy_ + 44 * math.sin(ang)), fill=AMBER + (int(255 * k),), width=6 * S)
        text(d, (cx_ + 100, 700), "a waiting shot loses crema", 46, (235, 200, 190), "ExtraBold", anchor="lm", a=k)
        text(d, (cx_ + 100, 760), "→ tastes flatter", 46, (235, 200, 190), "ExtraBold", anchor="lm", a=k)

def sc_step4(d, t):  # V20
    step_head(d, t, 4, "TASTE & ADJUST")
    row(d, t, 1.9, 470, "Too strong?", "add a little water", (255, 255, 255), CX() - 140)
    row(d, t, 3.9, 640, "Too thin?", "less water, or +1 shot", (255, 255, 255), CX() - 140)

def sc_iced(d, t):  # V22
    heading(d, t, "WANT IT ICED?", 0.0)
    x = CX() - 420; lv = 0.55; dark = 0.0 if t < 2.0 else 0.85 * ease((t - 2.0) / 1.5)
    pour(d, t, x, 240, 520, 2.0, 3.6, ESP)
    glass(d, x, 860, ramp(t, 0.2, 0.4), lv + 0.25 * ease((t - 2.0) / 1.5), dark, 0, 1.5, ice=True)
    text(d, (CX() - 40, 470), "espresso over", 62, (255, 255, 255), "Black", anchor="lm", a=ramp(t, 1.4, 0.35))
    text(d, (CX() - 40, 560), "cold water & ice", 62, WATER, "Black", anchor="lm", a=ramp(t, 1.4, 0.35))
    chip(d, t, 5.0, "▶ Iced Coffee vs Cold Brew · link in the description", 950, AMBER, 44)

def sc_mistakes(d, t):  # V24
    for i, (title, sub, ts) in enumerate((("SHOT LEFT\nWAITING", "add the water right away", 0.2), ("WATER OFF\nTHE BOIL", "hot, not boiling", 2.7),
                                          ("TOO MUCH\nWATER", "tastes like hot water", 5.3))):
        xcard(d, t, ts, CX() + (i - 1) * 600, 540, title, sub, w=520, h=520)

def sc_recap(d, t):  # V25
    heading(d, t, "QUICK RECAP", 0.0)
    rows = (("AMERICANO", "espresso, then water", (255, 255, 255), 0.9), ("LONG BLACK", "water, then espresso · more crema", AMBER, 2.6),
            ("LUNGO", "a longer shot · often more bitter", WARM, 5.0))
    for i, (a_, b_, col, ts) in enumerate(rows):
        y = 330 + i * 150; k = ramp(t, ts, 0.35)
        text(d, (CX() - 820, y), a_, 64, col, "Black", anchor="lm", a=k)
        text(d, (CX() - 260, y), b_, 52, CREAM, "Bold", anchor="lm", a=k)
    text(d, (CX(), 790), "FOR ALL OF THEM", 48, AMBER, "Black", anchor="mm", a=ramp(t, 7.6, 0.35))
    for i, (s, ts) in enumerate((("a good shot", 8.4), ("hot, not boiling", 9.7), ("serve it fresh", 11.4))):
        x = CX() + (i - 1) * 560; k = ramp(t, ts, 0.35)
        if k <= 0: continue
        check(d, x - 200, 900, k, r=30); text(d, (x - 150, 900), s, 50, (255, 255, 255), "Black", anchor="lm", a=k)

DUR = [8.33, 4.57, 4.31, 8.25, 6.37, 7.31, 4.41, 8.12, 7.0, 7.55, 9.25, 6.87, 7.26, 9.3, 6.79, 7.24, 8.44, 9.17, 7.65, 7.03, 7.34, 8.25, 4.36, 9.06, 13.82, 6.09, 6.3]
def D(i): return round(DUR[i] + 1.4, 1)
SCENES = {
    "b_hook": (sc_hook, D(0)), "b_plan": (sc_plan, D(1)), "b_tease": (sc_tease, D(2)), "b_black": (sc_black, D(4)), "b_three": (sc_three, D(6)),
    "b_amer": (sc_amer, D(7)), "b_ratio": (sc_ratio, D(9)), "b_story": (sc_story, D(10)), "b_crema": (sc_crema, D(12)), "b_lungo": (sc_lungo, 4.6),
    "b_bitter": (sc_bitter, D(14)), "b_memory": (sc_memory, D(15)), "b_step1": (sc_step1, D(16)), "b_step2": (sc_step2, D(17)),
    "b_step3": (sc_step3, D(18)), "b_step4": (sc_step4, D(19)), "b_iced": (sc_iced, D(21)), "b_reveal": (sc_reveal, D(22)),
    "b_mistakes": (sc_mistakes, D(23)), "b_recap": (sc_recap, D(24)),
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
