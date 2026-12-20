#!/usr/bin/env python3
"""Animated explainers for Coffee Zone · Coffee Knowledge: Commercial Coffee vs Specialty Coffee (built from the comments on
Sunil's Facebook post). Same look as cup_anims.py; builds on interview_anims.py (qcard, badge, chip, heading, tips, wrap).

Usage: python3 specialty_anims.py <out_dir> [name ...]   |   python3 specialty_anims.py <out_dir> --stills [name ...]
Set POST_SHOT (env SP_POST) to the screenshot of the post; the hook crops the post header + question + counters from it.

Comment cards are quotes without names ("A VIEWER WROTE"). New pieces: post_card() the real screenshot as a card,
scorebar() a 0–100 bar with the 80 line, bean() green/defect beans, bag() coffee bags, flow() a chain of labelled steps,
stamp() a rotated stamp, taster() three tasters whose scores converge.
"""
import math, os, random, sys
from multiprocessing import Pool
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cup_anims as ca
from cup_anims import P, ramp, ease, mix, text, AMBER, CREAM, RED, GREEN, ESP, CREMA
from workflow_anims import check, cross
from interview_anims import CARD, INK, CX, heading, chip, qcard, badge, tips, wrap

S = ca.S
GREY = (150, 150, 160); GBEAN = (150, 170, 110); WARN = (245, 180, 40); BLUE = (110, 170, 230)
POST_SHOT = os.environ.get("SP_POST", "/root/.claude/uploads/8bfbf637-501a-5165-b07b-d0f9d9bf48a7/c19a6be4-image.jpg")
_post = None
VIEWER = "A VIEWER WROTE"

# ---------------- pieces ----------------
def post_card(d, a, cx, top, w=1150):
    """the real Facebook post (header, question, counters) as a white card"""
    global _post
    if _post is None:
        im = Image.open(POST_SHOT).convert("RGB"); W0 = im.width
        _post = im.crop((0, int(W0 * 0.24), W0, int(W0 * 0.61)))
    sc = w / _post.width; h = _post.height * sc
    im = _post.resize((int(w * S), int(h * S)), Image.LANCZOS).convert("RGBA")
    im.putalpha(int(255 * a))
    x0, y0 = int((cx - w / 2) * S), int(top * S)
    d.rounded_rectangle(P(cx - w / 2 - 10, top - 10, cx + w / 2 + 10, top + h + 10), radius=24 * S, fill=(255, 255, 255, int(255 * a)))
    d._image.alpha_composite(im, (x0, y0))
    return top + h, sc

