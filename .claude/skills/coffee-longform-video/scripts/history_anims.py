#!/usr/bin/env python3
"""Animated explainers for Coffee Zone · Bean to Cup Ep. 2: the history of coffee. Same look as cup_anims.py.

Usage: python3 history_anims.py <out_dir> [name ...]   |   python3 history_anims.py <out_dir> --stills [name ...]
Needs GEOJSON (Natural Earth 1:110m countries), see species_anims.py.

Reusable pieces: route() draws a journey across a map as growing arcs with pins; stamp() slams a rubber stamp;
card() is a centred title card; coin(), goat(), scroll().
Times inside a scene are seconds from the start of its voice line.
"""
import math, os, random, sys
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cup_anims as ca
import species_anims as sa
from cup_anims import P, ramp, ease, mix, text, title, label, AMBER, CREAM, RED, GREEN, COFFEE, ESP, MILK, FOAM
from species_anims import Map, draw_map, pin, chip, bean

S = ca.S
DIM = (150, 130, 110)
AR_FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

STOPS = {  # lon, lat
    "ETHIOPIA": (38.5, 8.0), "YEMEN": (44.0, 15.0), "MOCHA": (43.25, 13.32), "MECCA": (39.8, 21.4), "CAIRO": (31.2, 30.0),
    "ISTANBUL": (29.0, 41.0), "VENICE": (12.3, 45.4), "OXFORD": (-1.26, 51.75), "LONDON": (-0.1, 51.5),
    "INDIA": (75.7, 13.3), "JAVA": (110.0, -7.4), "AMSTERDAM": (4.9, 52.4), "CARIBBEAN": (-61.0, 14.6),
    "SOUTH AMERICA": (-55.0, 4.5), "BRAZIL": (-47.0, -15.0)}
WORLD = Map(-100, 150, -42, 64, (40, 60, 1840, 980))

def arc_pts(a, b, bend=0.22, n=40):
    (x0, y0), (x1, y1) = a, b
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2; dx, dy = x1 - x0, y1 - y0
    cx, cy = mx - dy * bend, my + dx * bend
    return [((1 - u) ** 2 * x0 + 2 * (1 - u) * u * cx + u * u * x1, (1 - u) ** 2 * y0 + 2 * (1 - u) * u * cy + u * u * y1) for u in (i / n for i in range(n + 1))]

def arrow(d, t, t0, m, a_name, b_name, col=AMBER, dur=0.9, bend=0.22, width=6, head=True, a=None, b=None):
    k = ease((t - t0) / dur)
    if k <= 0: return
    pa = m.xy(*(a or STOPS[a_name])); pb = m.xy(*(b or STOPS[b_name]))
    pts = arc_pts(pa, pb, bend); n = max(2, int(len(pts) * k))
    d.line([tuple(P(*p)) for p in pts[:n]], fill=col + (255,), width=width * S, joint="curve")
    if head and n >= 3:
        (x1, y1), (x0, y0) = pts[n - 1], pts[n - 3]
        ang = math.atan2(y1 - y0, x1 - x0); L = 26
        tri = [(x1 + 6 * math.cos(ang), y1 + 6 * math.sin(ang)), (x1 - L * math.cos(ang - 0.45), y1 - L * math.sin(ang - 0.45)),
               (x1 - L * math.cos(ang + 0.45), y1 - L * math.sin(ang + 0.45))]
        d.polygon([tuple(P(*p)) for p in tri], fill=col + (255,))

def stamp(d, t, t0, xy, s, col=RED, sz=110, rot=-12, crack=None):
    a = ramp(t, t0, 0.18)
    if a <= 0: return
    sc = 1.0 + 0.6 * (1 - ease((t - t0) / 0.18)); fade = 1 - ramp(t, crack, 0.8) if crack else 1
    f = ImageFont.truetype(ca.FD + "Inter-Black.otf", int(sz * sc * S))
    w = f.getlength(s); h = sz * sc * S * 1.3
    im = Image.new("RGBA", (int(w + 80 * S), int(h + 60 * S)), (0, 0, 0, 0)); di = ImageDraw.Draw(im)
    di.rounded_rectangle([12 * S, 12 * S, im.width - 12 * S, im.height - 12 * S], radius=16 * S, outline=col + (int(255 * a * fade),), width=int(10 * S * sc))
    di.text((im.width / 2, im.height / 2), s, font=f, fill=col + (int(255 * a * fade),), anchor="mm")
    if crack and t > crack:
        k = ease((t - crack) / 0.6)
        di.line([(im.width * 0.3, 0), (im.width * 0.45, im.height * 0.5), (im.width * 0.38, im.height)], fill=(0, 0, 0, 0), width=int(14 * S * k) + 1)
    im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    d._image.alpha_composite(im, (int(xy[0] * S - im.width / 2), int(xy[1] * S - im.height / 2)))

def card(d, t, lines, y0=420, gap=96):
    """lines: [(text, t0, size, colour, weight)] centred"""
    y = y0
    for s, t0, sz, col, w in lines:
        a = ramp(t, t0, 0.5); text(d, (960, y + (1 - a) * 16), s, sz, col, w, anchor="mm", a=a); y += gap if sz < 80 else gap + 30

def side_cup(d, t, cx, base, appear=0.0, a=None):
    ca.cup(d, t, cx, base, 220, 250, 180, [(0.85, COFFEE, "liquid", appear, 0.01)], appear=appear, handle=True, glass=False, a_override=a)

