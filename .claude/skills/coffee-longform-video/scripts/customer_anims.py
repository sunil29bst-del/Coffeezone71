#!/usr/bin/env python3
"""Animated explainers for Coffee Zone · Barista Academy Ep. 6: customer connection (SOLAS) and difficult customers (HEART).
Same look as cup_anims.py; builds on interview_anims.py (qcard, tips, compare, bubble, chip, heading, wrap).

Usage: python3 customer_anims.py <out_dir> [name ...]   |   python3 customer_anims.py <out_dir> --stills [name ...]

New pieces: person() (a simple bust with a smile / flat / frown face, optional cloud), tiles() (letter tiles such as
S·O·L·A·S with a word under each, lighting up on cue), heart_blocks() (a heart split into H·E·A·R·T blocks),
heart() shape, say() (a speech bubble from a person). Customers are always drawn figures, never real faces.
Times are seconds from the start of the voice line (list lines use the pauses measured in the audio).
"""
import math, os, sys
from multiprocessing import Pool
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cup_anims as ca
from cup_anims import P, ramp, ease, mix, text, AMBER, CREAM, RED, GREEN, ESP, MILK, FOAM
from workflow_anims import check, cross, ticket
from interview_anims import CARD, INK, CX, wrap, heading, chip, tips, compare, bubble

S = ca.S
BLUE = (100, 160, 230); GREY = (120, 112, 104); GOLD = (255, 200, 60)
SOLAS = [("S", "SMILE"), ("O", "OFFER A GREETING"), ("L", "LEARN ORDER & NAME"), ("A", "ASSUME THE BEST"), ("S", "SAY THANK YOU")]
HEART = [("H", "HEAR"), ("E", "EMPATHIZE"), ("A", "APOLOGIZE"), ("R", "RESOLVE"), ("T", "THANK")]
HCOL = [(226, 60, 50), (232, 90, 60), (238, 120, 60), (242, 150, 50), (242, 175, 40)]

# ---------------- pieces ----------------
def person(d, x, y, a, col=CREAM, sc=1.0, face="flat", apron=None, cloud=0.0):
    """bust: shoulders + head; y = shoulder line"""
    if a <= 0: return
    al = int(255 * a)
    body = (90, 80, 72) if apron is None else apron
    d.rounded_rectangle(P(x - 95 * sc, y, x + 95 * sc, y + 150 * sc), radius=int(70 * sc * S), fill=body + (al,))
    d.ellipse(P(x - 58 * sc, y - 120 * sc, x + 58 * sc, y + 4 * sc), fill=col + (al,))
    ink = (50, 32, 20, al)
    for ex in (-20, 20): d.ellipse(P(x + ex * sc - 6 * sc, y - 72 * sc, x + ex * sc + 6 * sc, y - 60 * sc), fill=ink)
    if face == "smile": d.arc(P(x - 24 * sc, y - 58 * sc, x + 24 * sc, y - 22 * sc), 20, 160, fill=ink, width=int(5 * sc * S))
    elif face == "frown": d.arc(P(x - 22 * sc, y - 40 * sc, x + 22 * sc, y - 12 * sc), 200, 340, fill=ink, width=int(5 * sc * S))
    else: d.line(P(x - 16 * sc, y - 36 * sc, x + 16 * sc, y - 36 * sc), fill=ink, width=int(5 * sc * S))
    if cloud > 0:
        ca_ = int(255 * a * cloud); cy = y - 190 * sc
        for dx, r in ((-50, 40), (0, 55), (50, 40), (-20, 35), (25, 38)):
            d.ellipse(P(x + dx * sc - r * sc, cy - r * sc * .8, x + dx * sc + r * sc, cy + r * sc * .8), fill=(100, 100, 110, ca_))