def stamp(d, cx, cy, s, a, col=RED, ang=-6, sz=60):
    if a <= 0: return
    L = Image.new("RGBA", d._image.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
    w = ca.font(sz, "Black").getlength(s) / S + 70
    dl.rounded_rectangle(P(cx - w / 2, cy - sz, cx + w / 2, cy + sz), radius=14 * S, outline=col + (int(255 * a),), width=9 * S, fill=(255, 255, 255, int(40 * a)))
    text(dl, (cx, cy), s, sz, col, "Black", anchor="mm", a=a)
    d._image.alpha_composite(L.rotate(ang, center=tuple(P(cx, cy)), resample=Image.BICUBIC))

def scorebar(d, t, x0, y, w, k, a, line80=0.0):
    if a <= 0: return
    al = int(255 * a)
    d.rounded_rectangle(P(x0, y - 40, x0 + w, y + 40), radius=40 * S, fill=(60, 45, 35, al), outline=CREAM + (al,), width=4 * S)
    if k > 0:
        d.rounded_rectangle(P(x0 + 6, y - 34, x0 + 6 + (w - 12) * k, y + 34), radius=34 * S, fill=mix(GREY, AMBER, min(1, k / 0.8)) + (al,))
    for v in (0, 50, 100):
        text(d, (x0 + w * v / 100, y + 90), str(v), 40, CREAM, "Bold", anchor="mm", a=a)
    if line80 > 0:
        x = x0 + w * 0.8; la = int(255 * line80)
        d.line(P(x, y - 90, x, y + 60), fill=GREEN + (la,), width=8 * S)
        text(d, (x, y - 130), "80", 64, GREEN, "Black", anchor="mm", a=line80)

def bean(d, x, y, a, col=GBEAN, r=34, ang=20, mark=None):
    if a <= 0: return
    al = int(255 * a)
    L = Image.new("RGBA", (int(r * 4 * S), int(r * 4 * S)), (0, 0, 0, 0)); dl = ImageDraw.Draw(L); c = r * 2 * S
    dl.ellipse((c - r * 0.75 * S, c - r * S, c + r * 0.75 * S, c + r * S), fill=col + (al,))
    dl.arc((c - r * 0.5 * S, c - r * 0.95 * S, c + r * 0.3 * S, c + r * 0.95 * S), -70, 70, fill=mix(col, (30, 20, 10), 0.5) + (al,), width=int(4 * S))
    L = L.rotate(ang, resample=Image.BICUBIC); d._image.alpha_composite(L, (int((x - r * 2) * S), int((y - r * 2) * S)))
    if mark == "x": cross(d, x + r, y - r, a, r=20)
    if mark == "ok": check(d, x + r, y - r, a, r=20)

def bag(d, x, y, a, col, label=None, sc=1.0, lab_col=INK):
    if a <= 0: return
    al = int(255 * a); w, h = 150 * sc, 210 * sc
    d.rounded_rectangle(P(x - w / 2, y - h / 2, x + w / 2, y + h / 2), radius=int(16 * sc * S), fill=col + (al,))
    d.rectangle(P(x - w / 2, y - h / 2, x + w / 2, y - h / 2 + 26 * sc), fill=mix(col, (0, 0, 0), 0.25) + (al,))
    d.rounded_rectangle(P(x - w / 2 + 18 * sc, y - 30 * sc, x + w / 2 - 18 * sc, y + 50 * sc), radius=int(8 * S), fill=(250, 244, 232, al))
    if label: text(d, (x, y + 10 * sc), label, int(26 * sc), lab_col, "Black", anchor="mm", a=a)

def flow(d, t, items, y, x0=None, x1=None, col=AMBER, sz=40):
    """items: (label, t0) → boxes joined by arrows"""
    n = len(items); x0 = 160 if x0 is None else x0; x1 = ca.W - 160 if x1 is None else x1; step = (x1 - x0) / (n - 1)
    for i, (s, ts) in enumerate(items):
        a = ramp(t, ts, 0.35)
        if a <= 0: continue
        x = x0 + i * step; ls = wrap(s, sz, step - 40, "Black"); h = len(ls) * sz * 1.2 + 50; w = min(step - 30, max(ca.font(sz, "Black").getlength(l) / S for l in ls) + 50)
        d.rounded_rectangle(P(x - w / 2, y - h / 2, x + w / 2, y + h / 2), radius=22 * S, fill=col + (int(40 * a),), outline=col + (int(255 * a),), width=4 * S)
        for k, l in enumerate(ls): text(d, (x, y - (len(ls) - 1) * sz * 0.6 + k * sz * 1.2), l, sz, (255, 255, 255), "Black", anchor="mm", a=a)
        if i: text(d, (x - step / 2, y), "→", 52, AMBER, "Black", anchor="mm", a=a)

def two_badges(d, t, l, r, tl, tr, y=560, cl=GREY, cr=AMBER):
    for x, s, ts, col in ((CX() - 420, l, tl, cl), (CX() + 420, r, tr, cr)):
        a = ramp(t, ts, 0.4)
        if a <= 0: continue
        w = ca.font(70, "Black").getlength(s) / S + 100; yy = y + (1 - a) * 20
        d.rounded_rectangle(P(x - w / 2, yy - 80, x + w / 2, yy + 80), radius=40 * S, fill=col + (int(60 * a),), outline=col + (int(255 * a),), width=6 * S)
        text(d, (x, yy), s, 70, (255, 255, 255), "Black", anchor="mm", a=a)

# ---------------- scenes ----------------
def sc_post(d, t):  # V01
    a = ramp(t, 0.2, 0.5); bottom, sc = post_card(d, a, CX(), 150 + (1 - a) * 30)
    k = ramp(t, 5.2, 0.35)
    if k > 0:  # ring on the views counter (32k, right side of the counters row)
        x = CX() - 575 + 1150 * 0.925; y = bottom - 40 * sc
        d.ellipse(P(x - 120, y - 60, x + 120, y + 60), outline=AMBER + (int(255 * k),), width=8 * S)
        text(d, (CX(), bottom + 120), "32,000 people saw it", 66, (255, 255, 255), "Black", anchor="mm", a=k)
    chip(d, t, 6.6, "…and the comments got heated 🔥".replace(" 🔥", ""), bottom + 230, RED, 50)

def sc_split(d, t):  # V02
    for i, (s, col, ts, mark) in enumerate((("NAILED IT", GREEN, 0.1, "ok"), ("HALF TRUE", WARN, 1.2, "warn"))):
        a = ramp(t, ts, 0.35)
        if a <= 0: continue
        x = CX() + (i * 2 - 1) * 400; y = 330
        d.rounded_rectangle(P(x - 300, y - 80, x + 300, y + 80), radius=40 * S, fill=col + (int(55 * a),), outline=col + (int(255 * a),), width=5 * S)
        text(d, (x + 30, y), s, 62, (255, 255, 255), "Black", anchor="mm", a=a)
        if mark == "ok": check(d, x - 220, y, a, r=34)
        else: text(d, (x - 220, y), "!", 70, col, "Black", anchor="mm", a=a)
    qcard(d, t, "Can you give a taste a number?", 3.0, VIEWER, top=560)
    if t > 5.8: stamp(d, CX() + 560, 900, "?", ramp(t, 5.8, 0.3), AMBER, 8, 70)

def sc_loop(d, t):  # V03
    a = ramp(t, 0.3, 0.4); r = 190 + 10 * math.sin(t * 3) * a
    d.ellipse(P(CX() - r, 500 - r, CX() + r, 500 + r), fill=AMBER + (int(60 * a),), outline=AMBER + (int(255 * a),), width=8 * S)
    text(d, (CX(), 500), "80+", 150, (255, 255, 255), "Black", anchor="mm", a=a)
    text(d, (CX() + 230, 330), "?", 140, AMBER, "Black", anchor="mm", a=ramp(t, 0.9, 0.3))
    chip(d, t, 1.6, "answered with your comments", 830, AMBER, 50)

def sc_sameness(d, t):  # V05
    qcard(d, t, "Commercial coffee is built for sameness.", 0.3, VIEWER, top=170)
    two_badges(d, t, "SAMENESS", "WHERE IT CAME FROM", 2.7, 4.8, 700)
    text(d, (CX() - 420, 830), "commercial", 46, CREAM, "Bold", anchor="mm", a=ramp(t, 2.7, 0.4))
    text(d, (CX() + 420, 830), "specialty", 46, CREAM, "Bold", anchor="mm", a=ramp(t, 4.8, 0.4))

def sc_commercial(d, t):  # V06
    heading(d, t, "COMMERCIAL COFFEE", 0.0, CREAM)
    for i, (s, ts) in enumerate((("big volume", 1.0), ("good price", 2.2), ("same taste every time", 3.3))):
        chip_x = CX() + (i - 1) * 560; a = ramp(t, ts, 0.35)
        text(d, (chip_x, 260), s, 50, (255, 255, 255), "Black", anchor="mm", a=a)
    rnd = random.Random(4); a = ramp(t, 4.6, 0.4)
    for k in range(9):  # many farms
        x, y = 260 + (k % 3) * 110, 520 + (k // 3) * 110
        d.ellipse(P(x - 34, y - 34, x + 34, y + 34), fill=mix(GBEAN, (120, 80, 40), rnd.random()) + (int(255 * a),))
    text(d, (370, 860), "many farms", 46, CREAM, "Bold", anchor="mm", a=a)
    text(d, (640, 630), "→", 80, AMBER, "Black", anchor="mm", a=ramp(t, 5.3, 0.3))
    a2 = ramp(t, 5.3, 0.4); d.ellipse(P(760, 520, 980, 740), fill=mix((150, 100, 60), (70, 40, 22), ease((t - 5.8) / 1.0)) + (int(255 * a2),), outline=CREAM + (int(255 * a2),), width=4 * S)
    text(d, (870, 860), "blend · darker roast", 46, CREAM, "Bold", anchor="mm", a=a2)
    text(d, (1100, 630), "→", 80, AMBER, "Black", anchor="mm", a=ramp(t, 7.4, 0.3))
    for k in range(3): bag(d, 1300 + k * 190, 630, ramp(t, 7.5 + 0.1 * k, 0.3), GREY, "SAME", 1.0)
    text(d, (1490, 860), "every bag tastes the same", 46, CREAM, "Bold", anchor="mm", a=ramp(t, 7.5, 0.4))

def sc_specialty(d, t):  # V07
    heading(d, t, "SPECIALTY COFFEE", 0.0)
    flow(d, t, [("FARM", 0.5), ("RIPE CHERRIES", 2.0), ("CAREFUL PROCESSING", 3.0), ("KNOWN FARM OR LOT", 4.2), ("ROAST TO SHOW ORIGIN", 5.6), ("CUP", 6.6)], 560, sz=40)
    chip(d, t, 6.8, "ecology · harvest · processing · appearance · cup: a viewer's 5 factors", 880, AMBER, 38)

def sc_notbad(d, t):  # V08
    k = ramp(t, 0.3, 0.35); text(d, (CX(), 300), "GOOD vs BAD", 90, (235, 200, 190), "Black", anchor="mm", a=k)
    if t > 0.9:
        w = ca.font(90, "Black").getlength("GOOD vs BAD") / S; kk = ease((t - 0.9) / 0.4)
        d.line(P(CX() - w / 2, 302, CX() - w / 2 + w * kk, 302), fill=RED + (255,), width=10 * S)
    two_badges(d, t, "CONSISTENT", "DISTINCTIVE", 2.0, 3.3, 620)

def sc_eighty(d, t):  # V09
    heading(d, t, "THE 80-POINT RULE", 0.0)
    chip(d, t, 0.6, "\"80 points or above\" · many of you", 230, GREEN, 44)
    k = 0.86 * ease((t - 2.8) / 2.2)
    scorebar(d, t, 260, 560, 1400, k, ramp(t, 2.0, 0.4), ramp(t, 5.5, 0.35))
    text(d, (CX(), 860), "80+ out of 100  =  SPECIALTY", 72, AMBER, "Black", anchor="mm", a=ramp(t, 7.1, 0.4))

def sc_green(d, t):  # V10
    heading(d, t, "THE GREEN BEANS ARE CHECKED FIRST", 1.8)
    rnd = random.Random(7); a = ramp(t, 3.8, 0.4)
    for k in range(36):
        x, y = 420 + (k % 9) * 70 + rnd.uniform(-8, 8), 420 + (k // 9) * 80 + rnd.uniform(-8, 8)
        bean(d, x, y, a, GBEAN, 30, rnd.randint(0, 180))
    text(d, (700, 790), "350 g sample", 54, (255, 255, 255), "Black", anchor="mm", a=a)
    for i, (lab, col, ts) in enumerate((("black bean", (75, 62, 55), 5.6), ("sour bean", (150, 90, 50), 6.4))):
        x = 1180; y = 380 + i * 150; q = ramp(t, ts, 0.35)
        bean(d, x, y, q, col, 40, 30, "x"); text(d, (x + 90, y), lab, 48, (235, 200, 190), "Black", anchor="lm", a=q)
    text(d, (1180, 720), "0 serious defects", 56, GREEN, "Black", anchor="lm", a=ramp(t, 5.7, 0.35))
    text(d, (1180, 810), "only a few small ones (≤ 5)", 46, (255, 255, 255), "ExtraBold", anchor="lm", a=ramp(t, 8.2, 0.35))

def sc_coe(d, t):  # V11
    qcard(d, t, "Specialty coffee is graded by… the Cup of Excellence.", 0.3, VIEWER, top=150)
    stamp(d, CX() + 640, 470, "MIX-UP", ramp(t, 3.3, 0.3), WARN, 8, 54)
    a = ramp(t, 4.4, 0.4)
    if a > 0:  # trophy
        x, y = CX() - 420, 640
        d.chord(P(x - 110, y - 160, x + 110, y + 60), 0, 180, fill=AMBER + (int(255 * a),)); d.rectangle(P(x - 110, y - 60, x + 110, y - 50), fill=AMBER + (int(255 * a),))
        d.rectangle(P(x - 20, y + 50, x + 20, y + 120), fill=AMBER + (int(255 * a),)); d.rounded_rectangle(P(x - 90, y + 120, x + 90, y + 160), radius=10 * S, fill=AMBER + (int(255 * a),))
        text(d, (CX() - 200, 600), "a COMPETITION", 66, AMBER, "Black", anchor="lm", a=a)
        text(d, (CX() - 200, 690), "for a country's very best lots", 50, (255, 255, 255), "ExtraBold", anchor="lm", a=a)
    chip(d, t, 8.1, "most specialty coffee never enters it", 920, CREAM, 46)

def sc_update(d, t):  # V12
    heading(d, t, "A QUICK UPDATE", 0.0, BLUE)
    for i, (title, sub, ts, col) in enumerate((("CLASSIC SYSTEM", "one score · 80+", 1.1, AMBER), ("NEWER SYSTEM", "describes coffee in more detail", 3.4, BLUE))):
        a = ramp(t, ts, 0.4)
        if a <= 0: continue
        x = CX() + (i * 2 - 1) * 430; y = 520
        d.rounded_rectangle(P(x - 360, y - 170, x + 360, y + 170), radius=30 * S, fill=col + (int(40 * a),), outline=col + (int(255 * a),), width=5 * S)
        text(d, (x, y - 50), title, 58, col, "Black", anchor="mm", a=a); text(d, (x, y + 50), sub, 44, (255, 255, 255), "ExtraBold", anchor="mm", a=a)
    text(d, (CX(), 520), "→", 80, AMBER, "Black", anchor="mm", a=ramp(t, 3.4, 0.3))
    chip(d, t, 6.9, "you'll still hear \"80+\" everywhere", 860, AMBER, 48)

def sc_question(d, t):  # V13
    qcard(d, t, "Coffee that tastes like coffee is commercial coffee… Can you give a taste a number?", 1.2, VIEWER, top=200)
    k = ramp(t, 5.6, 0.3)
    if k > 0:
        r = 110 + 12 * math.sin((t - 5.6) * 6)
        d.ellipse(P(CX() - r, 800 - r, CX() + r, 800 + r), fill=AMBER + (int(255 * k),))
        text(d, (CX(), 800), "?", 150, INK, "Black", anchor="mm", a=k)

def sc_cupping(d, t):  # V14
    heading(d, t, "A CUPPING SCORE", 0.0)
    k = ramp(t, 2.0, 0.35); s = "\"do I like it?\""; text(d, (CX(), 230), s, 56, (235, 200, 190), "Black", anchor="mm", a=k)
    if t > 2.6:
        w = ca.font(56, "Black").getlength(s) / S; kk = ease((t - 2.6) / 0.4)
        d.line(P(CX() - w / 2, 232, CX() - w / 2 + w * kk, 232), fill=RED + (255,), width=8 * S)
    for i, (s, ts) in enumerate((("same recipe", 4.5), ("same water", 5.6), ("same timing", 6.6))):
        a = ramp(t, ts, 0.35); x = CX() + (i - 1) * 520
        if a > 0:
            w = ca.font(48, "Black").getlength(s) / S + 70
            d.rounded_rectangle(P(x - w / 2, 330, x + w / 2, 410), radius=40 * S, fill=BLUE + (int(60 * a),), outline=BLUE + (int(255 * a),), width=4 * S)
            text(d, (x, 370), s, 48, (255, 255, 255), "Black", anchor="mm", a=a)
    a = ramp(t, 8.3, 0.4)
    if a > 0:
        d.rounded_rectangle(P(CX() - 520, 470, CX() + 520, 1010), radius=24 * S, fill=CARD + (int(245 * a),))
        text(d, (CX() - 470, 520), "SCORE SHEET", 40, (120, 90, 60), "Black", anchor="lm", a=a)
    for i, (s, ts) in enumerate((("aroma", 8.6), ("acidity", 9.4), ("sweetness", 10.0), ("body", 10.7), ("aftertaste", 11.6), ("defects", 12.3))):
        q = ramp(t, ts, 0.3); y = 600 + i * 66
        if q <= 0: continue
        text(d, (CX() - 460, y), s, 46, INK if s != "defects" else RED, "Black", anchor="lm", a=q)
        for j in range(10):
            x = CX() + 30 + j * 44; on = j < (7 if s != "defects" else 0)
            d.ellipse(P(x - 14, y - 14, x + 14, y + 14), fill=(AMBER if on else (220, 205, 180)) + (int(255 * q),))

def sc_qgrader(d, t):  # V15
    k = ease((t - 0.4) / 1.8)
    for i, (s0, s1) in enumerate(((80, 84), (88, 85), (83, 84))):
        x = CX() + (i - 1) * 380; a = ramp(t, 0.2 + 0.15 * i, 0.4)
        d.ellipse(P(x - 60, 300 - 60, x + 60, 300 + 60), fill=CREAM + (int(255 * a),)); d.rounded_rectangle(P(x - 90, 370, x + 90, 520), radius=50 * S, fill=CREAM + (int(255 * a),))
        text(d, (x, 610), f"{round(s0 + (s1 - s0) * k)}", 90, AMBER, "Black", anchor="mm", a=a)
    badge(d, t, 2.4, "Q GRADER · a certified coffee taster", 750, AMBER)
    chip(d, t, 5.0, "a shared language", 860, GREEN, 50)
    text(d, (CX(), 960), "like judges at a wine competition", 46, CREAM, "ExtraBold", anchor="mm", a=ramp(t, 7.2, 0.4))

def sc_flavours(d, t):  # V16
    heading(d, t, "SPECIALTY ≠ ONLY FRUITY", 0.0)
    for i, (s, col, ts) in enumerate((("chocolate", (120, 70, 40), 2.1), ("nuts", (170, 120, 70), 2.4), ("caramel", (200, 140, 60), 2.7), ("berry", (170, 50, 80), 3.3), ("floral", (180, 120, 200), 3.6))):
        a = ramp(t, ts, 0.3); x = CX() + (i - 2) * 330
        if a <= 0: continue
        d.rounded_rectangle(P(x - 150, 330, x + 150, 430), radius=50 * S, fill=col + (int(255 * a),))
        text(d, (x, 380), s, 46, (255, 255, 255), "Black", anchor="mm", a=a); check(d, x, 480, a, r=26)
    text(d, (CX(), 670), "SPECIALTY = QUALITY + NO SERIOUS DEFECTS", 64, AMBER, "Black", anchor="mm", a=ramp(t, 5.2, 0.4))
    text(d, (CX(), 790), "not one kind of flavour", 56, (255, 255, 255), "ExtraBold", anchor="mm", a=ramp(t, 8.0, 0.4))

def sc_factcheck(d, t):  # V17
    stamp(d, CX(), 540, "FACT CHECK", ramp(t, 0.1, 0.3), RED, -5, 110)

def sc_robusta(d, t):  # V18
    qcard(d, t, "Robusta has 200% caffeine.", 0.3, VIEWER, top=150)
    for i, (lab, mult, ts, col) in enumerate((("ARABICA", 1.0, 2.9, GBEAN), ("ROBUSTA", 2.0, 3.9, (190, 160, 90)))):
        a = ramp(t, ts, 0.4); y = 580 + i * 170
        if a <= 0: continue
        bean(d, 360, y, a, col, 46, 25)
        text(d, (450, y), lab, 56, (255, 255, 255), "Black", anchor="lm", a=a)
        k = ease((t - ts) / 0.9); d.rounded_rectangle(P(800, y - 34, 800 + 330 * mult * k, y + 34), radius=34 * S, fill=AMBER + (int(255 * a),))
        text(d, (820 + 330 * mult * k + 20, y), "1×" if mult == 1 else "~2× caffeine", 52, AMBER, "Black", anchor="lm", a=a)
    chip(d, t, 4.7, "double, not triple", 940, GREEN, 50)

def sc_fine(d, t):  # V19
    bean(d, CX() - 520, 520, ramp(t, 0.2, 0.4), (190, 160, 90), 90, 25)
    text(d, (CX() - 300, 440), "ROBUSTA", 80, (255, 255, 255), "Black", anchor="lm", a=ramp(t, 0.2, 0.4))
    text(d, (CX() - 300, 540), "≠ automatically commercial", 56, (235, 200, 190), "Black", anchor="lm", a=ramp(t, 0.8, 0.4))
    badge(d, t, 2.6, "FINE ROBUSTA · graded with its own quality system", 720, AMBER)
    chip(d, t, 4.3, "a viewer shared robusta from Dak Lak, Vietnam", 860, GREEN, 46)

def sc_mould(d, t):  # V20
    heading(d, t, "MOULD IN CHEAP COFFEE?", 0.0)
    rnd = random.Random(2)
    a = ramp(t, 0.6, 0.4)
    d.rounded_rectangle(P(200, 420, 760, 520), radius=14 * S, fill=(120, 95, 70, int(255 * a)))
    for k in range(14): bean(d, 240 + k * 38, 400, a, (190, 120, 60), 20, rnd.randint(0, 180))
    text(d, (480, 580), "badly dried or stored", 46, CREAM, "Bold", anchor="mm", a=a)
    q = ramp(t, 2.4, 0.4)
    for k in range(10):
        x, y = 260 + rnd.random() * 440, 380 + rnd.random() * 40
        d.ellipse(P(x - 14, y - 14, x + 14, y + 14), fill=(120, 150, 110, int(200 * q)))
    if q > 0: cross(d, 800, 400, q, r=40)
    text(d, (980, 380), "one reason beans are", 50, (255, 255, 255), "ExtraBold", anchor="lm", a=ramp(t, 4.6, 0.4))
    text(d, (980, 450), "graded for defects", 50, (255, 255, 255), "ExtraBold", anchor="lm", a=ramp(t, 4.6, 0.4))
    s = ramp(t, 7.4, 0.4)
    if s > 0:
        x, y = 560, 790
        d.polygon([tuple(P(*p)) for p in [(x - 80, y - 90), (x + 80, y - 90), (x + 80, y + 10), (x, y + 90), (x - 80, y + 10)]], fill=GREEN + (int(255 * s),))
        check(d, x, y - 10, s, (255, 255, 255), r=34)
        text(d, (x + 140, y - 30), "food-safety limits for coffee on sale", 52, (255, 255, 255), "Black", anchor="lm", a=s)
        text(d, (x + 140, y + 40), "in many countries", 44, CREAM, "Bold", anchor="lm", a=s)
    chip(d, t, 10.3, "cheap ≠ unsafe", 980, GREEN, 54)

def sc_milk(d, t):  # V21
    qcard(d, t, "Real specialty coffee: no milk, no sugar.", 0.3, VIEWER, top=150)
    text(d, (CX(), 560), "IT'S YOUR CUP", 90, AMBER, "Black", anchor="mm", a=ramp(t, 2.9, 0.35))
    tips(d, t, [("1. Taste it black first", 3.8, True), ("2. Then drink it your way", 5.0, True)], 720, gap=110, sz=58)

def sc_dark(d, t):  # V22
    qcard(d, t, "Commercial coffee is roasted dark to hide its flaws.", 0.3, VIEWER, top=150)
    stamp(d, CX() - 450, 640, "SOMETIMES, YES", ramp(t, 3.7, 0.3), WARN, -4, 54)
    text(d, (CX() - 450, 780), "a dark roast can cover defects", 46, (255, 255, 255), "ExtraBold", anchor="mm", a=ramp(t, 5.0, 0.4))
    text(d, (CX() + 450, 640), "not every dark roast", 54, (255, 255, 255), "Black", anchor="mm", a=ramp(t, 6.9, 0.4))
    text(d, (CX() + 450, 710), "is hiding something", 54, (255, 255, 255), "Black", anchor="mm", a=ramp(t, 6.9, 0.4))
    chip(d, t, 9.0, "many people simply love that taste ❤".replace(" ❤", ""), 900, RED, 50)

def sc_owner(d, t):  # V23
    qcard(d, t, "One isn't necessarily better than the other.", 0.3, "A CAFÉ OWNER WROTE", top=150)
    tips(d, t, [("Know your customers", 2.5, True), ("Choose the right beans", 4.5, True), ("Prepare them well", 6.1, True)], 560, gap=120, sz=62)

def sc_relation(d, t):  # V25
    heading(d, t, "RELATIONSHIPS MATTER", 0.0)
    a = ramp(t, 0.5, 0.4)
    for x, s, col in ((CX() - 520, "BUYER", BLUE), (CX() + 520, "FARM", GREEN)):
        d.ellipse(P(x - 130, 520 - 130, x + 130, 520 + 130), fill=col + (int(60 * a),), outline=col + (int(255 * a),), width=6 * S)
        text(d, (x, 520), s, 60, (255, 255, 255), "Black", anchor="mm", a=a)
    if a > 0:
        ph = (t * 0.6) % 1
        d.arc(P(CX() - 400, 360, CX() + 400, 680), 200, 340, fill=AMBER + (int(200 * a),), width=6 * S)
        d.arc(P(CX() - 400, 360, CX() + 400, 680), 20, 160, fill=AMBER + (int(200 * a),), width=6 * S)
        x = CX() - 400 + 800 * ph; d.ellipse(P(x - 16, 420 - 16, x + 16, 420 + 16), fill=AMBER + (int(255 * a),))
    text(d, (CX(), 520), "year after year", 54, CREAM, "Black", anchor="mm", a=ramp(t, 2.4, 0.4))
    badge(d, t, 5.7, "TRACEABILITY", 860, AMBER)

def sc_recap(d, t):  # V26
    heading(d, t, "QUICK RECAP", 0.0)
    for i, (title, col, items, ts) in enumerate((("COMMERCIAL", GREY, [("volume", 1.0), ("price", 1.4), ("same taste every time", 1.9)], 0.9),
                                                  ("SPECIALTY", AMBER, [("graded beans", 4.4), ("80 points or more", 5.2), ("almost no defects", 6.0), ("a known origin", 7.0)], 4.3))):
        a = ramp(t, ts, 0.4)
        if a <= 0: continue
        x = CX() + (i * 2 - 1) * 440
        d.rounded_rectangle(P(x - 400, 210, x + 400, 860), radius=30 * S, fill=col + (int(35 * a),), outline=col + (int(255 * a),), width=5 * S)
        text(d, (x, 290), title, 60, col, "Black", anchor="mm", a=a)
        for j, (s, tt) in enumerate(items):
            k = ramp(t, tt, 0.35)
            check(d, x - 300, 420 + j * 115, k, col if i else (200, 200, 205), r=26); text(d, (x - 250, 420 + j * 115), s, 50, (255, 255, 255), "ExtraBold", anchor="lm", a=k)
    chip(d, t, 9.3, "BOTH HAVE A PLACE", 960, GREEN, 54)

DUR = [8.18, 7.63, 4.34, 9.17, 7.18, 8.86, 7.68, 4.68, 8.88, 11.05, 9.93, 9.04, 7.08, 13.64, 8.70, 9.20, 1.49, 7.26, 8.07, 12.54, 7.52, 10.53, 8.20, 5.12, 7.99, 10.27, 9.17, 6.40]
def D(i): return round(DUR[i] + 1.4, 1)
SCENES = {
    "s_post": (sc_post, D(0)), "s_split": (sc_split, D(1)), "s_loop": (sc_loop, D(2)), "s_sameness": (sc_sameness, D(4)),
    "s_commercial": (sc_commercial, D(5)), "s_specialty": (sc_specialty, D(6)), "s_notbad": (sc_notbad, D(7)), "s_eighty": (sc_eighty, D(8)),
    "s_green": (sc_green, D(9)), "s_coe": (sc_coe, D(10)), "s_update": (sc_update, D(11)), "s_question": (sc_question, D(12)),
    "s_cupping": (sc_cupping, D(13)), "s_qgrader": (sc_qgrader, D(14)), "s_flavours": (sc_flavours, D(15)), "s_factcheck": (sc_factcheck, 3.4),
    "s_robusta": (sc_robusta, D(17)), "s_fine": (sc_fine, D(18)), "s_mould": (sc_mould, D(19)), "s_milk": (sc_milk, D(20)),
    "s_dark": (sc_dark, D(21)), "s_owner": (sc_owner, D(22)), "s_relation": (sc_relation, D(24)), "s_recap": (sc_recap, D(25)),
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