def map_scene(d, t, m, hl=None, a0=0.0):
    draw_map(d, t, m, hl or {}, a=ramp(t, a0, 0.5))

# ---------------- scenes ----------------
def sc_ban(d, t):  # V01
    text(d, (960, 200), "MECCA · 1511", 96, AMBER, "Black", anchor="mm", a=ramp(t, 0.2, 0.5))
    side_cup(d, t, 960, 760, 0.6)
    text(d, (960, 860), "coffee on trial", 44, CREAM, "SemiBold", anchor="mm", a=ramp(t, 3.6, 0.5))
    stamp(d, t, 5.0, (960, 600), "BANNED", sz=120)

def sc_ban2(d, t):  # V02
    side_cup(d, t, 960, 760, a=1.0)
    stamp(d, t, -1, (960, 600), "BANNED", sz=120, crack=0.9)
    rnd = random.Random(3)
    for i in range(14):
        x, y = rnd.uniform(160, 1760), rnd.uniform(380, 980)
        if abs(x - 960) < 260 and y > 380: continue
        a = ramp(t, 1.2 + i * 0.12, 0.3)
        ca.cup(d, t, x, y, 90, 100, 72, [(0.85, COFFEE, "liquid", 0, 0.01)], appear=1.2 + i * 0.12, handle=True, glass=False)
    text(d, (960, 180), "THE BAN WAS OVERTURNED", 70, GREEN, "Black", anchor="mm", a=ramp(t, 3.0, 0.4))

ROUTE = [("ETHIOPIA", "YEMEN"), ("YEMEN", "MECCA"), ("MECCA", "CAIRO"), ("CAIRO", "ISTANBUL"), ("ISTANBUL", "VENICE"),
         ("VENICE", "LONDON"), ("YEMEN", "INDIA"), ("INDIA", "JAVA"), ("AMSTERDAM", "CARIBBEAN"), ("CARIBBEAN", "BRAZIL")]

def route(d, t, t0, step, labels=True, times=None):
    done = set()
    for i, (a_, b_) in enumerate(ROUTE):
        ts = times[i] if times else t0 + i * step
        arrow(d, t, ts, WORLD, a_, b_, AMBER, dur=max(0.4, step * 0.9), bend=0.18, width=5)
        for nm, tt in ((a_, ts), (b_, ts + step * 0.9)):
            if nm in done: continue
            done.add(nm)
            if labels: pin(d, t, tt, WORLD.xy(*STOPS[nm]), AMBER, None)

def sc_route(d, t):  # V03
    map_scene(d, t, WORLD)
    pin(d, t, 0.6, WORLD.xy(*STOPS["ETHIOPIA"]), GREEN, "ETHIOPIA", anchor="rm")
    route(d, t, 2.6, 0.42)
    side_cup(d, t, 1660, 960, 6.6)
    text(d, (960, 1040), "FOLLOW THE JOURNEY", 44, CREAM, "Black", anchor="ms", a=ramp(t, 6.8, 0.4))

ETH = Map(25, 60, -2, 32, (560, 90, 1300, 920))
def sc_ethiopia(d, t):  # V05
    map_scene(d, t, ETH, {"Ethiopia": (GREEN, 3.0)})
    pin(d, t, 3.2, ETH.xy(36.5, 7.5), GREEN, "HIGHLAND FORESTS", anchor="rm")
    text(d, (110, 330), "ETHIOPIA", 100, GREEN, "Black", a=ramp(t, 2.6, 0.4))
    text(d, (110, 450), "where Arabica still", 44, CREAM, "SemiBold", a=ramp(t, 0.6, 0.4))
    text(d, (110, 510), "grows wild", 44, CREAM, "SemiBold", a=ramp(t, 0.6, 0.4))

def goat(d, cx, base, a, hop, flip=1, col=(226, 214, 196)):
    if a <= 0: return
    y = base - hop; al = int(255 * a); f = flip
    d.ellipse(P(cx - 70, y - 120, cx + 70, y - 50), fill=col + (al,))                      # body
    hx = cx + 80 * f
    d.ellipse(P(hx - 32, y - 160, hx + 32, y - 110), fill=col + (al,))                      # head
    d.line(P(hx - 4 * f, y - 156, hx - 26 * f, y - 196), fill=(120, 96, 70, al), width=7 * S)   # horn
    d.ellipse(P(hx + 14 * f - 5, y - 144, hx + 14 * f + 5, y - 134), fill=(30, 20, 10, al))
    for lx in (-45, -20, 25, 50):
        d.line(P(cx + lx, y - 60, cx + lx + 8 * math.sin(hop / 9), y), fill=col + (al,), width=10 * S)

def coffee_bush(d, cx, base, a):
    sa.bush(d, cx, base, 360, a, big=0.9, cherries=22, seed=5)

def sc_kaldi(d, t):  # V06
    base = 900
    d.line(P(120, base, 1800, base), fill=(110, 84, 56, 255), width=4 * S)
    coffee_bush(d, 960, base, ramp(t, 0.0, 0.4))
    for i, (x, fl) in enumerate(((560, 1), (1400, -1))):
        hop = abs(math.sin((t - 3.6 - i * 0.3) * 4.5)) * 90 * ramp(t, 3.8, 0.3) if t > 3.6 else 0
        goat(d, x, base, ramp(t, 1.0 + i * 0.3, 0.4), hop, fl)
    text(d, (960, 140), "KALDI AND THE DANCING GOATS", 60, AMBER, "Black", anchor="mm", a=ramp(t, 1.4, 0.4))
    chip(d, t, 5.6, (960, 230), "they ate red coffee cherries", AMBER, 36, anchor="m")