def say(d, t, t0, x, y, s, col=CARD, edge=AMBER, sz=44, w=560, tail="down", ink=INK):
    """speech bubble centred at x, bottom edge at y"""
    a = ramp(t, t0, 0.35)
    if a <= 0: return
    lines = wrap(s, sz, w - 70); h = len(lines) * sz * 1.25 + 56; y0 = y - h + (1 - a) * 14
    d.rounded_rectangle(P(x - w / 2, y0, x + w / 2, y0 + h), radius=34 * S, fill=col + (int(245 * a),), outline=edge + (int(255 * a),), width=5 * S)
    if tail == "down":
        d.polygon([tuple(P(*p)) for p in [(x - 60, y0 + h - 3), (x - 10, y0 + h - 3), (x - 80, y0 + h + 50)]], fill=col + (int(245 * a),))
    for k, ln in enumerate(lines):
        text(d, (x, y0 + 28 + sz * 0.6 + k * sz * 1.25), ln, sz, ink, "ExtraBold", anchor="mm", a=a)

def heart(d, cx, cy, r, fill):
    pts = []
    for i in range(80):
        th = 2 * math.pi * i / 80
        hx = 16 * math.sin(th) ** 3; hy = -(13 * math.cos(th) - 5 * math.cos(2 * th) - 2 * math.cos(3 * th) - math.cos(4 * th))
        pts.append(tuple(P(cx + hx * r / 16, cy + hy * r / 16)))
    d.polygon(pts, fill=fill)

def tiles(d, t, letters, shows, y, active=None, lit=None, size=150, gap=40, cols=None, words=True, wsz=30, cx=None):
    """letter tiles; shows[i] = appear time; active = index glowing now; lit[i] = time it turns green-ticked"""
    n = len(letters); cx = CX() if cx is None else cx; tot = n * size + (n - 1) * gap
    for i, (L, wd) in enumerate(letters):
        a = ramp(t, shows[i], 0.35)
        if a <= 0: continue
        x = cx - tot / 2 + i * (size + gap) + size / 2; yy = y + (1 - a) * -40
        col = (cols or [AMBER] * n)[i]
        on = active == i; k = ramp(t, lit[i], 0.3) if lit else 0
        sc = 1.12 if on else 1.0; hs = size / 2 * sc
        fill = mix(col, GREEN, k) if k else col
        dim = 0.45 if (active is not None and not on and not k) else 1
        d.rounded_rectangle(P(x - hs, yy - hs, x + hs, yy + hs), radius=int(22 * S), fill=fill + (int(255 * a * dim),),
                            outline=(255, 255, 255, int(255 * a * (1 if on else 0))), width=6 * S)
        text(d, (x, yy + 4), L, int(size * 0.62), (255, 255, 255), "Black", anchor="mm", a=a * dim)
        if words:
            for j, ln in enumerate(wrap(wd, wsz, size + gap - 6)):
                text(d, (x, yy + hs + 34 + j * wsz * 1.15), ln, wsz, CREAM if not on else (255, 255, 255), "ExtraBold", anchor="mm", a=a * dim)
        if k: check(d, x + hs - 6, yy - hs + 6, k, r=22)

def heart_blocks(d, t, shows, y, active=None, lit=None, size=150, words=True, cx=None, gap=30):
    tiles(d, t, HEART, shows, y, active, lit, size, gap, HCOL, words, cx=cx)

def figure_walk(d, x, y, a, col, sc=0.7, face="flat"):
    person(d, x, y, a, col=col, sc=sc, face=face)

# ---------------- scenes ----------------
def sc_hook(d, t):  # V01
    heading(d, t, "SAME LATTE", 0.0)
    for i, (x, warm, t0) in enumerate(((CX() - 400, False, 0.3), (CX() + 400, True, 0.5))):
        ca.cup(d, t, x, 760, 300, 270, 200, [(0.25, ESP, "liquid", t0, 0.01), (0.55, MILK, "liquid", t0, 0.01), (0.14, FOAM, "foam", t0, 0.01)],
               appear=t0, handle=True, glass=False)
        if not warm:
            a = ramp(t, 2.2, 0.4); text(d, (x, 830), "no eye contact", 40, (200, 190, 180), "Bold", anchor="ma", a=a)
            cross(d, x, 940, ramp(t, 3.6, 0.3), r=40)
            text(d, (x, 1000), "never comes back", 38, (255, 205, 195), "ExtraBold", anchor="ma", a=ramp(t, 3.7, 0.3))
        else:
            say(d, t, 2.3, x + 90, 400, "Thanks, Sara! Enjoy!", sz=40, w=460)
            a = ramp(t, 2.5, 0.4)
            if a > 0: heart(d, x + 150, 520, 40 * ease(a), RED + (int(255 * a),))
            text(d, (x, 830), "a smile + her name", 40, (255, 255, 255), "Bold", anchor="ma", a=ramp(t, 2.3, 0.4))
            check(d, x, 940, ramp(t, 2.0, 0.3), r=40)
            text(d, (x, 1000), "back tomorrow", 38, (200, 255, 215), "ExtraBold", anchor="ma", a=ramp(t, 2.1, 0.3))