def scroll(d, t, t0, x0, y0, w, h):
    a = ramp(t, t0, 0.5)
    if a <= 0: return 0
    k = ease((t - t0) / 0.8); hh = h * k
    d.rectangle(P(x0, y0, x0 + w, y0 + hh), fill=(232, 214, 176, int(255 * a)))
    for yy in (y0, y0 + hh):
        d.rounded_rectangle(P(x0 - 24, yy - 18, x0 + w + 24, yy + 18), radius=18 * S, fill=(196, 168, 120, int(255 * a)))
    return k

def sc_legend(d, t):  # V07
    for i, (x, fl) in enumerate(((330, 1),)):
        goat(d, x, 900, 0.35, 0, fl)
    stamp(d, t, 1.7, (420, 330), "LEGEND", col=AMBER, sz=90, rot=8)
    k = scroll(d, t, 2.8, 900, 240, 800, 520)
    if k > 0.9:
        a = ramp(t, 3.2, 0.4)
        text(d, (1300, 380), "First written down", 48, (70, 40, 20), "Bold", anchor="mm", a=a)
        text(d, (1300, 470), "in the 1600s", 74, (110, 50, 20), "Black", anchor="mm", a=a)
        text(d, (1300, 600), "centuries after the story", 42, (70, 40, 20), "SemiBold", anchor="mm", a=ramp(t, 5.3, 0.4))
        text(d, (1300, 660), "is said to take place", 42, (70, 40, 20), "SemiBold", anchor="mm", a=ramp(t, 5.3, 0.4))

RED_SEA = Map(28, 56, 2, 28, (380, 80, 1160, 940))
def sc_redsea(d, t):  # V08
    map_scene(d, t, RED_SEA, {"Ethiopia": (DIM, 0.2), "Yemen": (AMBER, 6.0)})
    a = ramp(t, 0.3, 0.4)
    if a > 0:
        x, y = RED_SEA.xy(39, 9); r = 52
        d.ellipse(P(x - r, y - r, x + r, y + r), fill=(90, 70, 50, int(230 * a)))
        text(d, (x, y + 2), "?", 72, (255, 255, 255), "Black", anchor="mm", a=a)
    arrow(d, t, 5.2, RED_SEA, "ETHIOPIA", "YEMEN", AMBER, dur=1.2, bend=-0.3)
    text(d, RED_SEA.xy(38.2, 19.5), "RED SEA", 30, (170, 200, 230), "Bold", anchor="mm", a=ramp(t, 6.8, 0.4))
    text(d, (110, 300), "NOBODY KNOWS", 64, CREAM, "Black", a=ramp(t, 0.2, 0.4))
    text(d, (110, 380), "exactly when people first", 40, CREAM, "SemiBold", a=ramp(t, 0.4, 0.4))
    text(d, (110, 430), "used the coffee plant", 40, CREAM, "SemiBold", a=ramp(t, 0.4, 0.4))
    chip(d, t, 4.0, (110, 560), "FIRST RELIABLE RECORDS", AMBER, 36)
    text(d, (110, 640), "of coffee as a drink:", 40, CREAM, "SemiBold", a=ramp(t, 4.3, 0.4))
    text(d, (110, 720), "YEMEN", 90, AMBER, "Black", a=ramp(t, 6.4, 0.4))

YEM = Map(36, 56, 6, 22, (700, 80, 1180, 940))
def ship(d, x, y, a, sc=1.0):
    al = int(255 * a)
    d.polygon([tuple(P(x + px * sc, y + py * sc)) for px, py in ((-60, 0), (60, 0), (45, 22), (-45, 22))], fill=(120, 80, 46, al))
    d.line(P(x, y, x, y - 90 * sc), fill=(90, 60, 36, al), width=5 * S)
    d.polygon([tuple(P(x + px * sc, y + py * sc)) for px, py in ((4, -86), (4, -14), (52, -20))], fill=(240, 230, 210, al))

def sc_mocha(d, t):  # V10
    map_scene(d, t, YEM, {"Yemen": (AMBER, 0.6)})
    text(d, (110, 260), "YEMEN", 96, AMBER, "Black", a=ramp(t, 0.2, 0.4))
    chip(d, t, 0.9, (110, 430), "FARMED ON MOUNTAIN TERRACES", AMBER, 34)
    mx, my = YEM.xy(*STOPS["MOCHA"])
    pin(d, t, 2.5, (mx, my), AMBER, "MOCHA", anchor="rm")
    for i in range(3):
        k = ease((t - 3.0 - i * 0.5) / 3.5)
        if k > 0: ship(d, mx - 40 - 380 * k * (1 - 0.3 * i), my + 20 - 160 * k * (0.4 + 0.3 * i), min(1, k * 4) * (1 - ramp(t, 6.5, 0.8)), 0.8)
    a = ramp(t, 5.5, 0.4)
    text(d, (110, 620), "“mocha”", 110, (255, 255, 255), "BlackItalic", a=a)
    text(d, (110, 740), "still a coffee word today", 44, CREAM, "SemiBold", a=a)