def sc_thirty(d, t):  # V02
    cx, cy, r = CX(), 500, 230
    a = ramp(t, 0.1, 0.4)
    d.ellipse(P(cx - r, cy - r, cx + r, cy + r), outline=(80, 60, 45, int(255 * a)), width=22 * S)
    k = ease((t - 0.3) / 2.6)
    if k > 0: d.arc(P(cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * k, fill=AMBER + (255,), width=22 * S)
    ca.cup(d, t, cx, cy + 110, 200, 180, 130, [(0.3, ESP, "liquid", 0, 0.01), (0.5, MILK, "liquid", 0, 0.01), (0.14, FOAM, "foam", 0, 0.01)], appear=0.1, handle=True, glass=False)
    text(d, (cx, cy - 175), f"{int(30 * min(1, max(0, k))):d} s", 64, AMBER, "Black", anchor="mm", a=a)
    text(d, (cx, 860), "NOT THE COFFEE.", 60, (235, 200, 190), "Black", anchor="mm", a=ramp(t, 0.6, 0.4))
    text(d, (cx, 950), "THE 30 SECONDS AROUND IT.", 64, (255, 255, 255), "Black", anchor="mm", a=ramp(t, 1.8, 0.4))

def sc_models(d, t):  # V03
    heading(d, t, "TWO MODELS FROM MY BAR", 0.0)
    a = ramp(t, 3.2, 0.4)
    text(d, (CX() - 430, 300), "CONNECT", 44, CREAM, "Black", anchor="mm", a=a)
    tiles(d, t, SOLAS, [3.2 + i * 0.12 for i in range(5)], 450, size=120, gap=18, words=False, cx=CX() - 430)
    text(d, (CX() - 430, 580), "with every customer", 38, CREAM, "Bold", anchor="mm", a=a)
    a = ramp(t, 6.2, 0.4)
    text(d, (CX() + 430, 300), "RECOVER", 44, CREAM, "Black", anchor="mm", a=a)
    heart_blocks(d, t, [6.2 + i * 0.12 for i in range(5)], 450, size=120, words=False, cx=CX() + 430)
    text(d, (CX() + 430, 580), "when a customer is upset", 38, CREAM, "Bold", anchor="mm", a=a)
    k = ramp(t, 8.3, 0.4)
    if k > 0:
        x = CX() + 430 + 2 * 150; y = 450
        d.ellipse(P(x - 48, y - 230, x + 48, y - 134), fill=GOLD + (int(255 * k),))
        text(d, (x, y - 182), "?", 70, (40, 24, 10), "Black", anchor="mm", a=k)
        text(d, (CX(), 760), "STAY FOR THE LAST STEP", 56, GOLD, "Black", anchor="mm", a=ramp(t, 8.6, 0.4))
        text(d, (CX(), 840), "the one most baristas forget", 40, CREAM, "Bold", anchor="mm", a=ramp(t, 9.0, 0.4))

def sc_genuine(d, t):  # V05
    compare(d, t, "A forced smile", "A real one", 2.9, 3.6)
    chip(d, t, 4.9, "REMINDERS, NOT A SCRIPT", 930, AMBER, 50)

def sc_solas(d, t):  # V06
    heading(d, t, "SOLAS", 0.0)
    text(d, (CX(), 200), "5 steps to connect with every customer", 40, CREAM, "Bold", anchor="ma", a=ramp(t, 0.3, 0.4))
    sh = [1.6, 3.0, 5.1, 7.5, 9.35]
    act = max([i for i, s in enumerate(sh) if t >= s], default=None)
    tiles(d, t, SOLAS, sh, 520, active=act, size=210, gap=120, wsz=34)

def sc_greet(d, t):  # V08
    heading(d, t, "O · OFFER A FRIENDLY GREETING", 0.0)
    person(d, CX() - 420, 720, ramp(t, 0.2, 0.4), CREAM, 1.2, "flat", apron=(30, 28, 26))
    say(d, t, 4.6, CX() - 420, 520, "Next!", col=(255, 235, 232), edge=RED, sz=60, w=320)
    cross(d, CX() - 420, 970, ramp(t, 5.2, 0.3), r=40)
    person(d, CX() + 420, 720, ramp(t, 0.4, 0.4), CREAM, 1.2, "smile", apron=(30, 28, 26))
    say(d, t, 2.2, CX() + 420, 520, "Good morning! How's your day going?", edge=GREEN, sz=44, w=560)
    check(d, CX() + 420, 970, ramp(t, 3.4, 0.3), r=40)

def sc_name(d, t):  # V09
    heading(d, t, "L · LEARN THEIR ORDER & NAME", 0.0)
    a = ramp(t, 1.3, 0.45); x0, y0, w, h = CX() - 420, 300, 840, 420
    if a > 0:
        yy = y0 + (1 - a) * 30
        d.rounded_rectangle(P(x0, yy, x0 + w, yy + h), radius=30 * S, fill=CARD + (int(245 * a),), outline=AMBER + (int(255 * a),), width=6 * S)
        text(d, (x0 + 50, yy + 50), "REGULAR", 34, (150, 110, 70), "Black", a=a)
        text(d, (x0 + 50, yy + 110), "AHMED", 96, INK, "Black", a=a)
        text(d, (x0 + 50, yy + 250), "Oat latte · extra hot", 54, INK, "ExtraBold", a=ramp(t, 3.0, 0.4))
        k = ramp(t, 3.6, 0.3); check(d, x0 + w - 80, yy + 80, k, r=40)
        text(d, (x0 + w - 130, yy + 80), "REMEMBERED", 34, GREEN, "Black", anchor="rm", a=k)
    say(d, t, 3.0, CX(), 960, "\u201cOat latte, extra hot, right, Ahmed?\u201d", sz=46, w=900, edge=GREEN)

def sc_repeat(d, t):  # V10
    heading(d, t, "REPEAT IT BACK", 0.0)
    a = ramp(t, 0.4, 0.4); x, y, w, h = CX() - 250, 330, 500, 520
    if a > 0:
        d.rounded_rectangle(P(x, y, x + w, y + h), radius=16 * S, fill=(250, 246, 236, int(255 * a)), outline=(200, 190, 170, int(255 * a)), width=4 * S)
        text(d, (x + w / 2, y + 60), "ORDER · AHMED", 40, INK, "Black", anchor="mm", a=a)
        text(d, (x + 50, y + 160), "Latte · large", 46, INK, "ExtraBold", a=a)
        k = ramp(t, 3.6, 0.3)
        text(d, (x + 50, y + 250), "Whole milk", 46, mix(INK, (160, 150, 140), k), "ExtraBold", a=a)
        if k: d.line(P(x + 50, y + 278, x + 50 + 270 * k, y + 278), fill=RED + (255,), width=6 * S)
        text(d, (x + 50, y + 330), "Oat milk", 46, (30, 130, 70), "ExtraBold", a=ramp(t, 4.0, 0.3))
        text(d, (x + 50, y + 420), "Extra hot", 46, INK, "ExtraBold", a=a)
    say(d, t, 1.9, CX() + 560, 560, "\u201cLarge latte, extra hot, Ahmed?\u201d", sz=40, w=460, edge=AMBER)
    say(d, t, 3.0, CX() - 600, 560, "\u201cOat milk, please!\u201d", sz=40, w=380, edge=GREEN)
    chip(d, t, 4.3, "mistake caught before the drink is made", 950, GREEN, 42)

def sc_assume(d, t):  # V11
    heading(d, t, "A · ASSUME THE BEST", 0.0)
    cl = ramp(t, 0.6, 0.5)
    person(d, CX() - 560, 640, ramp(t, 0.2, 0.4), (215, 190, 165), 1.2, "flat", apron=(70, 90, 120), cloud=cl)
    say(d, t, 3.3, CX() + 260, 360, "A long night?", col=(230, 232, 240), edge=BLUE, sz=46, w=420)
    say(d, t, 4.6, CX() + 360, 560, "Bad news?", col=(230, 232, 240), edge=BLUE, sz=46, w=360)
    chip(d, t, 5.3, "Don't take it personally", 830, AMBER, 46)
    chip(d, t, 6.6, "Stay kind · same good service", 930, GREEN, 46)

def sc_solas_all(d, t):  # V13
    heading(d, t, "THAT'S SOLAS", 0.0)
    tiles(d, t, SOLAS, [0.1] * 5, 470, lit=[0.6 + i * 0.25 for i in range(5)], size=190, gap=120, wsz=34)
    chip(d, t, 2.2, "+ about 10 seconds per customer", 850, AMBER, 50)
    text(d, (CX(), 960), "why people choose your bar", 50, (255, 255, 255), "Black", anchor="mm", a=ramp(t, 4.7, 0.4))

def sc_upset(d, t):  # V14
    heading(d, t, "SOONER OR LATER…", 0.0)
    person(d, CX(), 640, ramp(t, 2.5, 0.4), (215, 190, 165), 1.1, "frown", apron=(120, 70, 70))
    for i, (s, ts) in enumerate((("WRONG DRINK", 3.2), ("LONG WAIT", 4.2), ("BAD DAY", 6.0))):
        a = ramp(t, ts, 0.35)
        if a <= 0: continue
        x = CX() + (i - 1) * 560; y = 900 + (1 - a) * 20
        d.rounded_rectangle(P(x - 230, y - 60, x + 230, y + 60), radius=20 * S, fill=RED + (int(60 * a),), outline=RED + (int(255 * a),), width=5 * S)
        text(d, (x, y), s, 50, (255, 255, 255), "Black", anchor="mm", a=a)

def sc_morph(d, t):  # V15
    k = ramp(t, 4.6, 0.8)
    for i, (s, ts) in enumerate((("LISTEN", 1.0), ("SAY SORRY", 1.4), ("REMAKE IT", 1.8))):
        a = ramp(t, ts, 0.35) * (1 - k)
        if a <= 0: continue
        x = CX() + (i - 1) * 440; y = 420
        f = ca.font(50); w = f.getlength(s) / S + 70
        d.rounded_rectangle(P(x - w / 2, y - 45, x + w / 2, y + 45), radius=45 * S, fill=GREEN + (int(70 * a),), outline=GREEN + (int(255 * a),), width=4 * S)
        text(d, (x, y), s, 50, (255, 255, 255), anchor="mm", a=a)
    text(d, (CX(), 250), "FROM THE INTERVIEW EPISODE", 40, CREAM, "Bold", anchor="mm", a=ramp(t, 0.5, 0.4) * (1 - k))
    if k > 0:
        heart(d, CX(), 500, 230 * (0.6 + 0.4 * ease(k)), RED + (int(255 * k),))
        text(d, (CX(), 520), "HEART", 110, (255, 255, 255), "Black", anchor="mm", a=ramp(t, 6.8, 0.4))
        text(d, (CX(), 900), "the full model", 50, CREAM, "Bold", anchor="mm", a=ramp(t, 5.2, 0.4))

def sc_heart(d, t):  # V16
    heading(d, t, "THE HEART MODEL", 0.0)
    sh = [0.05, 0.67, 1.66, 2.7, 3.48]
    act = max([i for i, s in enumerate(sh) if t >= s], default=None) if t < 4.4 else None
    heart_blocks(d, t, sh, 470, active=act, size=200, gap=90)
    chip(d, t, 4.5, "SERVICE RECOVERY", 800, AMBER, 50)
    text(d, (CX(), 900), "= turning a bad moment into a good one", 46, (255, 255, 255), "ExtraBold", anchor="mm", a=ramp(t, 7.8, 0.4))

def heart_strip(d, t, active):
    heart_blocks(d, t, [0] * 5, 120, active=active, size=96, words=False)

def sc_example(d, t):  # V17
    heading(d, t, "A REAL EXAMPLE", 0.0)
    person(d, CX() - 450, 700, ramp(t, 1.2, 0.4), (215, 190, 165), 1.3, "frown", apron=(70, 90, 120))
    ca.cup(d, t, CX() - 180, 900, 160, 140, 110, [(0.3, ESP, "liquid", 0, 0.01), (0.5, MILK, "liquid", 0, 0.01), (0.14, FOAM, "foam", 0, 0.01)], appear=1.4, handle=True, glass=False)
    say(d, t, 2.9, CX() + 300, 600, "\u201cI asked for oat milk, and this is regular milk.\u201d", col=(255, 238, 235), edge=RED, sz=52, w=820)

def sc_h(d, t):  # V18
    heart_strip(d, t, 0)
    person(d, CX() - 680, 800, ramp(t, 0.1, 0.4), (215, 190, 165), 1.0, "frown", apron=(70, 90, 120))
    person(d, CX() + 680, 800, ramp(t, 0.1, 0.4), CREAM, 1.0, "flat", apron=(30, 28, 26))
    tips(d, t, [("Stop what you're doing", 0.5, True), ("Let them finish", 2.7, True), ("Don't interrupt or explain yet", 3.6, False)], 360, gap=120, sz=52)
    chip(d, t, 5.8, "often people just want to be heard", 980, AMBER, 44)

def sc_e(d, t):  # V19
    heart_strip(d, t, 1)
    person(d, CX() + 450, 760, ramp(t, 0.1, 0.4), CREAM, 1.2, "flat", apron=(30, 28, 26))
    chip(d, t, 0.7, "show you understand how they feel", 360, AMBER, 44)
    say(d, t, 2.4, CX() - 150, 820, "\u201cI understand, that's really frustrating, especially if you can't have dairy.\u201d", edge=GREEN, sz=48, w=1000)

def sc_a(d, t):  # V20
    heart_strip(d, t, 2)
    say(d, t, 2.0, CX(), 470, "\u201cI'm sorry about that.\u201d", edge=GREEN, sz=58, w=740)
    text(d, (CX(), 580), "DON'T BLAME:", 40, (255, 205, 195), "Black", anchor="mm", a=ramp(t, 3.3, 0.3))
    tips(d, t, [("the ticket", 3.4, False), ("your coworker", 4.9, False), ("the customer", 5.4, False)], 660, gap=90, sz=46)
    chip(d, t, 6.4, "not your mistake? you can still be sorry it happened", 990, AMBER, 40)

def sc_t(d, t):  # V22
    heart_strip(d, t, 4)
    k = ramp(t, 0.3, 0.5)
    if k > 0:
        x = CX() + 2 * (96 + 30); d.ellipse(P(x - 70, 120 - 70, x + 70, 120 + 70), outline=GOLD + (int(255 * k),), width=8 * S)
    say(d, t, 1.8, CX(), 560, "\u201cThank you for letting me know.\u201d", edge=GOLD, sz=60, w=1000)
    text(d, (CX(), 760), "THE STEP MOST BARISTAS FORGET", 60, GOLD, "Black", anchor="mm", a=ramp(t, 3.5, 0.4))

def sc_silent(d, t):  # V23
    heading(d, t, "WHY THANK THEM?", 0.0)
    for i in range(5):
        a = ramp(t, 1.5 + i * 0.12, 0.35); x0 = CX() - 600 + i * 200
        dx = 900 * ease((t - 5.0 - i * 0.1) / 1.6) if i != 2 else 0
        person(d, x0 + dx, 650, a * (1 - ease((t - 5.8 - i * 0.1) / 0.8)) if i != 2 else a, (200, 190, 180), 0.75,
               "flat" if i != 2 else ("smile" if t > 6.6 else "flat"), apron=(110, 104, 98) if i != 2 else (200, 120, 30))
    text(d, (CX(), 860), "many unhappy customers never say anything", 46, CREAM, "Bold", anchor="mm", a=ramp(t, 1.7, 0.4))
    say(d, t, 6.3, CX() - 200, 470, "\u201cThis isn't right…\u201d", edge=AMBER, sz=40, w=420)
    chip(d, t, 6.5, "the one who tells you gives you a chance", 970, GREEN, 46)

def sc_mistakes(d, t):  # V25
    heading(d, t, "3 MISTAKES I SEE IN TRAINING", 0.0)
    tips(d, t, [("Arguing about who was right", 2.5, False), ("A robot \u201csorry\u201d", 4.4, False), ("Fixing the drink without looking up", 6.5, False)],
         400, gap=150, sz=62)

def sc_safety(d, t):  # V26
    a = ramp(t, 0.2, 0.45); x0, y0, w, h = CX() - 640, 200, 1280, 760
    if a > 0:
        d.rounded_rectangle(P(x0, y0, x0 + w, y0 + h), radius=36 * S, fill=BLUE + (int(40 * a),), outline=BLUE + (int(255 * a),), width=6 * S)
        text(d, (CX(), y0 + 80), "IF A CUSTOMER BECOMES AGGRESSIVE", 54, (255, 255, 255), "Black", anchor="mm", a=a)
        text(d, (CX(), y0 + 160), "you don't have to handle it alone", 44, (200, 225, 255), "Bold", anchor="mm", a=ramp(t, 2.6, 0.4))
    for i, (s, ts) in enumerate((("STAY CALM", 4.3), ("KEEP THE COUNTER BETWEEN YOU", 4.9), ("CALL YOUR SHIFT LEAD OR MANAGER", 6.5))):
        a = ramp(t, ts, 0.35)
        if a <= 0: continue
        y = y0 + 300 + i * 130; x = x0 + 120
        d.ellipse(P(x - 36, y - 36, x + 36, y + 36), fill=BLUE + (int(255 * a),))
        text(d, (x, y), str(i + 1), 44, (255, 255, 255), "Black", anchor="mm", a=a)
        text(d, (x + 70, y), s, 54, (255, 255, 255), "ExtraBold", anchor="lm", a=a)

def sc_recap(d, t):  # V28
    heading(d, t, "QUICK RECAP", 0.0)
    text(d, (CX(), 210), "FOR EVERY CUSTOMER", 40, CREAM, "Black", anchor="mm", a=ramp(t, 1.0, 0.4))
    tiles(d, t, SOLAS, [1.0] * 5, 360, lit=[2.9, 3.7, 4.75, 6.27, 7.27], size=140, gap=120, wsz=28)
    text(d, (CX(), 620), "FOR AN UPSET CUSTOMER", 40, CREAM, "Black", anchor="mm", a=ramp(t, 8.5, 0.4))
    heart_blocks(d, t, [8.5] * 5, 770, lit=[9.69, 10.48, 11.15, 11.88, 12.87], size=140, gap=120)

SCENES = {
    "c_hook": (sc_hook, 6.4), "c_thirty": (sc_thirty, 4.3), "c_models": (sc_models, 13.4), "c_genuine": (sc_genuine, 8.8),
    "c_solas": (sc_solas, 11.9), "c_greet": (sc_greet, 7.2), "c_name": (sc_name, 8.6), "c_repeat": (sc_repeat, 7.6),
    "c_assume": (sc_assume, 10.6), "c_solas_all": (sc_solas_all, 9.2), "c_upset": (sc_upset, 7.9), "c_morph": (sc_morph, 8.6),
    "c_heart": (sc_heart, 12.3), "c_example": (sc_example, 6.7), "c_h": (sc_h, 9.0), "c_e": (sc_e, 7.7), "c_a": (sc_a, 11.0),
    "c_t": (sc_t, 9.1), "c_silent": (sc_silent, 10.3), "c_mistakes": (sc_mistakes, 11.0), "c_safety": (sc_safety, 9.4),
    "c_recap": (sc_recap, 15.3),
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