def sc_words(d, t):  # V11
    text(d, (960, 170), "WHERE THE WORD COMES FROM", 56, AMBER, "Black", anchor="mm", a=ramp(t, 0.2, 0.4))
    items = [("قهوة", "qahwa", "ARABIC", 3.8), ("kahve", None, "TURKISH", 5.7), ("caffè", None, "ITALIAN", 7.0), ("coffee", None, "ENGLISH", 7.8)]
    xs = (300, 740, 1180, 1620)
    for i, ((w, tr, lang, t0), x) in enumerate(zip(items, xs)):
        a = ramp(t, t0, 0.4); y = 520 + (1 - a) * 20
        if a <= 0: continue
        col = AMBER if i == 3 else (255, 255, 255)
        if i == 0:
            f = ImageFont.truetype(AR_FONT, int(110 * S))
            d.text(P(x, y - 20), w, font=f, fill=col + (int(255 * a),), anchor="mm")
            text(d, (x, y + 90), tr, 44, CREAM, "MediumItalic", anchor="mm", a=a)
        else:
            text(d, (x, y), w, 84 if i < 3 else 96, col, "Black", anchor="mm", a=a)
        text(d, (x, y + 170), lang, 34, CREAM, "Bold", anchor="mm", a=a)
        if i > 0:
            ka = ease((t - t0 + 0.4) / 0.4)
            if ka > 0:
                x0 = xs[i - 1] + (165 if i == 1 else 140); x1 = x0 + (x - 185 - x0) * ka
                d.line(P(x0, 520, x1, 520), fill=AMBER + (255,), width=6 * S)
                if ka > 0.9: d.polygon([tuple(P(*p)) for p in ((x1 + 14, 520), (x1 - 12, 504), (x1 - 12, 536))], fill=AMBER + (255,))

MEC = Map(24, 50, 12, 34, (900, 80, 980, 920))
def icon_bubble(d, x, y, a):
    d.rounded_rectangle(P(x - 70, y - 50, x + 70, y + 30), radius=26 * S, fill=(255, 244, 224, int(255 * a)))
    d.polygon([tuple(P(*p)) for p in ((x - 30, y + 28), (x - 50, y + 60), (x - 6, y + 28))], fill=(255, 244, 224, int(255 * a)))
    for k in (-35, 0, 35): d.ellipse(P(x + k - 9, y - 19, x + k + 9, y - 1), fill=(60, 36, 20, int(255 * a)))

def icon_board(d, x, y, a):
    for i in range(4):
        for j in range(4):
            c = (230, 214, 186) if (i + j) % 2 == 0 else (110, 70, 40)
            d.rectangle(P(x - 64 + i * 32, y - 64 + j * 32, x - 32 + i * 32, y - 32 + j * 32), fill=c + (int(255 * a),))

def icon_paper(d, x, y, a):
    d.rectangle(P(x - 60, y - 70, x + 60, y + 70), fill=(240, 236, 226, int(255 * a)))
    for k in range(6): d.line(P(x - 44, y - 46 + k * 20, x + 44 - (30 if k % 3 == 2 else 0), y - 46 + k * 20), fill=(90, 80, 70, int(255 * a)), width=4 * S)

def sc_coffeehouse(d, t):  # V12
    map_scene(d, t, MEC, {"Saudi Arabia": (DIM, 2.8), "Egypt": (DIM, 3.4)})
    pin(d, t, 2.9, MEC.xy(*STOPS["MECCA"]), AMBER, "MECCA")
    pin(d, t, 3.5, MEC.xy(*STOPS["CAIRO"]), AMBER, "CAIRO", anchor="rm")
    text(d, (110, 220), "EARLY 1500s", 70, AMBER, "Black", a=ramp(t, 0.3, 0.4))
    text(d, (110, 330), "COFFEEHOUSES", 56, (255, 255, 255), "Black", a=ramp(t, 4.6, 0.4))
    for i, (fn, lab, t0) in enumerate(((icon_bubble, "TALK", 5.9), (icon_board, "GAMES", 6.6), (icon_paper, "NEWS", 7.8))):
        a = ramp(t, t0, 0.35); x = 200 + i * 230
        if a > 0: fn(d, x, 560, a); text(d, (x, 700), lab, 36, CREAM, "Black", anchor="mm", a=a)

def crown(d, x, y, a, col=AMBER):
    pts = [(-90, 50), (-90, -30), (-45, 10), (0, -60), (45, 10), (90, -30), (90, 50)]
    d.polygon([tuple(P(x + px, y + py)) for px, py in pts], fill=col + (int(255 * a),))

def sc_bans(d, t):  # V13
    a = ramp(t, 1.6, 0.4); crown(d, 960, 260, a)
    text(d, (960, 380), "SOME RULERS GOT NERVOUS", 52, CREAM, "Black", anchor="mm", a=a)
    for i, (x, rot) in enumerate(((520, -14), (960, 6), (1400, -8))):
        stamp(d, t, 4.6 + i * 0.5, (x, 640), "BANNED", sz=80, rot=rot, crack=6.9 + i * 0.15)
    text(d, (960, 880), "…and the bans never lasted", 54, GREEN, "Black", anchor="mm", a=ramp(t, 7.0, 0.4))

TUR = Map(10, 50, 22, 48, (700, 80, 1180, 920))
def sc_istanbul(d, t):  # V14 first part
    map_scene(d, t, TUR, {"Turkey": (AMBER, 0.3)})
    pin(d, t, 0.5, TUR.xy(*STOPS["ISTANBUL"]), AMBER, "ISTANBUL", anchor="rm")
    text(d, (110, 300), "ISTANBUL", 92, AMBER, "Black", a=ramp(t, 0.2, 0.4))
    text(d, (110, 410), "1550s", 70, (255, 255, 255), "Black", a=ramp(t, 0.5, 0.4))
    text(d, (110, 500), "coffeehouses open in the", 40, CREAM, "SemiBold", a=ramp(t, 0.8, 0.4))
    text(d, (110, 550), "Ottoman capital", 40, CREAM, "SemiBold", a=ramp(t, 0.8, 0.4))

def dallah(d, x, y, a, sc=1.0):
    al = int(255 * a); g = (214, 176, 90)
    d.polygon([tuple(P(x + px * sc, y + py * sc)) for px, py in ((-70, 0), (70, 0), (50, -120), (-50, -120))], fill=g + (al,))
    d.ellipse(P(x - 50 * sc, y - 150 * sc, x + 50 * sc, y - 100 * sc), fill=g + (al,))
    d.polygon([tuple(P(x + px * sc, y + py * sc)) for px, py in ((-20, -150), (20, -150), (8, -210), (-8, -210))], fill=g + (al,))
    d.line(P(x - 60 * sc, y - 60 * sc, x - 150 * sc, y - 170 * sc), fill=g + (al,), width=int(16 * sc * S))
    d.arc(P(x + 30 * sc, y - 140 * sc, x + 110 * sc, y - 20 * sc), 270, 90, fill=g + (al,), width=int(10 * sc * S))

def sc_unesco(d, t):  # V15 last part
    dallah(d, 420, 720, ramp(t, 0.0, 0.4), 1.6)
    for i in range(3):
        x = 300 + i * 120; a = ramp(t, 0.3 + i * 0.15, 0.3)
        d.polygon([tuple(P(x + px, 860 + py)) for px, py in ((-30, -50), (30, -50), (20, 0), (-20, 0))], fill=(245, 240, 230, int(255 * a)))
    text(d, (800, 300), "ARABIC COFFEE", 84, AMBER, "Black", a=ramp(t, 0.2, 0.4))
    text(d, (800, 410), "a symbol of generosity", 46, CREAM, "SemiBold", a=ramp(t, 0.5, 0.4))
    a = ramp(t, 1.6, 0.5)
    if a > 0:
        d.rounded_rectangle(P(800, 520, 1800, 760), radius=26 * S, fill=AMBER + (int(40 * a),), outline=AMBER + (int(255 * a),), width=4 * S)
        text(d, (840, 590), "UNESCO · 2015", 56, (255, 255, 255), "Black", anchor="lm", a=a)
        text(d, (840, 680), "Intangible Cultural Heritage of Humanity", 38, CREAM, "SemiBold", anchor="lm", a=a)
    text(d, (800, 1010), "Source: UNESCO ICH, “Arabic coffee, a symbol of generosity” (2015)", 26, CREAM, "Medium", a=ramp(t, 1.8, 0.4) * 0.8)

EUR = Map(-12, 36, 34, 60, (700, 70, 1180, 940))
def sc_europe(d, t):  # V16
    map_scene(d, t, EUR, {"Italy": (DIM, 4.3), "United Kingdom": (DIM, 7.8)})
    text(d, (110, 260), "1600s", 96, AMBER, "Black", a=ramp(t, 0.2, 0.4))
    text(d, (110, 380), "coffee reaches Europe", 44, CREAM, "SemiBold", a=ramp(t, 2.6, 0.4))
    arrow(d, t, 2.8, EUR, "ISTANBUL", "VENICE", AMBER, dur=1.4, bend=0.25)
    pin(d, t, 4.4, EUR.xy(*STOPS["VENICE"]), AMBER, "VENICE")
    arrow(d, t, 5.6, EUR, "VENICE", "LONDON", AMBER, dur=1.6, bend=0.2)
    pin(d, t, 8.2, EUR.xy(*STOPS["OXFORD"]), AMBER, "OXFORD", anchor="rm")
    pin(d, t, 8.8, EUR.xy(*STOPS["LONDON"]), AMBER, "LONDON")
    chip(d, t, 5.4, (110, 500), "MID-1600s: FIRST COFFEEHOUSES", AMBER, 34)

def coin(d, x, y, a, spin):
    w = 120 * abs(math.cos(spin)) + 8
    d.ellipse(P(x - w, y - 120, x + w, y + 120), fill=(196, 120, 60, int(255 * a)), outline=(240, 170, 90, int(255 * a)), width=6 * S)
    if abs(math.cos(spin)) > 0.5: text(d, (x, y + 4), "1d", 80, (255, 230, 190), "Black", anchor="mm", a=a)

def sc_penny(d, t):  # V17
    a = ramp(t, 0.0, 0.4); spin = max(0.0, 2.4 - t) * 4
    coin(d, 420, 520, a, spin)
    text(d, (420, 720), "ONE PENNY", 40, CREAM, "Black", anchor="mm", a=ramp(t, 2.0, 0.4))
    text(d, (760, 300), "“PENNY", 100, AMBER, "Black", a=ramp(t, 1.5, 0.4))
    text(d, (760, 410), "UNIVERSITIES”", 100, AMBER, "Black", a=ramp(t, 1.5, 0.4))
    chip(d, t, 3.3, (760, 590), "THE PRICE OF A CUP", AMBER, 40)
    chip(d, t, 5.4, (760, 690), "JOIN THE CONVERSATION", GREEN, 40)
    if t > 5.6:
        for i in range(3): icon_bubble(d, 1300 + i * 170, 860 - (i % 2) * 40, ramp(t, 5.6 + i * 0.25, 0.3) * 0.9)

IND = Map(30, 120, -14, 30, (520, 80, 1360, 940))
def sc_budan(d, t):  # V19
    map_scene(d, t, IND, {"Yemen": (AMBER, 0.4), "India": (DIM, 9.8)})
    text(d, (110, 240), "FOR A LONG TIME,", 48, CREAM, "Black", a=ramp(t, 0.3, 0.4))
    text(d, (110, 300), "ALMOST ALL COFFEE", 48, CREAM, "Black", a=ramp(t, 0.3, 0.4))
    text(d, (110, 360), "CAME FROM YEMEN", 48, AMBER, "Black", a=ramp(t, 2.8, 0.4))
    chip(d, t, 4.8, (110, 470), "A FAMOUS STORY", (200, 170, 120), 34)
    text(d, (110, 560), "Baba Budan", 64, (255, 255, 255), "BlackItalic", a=ramp(t, 6.8, 0.4))
    a = ramp(t, 8.1, 0.4)
    for i in range(7):
        bean(d, 140 + i * 66, 680, "ARABICA", sc=0.16, ang=30 * (i % 2) - 15, a=ramp(t, 8.1 + i * 0.1, 0.25))
    text(d, (110, 760), "7 seeds", 44, CREAM, "SemiBold", a=a)
    arrow(d, t, 8.6, IND, "YEMEN", "INDIA", AMBER, dur=1.6, bend=0.2)
    pin(d, t, 10.3, IND.xy(*STOPS["INDIA"]), AMBER, "INDIA")

JAV = Map(92, 128, -12, 12, (700, 120, 1180, 860))
def sc_java(d, t):  # V20
    map_scene(d, t, JAV, {"Indonesia": (DIM, 3.6)})
    text(d, (110, 250), "AROUND 1700", 80, AMBER, "Black", a=ramp(t, 0.2, 0.4))
    text(d, (110, 350), "the Dutch grow coffee on", 42, CREAM, "SemiBold", a=ramp(t, 1.0, 0.4))
    text(d, (110, 405), "the island of Java", 42, CREAM, "SemiBold", a=ramp(t, 3.8, 0.4))
    # highlight Java itself as a soft band over the island
    k = ramp(t, 3.8, 0.6)
    if k > 0:
        jv = [(105.2, -6.0), (106.5, -5.9), (108.5, -6.3), (110.5, -6.6), (112.5, -6.8), (114.6, -7.6), (114.4, -8.6), (112.0, -8.3), (109.0, -7.8), (106.4, -7.4), (105.3, -6.9)]
        d.polygon([tuple(P(*JAV.xy(*p))) for p in jv], fill=AMBER + (int(230 * k),))
    pin(d, t, 4.0, JAV.xy(110.0, -7.3), AMBER, "JAVA", anchor="lm")
    a = ramp(t, 8.2, 0.3)
    text(d, (110, 640), "“java”", 130 * (0.9 + 0.1 * a), (255, 255, 255), "BlackItalic", a=a)

AME = Map(-100, 20, -35, 60, (560, 60, 1360, 960))
LATAM = ["Mexico", "Guatemala", "Honduras", "Nicaragua", "Costa Rica", "Panama", "El Salvador", "Colombia", "Venezuela", "Ecuador", "Peru", "Bolivia", "Brazil", "Guyana", "Suriname", "Haiti", "Dominican Republic", "Cuba", "Jamaica", "Puerto Rico"]
def sc_americas(d, t):  # V21
    map_scene(d, t, AME, {n: (AMBER, 5.8 + 0.05 * i) for i, n in enumerate(LATAM)})
    pin(d, t, 0.8, AME.xy(*STOPS["AMSTERDAM"]), CREAM, "EUROPE", anchor="lm")
    arrow(d, t, 1.8, AME, "AMSTERDAM", "CARIBBEAN", AMBER, dur=1.4, bend=0.15)
    arrow(d, t, 3.0, AME, "AMSTERDAM", "SOUTH AMERICA", AMBER, dur=1.4, bend=0.1)
    text(d, (110, 300), "1700s", 96, AMBER, "Black", a=ramp(t, 0.2, 0.4))
    chip(d, t, 3.3, (110, 470), "CARIBBEAN", AMBER, 36)
    chip(d, t, 4.0, (110, 560), "SOUTH AMERICA", AMBER, 36)
    text(d, (110, 640), "coffee spreads across", 40, CREAM, "SemiBold", a=ramp(t, 6.0, 0.4))
    text(d, (110, 690), "Latin America", 40, CREAM, "SemiBold", a=ramp(t, 6.0, 0.4))

BRA = Map(-85, -30, -36, 14, (760, 80, 1160, 940))
def sc_brazil(d, t):  # V22
    map_scene(d, t, BRA, {"Brazil": (GREEN, 1.2)})
    text(d, (110, 280), "BRAZIL", 110, GREEN, "Black", a=ramp(t, 1.2, 0.4))
    chip(d, t, 3.0, (110, 450), "WORLD'S BIGGEST COFFEE PRODUCER", GREEN, 34)
    text(d, (110, 540), "since the 1800s", 44, CREAM, "SemiBold", a=ramp(t, 3.4, 0.4))
    text(d, (110, 600), "…and still today", 44, (255, 255, 255), "Bold", a=ramp(t, 4.9, 0.4))
    text(d, (110, 1010), "Source: USDA FAS, Coffee: World Markets and Trade (2026)", 26, CREAM, "Medium", a=ramp(t, 1.0, 0.4) * 0.8)

def sc_dark(d, t):  # V23 (quiet, no colour accents)
    d.rectangle(P(0, 0, 1920, 1080), fill=(0, 0, 0, int(150 * ramp(t, 0.0, 1.0))))
    card(d, t, [("PLANTATIONS", 0.6, 80, CREAM, "Black"),
                ("much of that coffee was grown by", 3.0, 46, (230, 220, 205), "SemiBold"),
                ("enslaved people and forced labour", 3.4, 52, (255, 255, 255), "Bold"),
                ("especially in the Caribbean and Brazil", 6.4, 42, (220, 210, 195), "Medium"),
                ("This is part of coffee's story too.", 9.0, 42, CREAM, "MediumItalic")], y0=300, gap=110)

def machine(d, x, y, a, k=1.0):
    al = int(255 * a); line = (60, 40, 24, al)
    d.rounded_rectangle(P(x - 120, y - 420 * k, x + 120, y), radius=30 * S, outline=line, width=6 * S)   # boiler
    d.ellipse(P(x - 60, y - 500 * k, x + 60, y - 400 * k), outline=line, width=6 * S)                       # dome
    for yy in (0.25, 0.5, 0.75): d.line(P(x - 120, y - 420 * k * yy, x + 120, y - 420 * k * yy), fill=line, width=3 * S)
    d.line(P(x + 120, y - 180, x + 230, y - 180), fill=line, width=8 * S)
    d.rectangle(P(x + 200, y - 180, x + 260, y - 130), outline=line, width=6 * S)
    d.line(P(x + 230, y - 130, x + 230, y - 90), fill=line, width=6 * S)
    d.line(P(x - 160, y, x + 300, y), fill=line, width=8 * S)

def sc_espresso(d, t):  # V24 first part
    a = ramp(t, 0.0, 0.4)
    d.rounded_rectangle(P(160, 140, 1000, 960), radius=10 * S, fill=(238, 226, 200, int(255 * a)))
    for i in range(14): d.line(P(160, 170 + i * 58, 1000, 170 + i * 58), fill=(200, 210, 225, int(120 * a)), width=2 * S)
    machine(d, 560, 880, ramp(t, 0.3, 0.6), 1.0)
    text(d, (190, 190), "PATENT · TURIN · 1884", 34, (90, 50, 20), "Black", a=ramp(t, 0.4, 0.4))
    text(d, (1100, 300), "TURIN · 1884", 80, AMBER, "Black", a=ramp(t, 0.2, 0.4))
    text(d, (1100, 410), "Angelo Moriondo", 54, (255, 255, 255), "BlackItalic", a=ramp(t, 3.4, 0.4))
    text(d, (1100, 500), "patents one of the first", 40, CREAM, "SemiBold", a=ramp(t, 4.2, 0.4))
    text(d, (1100, 550), "espresso machines", 40, CREAM, "SemiBold", a=ramp(t, 4.2, 0.4))
    text(d, (1100, 1010), "Drawing is illustrative, not the patent drawing", 26, CREAM, "Medium", a=ramp(t, 0.6, 0.4) * 0.8)

def wave(d, t, t0, x, w, col, a_mul=1.0):
    k = ease((t - t0) / 0.9)
    if k <= 0: return
    pts = [(x - w / 2, 900)]
    for i in range(41):
        u = i / 40; xx = x - w / 2 + w * u
        yy = 900 - 230 * k * math.sin(math.pi * u) ** 1.5 - 20 * math.sin(u * 12 + t * 2) * k
        pts.append((xx, yy))
    pts.append((x + w / 2, 900))
    d.polygon([tuple(P(*p)) for p in pts], fill=col + (int(200 * a_mul),))

def sc_waves1(d, t):  # V25
    text(d, (960, 220), "THE THREE “WAVES” OF COFFEE", 64, AMBER, "Black", anchor="mm", a=ramp(t, 0.3, 0.4))
    for i, col in enumerate(((150, 110, 80), (200, 140, 70), AMBER)):
        wave(d, t, 1.4 + i * 0.6, 420 + i * 540, 480, col)
        text(d, (420 + i * 540, 960), f"WAVE {i + 1}", 44, (255, 255, 255), "Black", anchor="mm", a=ramp(t, 1.6 + i * 0.6, 0.4))

def jar(d, x, y, a):
    al = int(255 * a)
    d.rounded_rectangle(P(x - 70, y - 160, x + 70, y), radius=18 * S, fill=(80, 46, 24, al), outline=(240, 230, 210, al), width=4 * S)
    d.rectangle(P(x - 76, y - 190, x + 76, y - 160), fill=(200, 60, 50, al))
    d.rectangle(P(x - 60, y - 120, x + 60, y - 50), fill=(240, 230, 210, al))

def sc_waves2(d, t):  # V26
    cols = ((150, 110, 80), (200, 140, 70), AMBER)
    xs = (330, 960, 1590)
    heads = (("WAVE 1", 0.2, "coffee in almost every home"), ("WAVE 2", 5.6, "the café as a place to meet"), ("WAVE 3", 11.8, "coffee treated like wine"))
    for i, (h, t0, s) in enumerate(heads):
        a = ramp(t, t0, 0.4); x = xs[i]
        if a <= 0: continue
        d.rounded_rectangle(P(x - 290, 130, x + 290, 960), radius=26 * S, fill=cols[i] + (int(40 * a),), outline=cols[i] + (int(220 * a),), width=4 * S)
        text(d, (x, 200), h, 56, cols[i] if i else (210, 170, 130), "Black", anchor="mm", a=a)
        text(d, (x, 270), s, 32, CREAM, "SemiBold", anchor="mm", a=a)
    jar(d, xs[0], 560, ramp(t, 0.5, 0.4))
    for j, (w, t0) in enumerate((("CHEAP", 3.3), ("EASY", 3.8), ("OFTEN INSTANT", 4.3))):
        chip(d, t, t0, (xs[0], 680 + j * 80), w, (210, 170, 130), 34, anchor="m")
    if t > 5.8:
        ca.cup(d, t, xs[1], 560, 200, 230, 170, [(0.3, ESP, "liquid", 5.8, 0.01), (0.5, MILK, "liquid", 5.8, 0.01), (0.15, FOAM, "foam", 5.8, 0.01)], appear=5.8, glass=True)
    for j, (w, t0) in enumerate((("MEET FRIENDS", 7.0), ("ESPRESSO DRINKS", 8.6), ("LATTES · CAPPUCCINOS", 9.4))):
        chip(d, t, t0, (xs[1], 680 + j * 80), w, (200, 140, 70), 34, anchor="m")
    a3 = ramp(t, 12.2, 0.4)
    if a3 > 0:
        bean(d, xs[2], 470, "ARABICA", sc=0.55, a=a3)
        pin(d, t, 12.4, (xs[2] + 120, 400), AMBER, None)
    for j, (w, t0) in enumerate((("WHERE IT WAS GROWN", 14.9), ("HOW IT WAS PROCESSED", 16.1), ("HOW IT WAS ROASTED", 17.6))):
        chip(d, t, t0, (xs[2], 680 + j * 80), w, AMBER, 32, anchor="m")

RECAP = [("ETHIOPIA", 1.1), ("MOCHA", 2.7), ("MECCA", 6.2), ("CAIRO", 6.9), ("ISTANBUL", 7.6), ("VENICE", 9.6), ("LONDON", 10.0),
         ("INDIA", 11.6), ("JAVA", 11.9), ("CARIBBEAN", 12.2), ("BRAZIL", 12.5)]
def sc_recap(d, t):  # V28
    map_scene(d, t, WORLD)
    times = [1.4, 5.6, 6.4, 7.2, 9.4, 9.9, 11.2, 11.5, 11.8, 12.1]
    route(d, t, 0, 0.4, labels=False, times=times)
    for i, (nm, t0) in enumerate(RECAP):
        x, y = WORLD.xy(*STOPS[nm])
        left = nm in ("CAIRO", "VENICE", "LONDON", "CARIBBEAN", "BRAZIL", "ETHIOPIA")
        pin(d, t, t0, (x, y), AMBER, "YEMEN" if nm == "MOCHA" else nm, sz=26, lab_dx=22, anchor="rm" if left else "lm")
    chip(d, t, 12.6, (960, 1000), "+ ESPRESSO · THE THREE WAVES", AMBER, 36, anchor="m")
    text(d, (960, 80), "QUICK RECAP", 56, AMBER, "Black", anchor="mm", a=ramp(t, 0.1, 0.4))

SCENES = {
    "h_ban": (sc_ban, 7.4), "h_ban2": (sc_ban2, 5.2), "h_route": (sc_route, 8.6), "h_ethiopia": (sc_ethiopia, 6.4),
    "h_kaldi": (sc_kaldi, 7.4), "h_legend": (sc_legend, 9.4), "h_redsea": (sc_redsea, 9.1), "h_mocha": (sc_mocha, 9.0),
    "h_words": (sc_words, 10.1), "h_coffeehouse": (sc_coffeehouse, 9.4), "h_bans": (sc_bans, 9.1), "h_istanbul": (sc_istanbul, 3.4),
    "h_unesco": (sc_unesco, 7.0), "h_europe": (sc_europe, 10.4), "h_penny": (sc_penny, 7.9), "h_budan": (sc_budan, 12.1),
    "h_java": (sc_java, 10.0), "h_americas": (sc_americas, 9.5), "h_brazil": (sc_brazil, 7.0), "h_dark": (sc_dark, 11.6),
    "h_espresso": (sc_espresso, 7.0), "h_waves1": (sc_waves1, 5.3), "h_waves2": (sc_waves2, 19.4), "h_recap": (sc_recap, 16.0),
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
            dur = SCENES[n][1]
            for i, f in enumerate((0.45, 0.97)): still(n, dur * f, f"{out}/{n}_{i}.png")
        sys.exit()
    names = sys.argv[2:] or list(SCENES)
    with Pool(min(4, len(names))) as pool:
        for n in pool.imap_unordered(ca.render, [(n, out) for n in names]): print("done", n, flush=True)
