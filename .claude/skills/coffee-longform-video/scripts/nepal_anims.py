#!/usr/bin/env python3
"""Animated explainers for Coffee Zone · Coffee Culture: Nepal (Video 14): maps of Nepal (Hira Giri's seeds from Burma
to Gulmi, Indian seed, districts, Kavre & Gulmi), a history timeline, production / trade / demand charts with the
source in small type, café sizes, tea vs coffee, challenges and opportunities.

Usage: python3 nepal_anims.py <out_dir> [name ...]   |   python3 nepal_anims.py <out_dir> --stills [name ...]
Word timing: at(i, "word") from barista_anims (voice dir from NP_VOICE). Maps use species_anims (Natural Earth 110m).
"""
import math, os, sys
os.environ.setdefault("BA_VOICE", os.environ.get("NP_VOICE", "/home/user/Coffeezone71/production/video14/voiceover"))
from multiprocessing import Pool
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cup_anims as ca
from cup_anims import P, ramp, ease, mix, text, AMBER, CREAM, RED, GREEN
from workflow_anims import check, cross
from interview_anims import CARD, INK, CX, heading, chip, qcard
from specialty_anims import stamp, flow
from species_anims import Map, draw_map, pin
from barista_anims import at, pill, door, lock, café, cupicon, DUR, GREY, BLUE, TEAL, PURPLE, WHITE

S = ca.S
NEPAL_RED = (220, 20, 60); NEPAL_BLUE = (0, 56, 147); TEA = (200, 140, 80); LEAF = (90, 170, 90)
PLACES = {"GULMI": (83.28, 28.07), "KAVRE": (85.65, 27.55), "KATHMANDU": (85.32, 27.70), "POKHARA": (83.99, 28.21),
          "MANIGRAM": (83.47, 27.55), "MYANMAR": (96.0, 21.0), "INDIA": (80.0, 25.0)}
NEP = Map(79.9, 88.4, 26.2, 30.6, (80, 165, 1760, 800))          # Nepal close-up
REG = Map(76.0, 101.0, 14.0, 32.0, (100, 160, 1720, 860))         # Nepal + India + Myanmar

def src(d, t, s, a=None):
    text(d, (ca.W - 60, ca.H - 40), "Source: " + s, 24, (200, 180, 160), "Medium", anchor="rm", a=ramp(t, 0.5, 0.5) if a is None else a)

# ---- detailed Nepal map (district borders, OCHA / Survey Department of Nepal 2017 via geoJSON-Nepal, simplified) ----
# Style follows the hand-drawn coffee-area map Sunil shared: white country, tan halo, dark outline, thin district
# lines, coffee districts washed green with their names underlined in red.
import json as _json
from species_anims import countries
DIST = _json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "nepal_districts.json")))
COFFEE = ["Rukum West", "Rukum East", "Baglung", "Parbat", "Myagdi", "Gulmi", "Arghakhanchi", "Palpa", "Syangja", "Kaski",
          "Tanahu", "Lamjung", "Gorkha", "Dhading", "Nuwakot", "Rasuwa", "Kabhrepalanchok", "Sindhupalchok", "Lalitpur",
          "Makawanpur", "Sindhuli", "Ilam"]
SHORT = {"Rukum West": "RUKUM", "Kabhrepalanchok": "KAVRE"}   # labelled districts (others painted, not named)
for _n in ("Baglung", "Gulmi", "Palpa", "Kaski", "Gorkha", "Dhading", "Nuwakot", "Sindhuli", "Ilam"): SHORT[_n] = _n.upper()
HALO, BORDER, INKC, WASH, WASH2 = (214, 190, 150), (62, 30, 74), (40, 30, 30), (122, 186, 92), (88, 150, 64)
def _centroid(r):
    xs = [p[0] for p in r]; ys = [p[1] for p in r]; return sum(xs) / len(xs), sum(ys) / len(ys)
CENT = {n: _centroid(max(rs, key=len)) for n, rs in DIST.items()}
CENT.update({"Gorkha": (84.68, 28.2), "Dhading": (84.92, 27.85), "Sindhupalchok": (85.72, 27.92), "Kaski": (83.97, 28.32),
             "Rukum West": (82.45, 28.66), "Ilam": (87.93, 26.92), "Syangja": (83.72, 28.03), "Tanahu": (84.38, 27.9),
             "Kabhrepalanchok": (85.62, 27.45), "Nuwakot": (85.12, 28.0)})

def neighbours(d, t, m, a, skip=("Nepal",)):
    for name, rings in countries():
        if name in skip: continue
        for ring in rings:
            if all(not (m.lon0 - 15 < lon < m.lon1 + 15 and m.lat0 - 15 < lat < m.lat1 + 15) for lon, lat in ring[::4] + ring[-1:]): continue
            pts = [tuple(P(*m.xy(lon, lat))) for lon, lat in ring]
            if len(pts) >= 3: d.polygon(pts, fill=(70, 50, 36, int(255 * a)), outline=(128, 100, 74, int(255 * a)))

def nepal_detail(d, t, m, a=1.0, coffee=None, labels=None, hot=None, lw=1.0):
    """coffee: {district: t0} washed green; labels: t0 for coffee names (None = off); hot: {district: (colour, t0)}"""
    if a <= 0: return
    al = int(255 * a); coffee = coffee or {}; hot = hot or {}
    polys = {n: [[tuple(P(*m.xy(x, y))) for x, y in r] for r in rs] for n, rs in DIST.items()}
    for w, col in ((26 * lw, HALO), (9 * lw, BORDER)):
        for rs in polys.values():
            for r in rs: d.polygon(r, fill=col + (al,)); d.line(r + [r[0]], fill=col + (al,), width=int(w * S), joint="curve")
    for n, rs in polys.items():
        fc = (250, 247, 240)
        if n in coffee: fc = mix(fc, WASH, ramp(t, coffee[n], 0.5))
        if n in hot: fc = mix(fc, hot[n][0], ramp(t, hot[n][1], 0.5))
        for r in rs: d.polygon(r, fill=fc + (al,), outline=(150, 140, 135, al))
    if labels is not None:
        for n in coffee:
            k = ramp(t, max(labels, coffee[n]), 0.4) * a; lab = SHORT.get(n)
            if k <= 0 or not lab: continue
            x, y = m.xy(*CENT[n]); f = ca.font(int(24 * lw), "ExtraBold"); w = f.getlength(lab) / S
            text(d, (x, y), lab, int(24 * lw), INKC, "ExtraBold", anchor="mm", a=k)
            d.line(P(x - w / 2, y + 16 * lw, x + w / 2, y + 16 * lw), fill=(200, 40, 40, int(255 * k)), width=int(2 * S))

def city(d, t, t0, m, lon, lat, lab, sz=26, dx=14, dy=0, anchor="lm"):
    k = ramp(t, t0, 0.4)
    if k <= 0: return
    x, y = m.xy(lon, lat); d.ellipse(P(x - 9, y - 9, x + 9, y + 9), fill=INKC + (int(255 * k),), outline=(255, 255, 255, int(255 * k)), width=2 * S)
    f = ca.font(sz, "Bold"); w = f.getlength(lab) / S; tx = x + dx if anchor[0] == "l" else x - dx - w
    d.rounded_rectangle(P(tx - 8, y + dy - sz * 0.7, tx + w + 8, y + dy + sz * 0.7), radius=8 * S, fill=(255, 250, 240, int(235 * k)))
    text(d, (tx, y + dy), lab, sz, INKC, "Bold", anchor="lm", a=k)

def spaced(d, t, t0, xy, s, sz, col=(235, 225, 210)):
    text(d, xy, "  ".join(s), sz, col, "Medium", anchor="mm", a=ramp(t, t0, 0.5))

def nepal_map(d, t, m, t0=0.0, col=None, **kw):
    nepal_detail(d, t, m, ramp(t, t0, 0.5), **kw)

def bars(d, t, items, x0, y0, w, h, maxv, unit=" t"):
    """vertical bars: items (label, value, colour, t0)"""
    n = len(items); bw = w / n * 0.55
    for i, (lab, v, col, ts) in enumerate(items):
        k = ease((t - ts) / 0.9)
        if k <= 0: continue
        x = x0 + (i + 0.5) * w / n; bh = h * v / maxv * k
        d.rectangle(P(x - bw / 2, y0 - bh, x + bw / 2, y0), fill=col + (255,))
        text(d, (x, y0 - bh - 46), f"{v * k:,.0f}{unit}" if k < 1 else f"{v:,.1f}{unit}".replace(".0" + unit, unit), 52, WHITE, "Black", anchor="mm", a=min(1, k * 2))
        text(d, (x, y0 + 50), lab, 40, CREAM, "Black", anchor="mm", a=min(1, k * 2))
    d.line(P(x0, y0, x0 + w, y0), fill=CREAM + (200,), width=4 * S)

def chiya_glass(d, x, y, a, sc=1.0):
    if a <= 0: return
    al = int(255 * a); w, h = 90 * sc, 130 * sc
    d.polygon(P(x - w / 2, y - h / 2, x + w / 2, y - h / 2, x + w * 0.4, y + h / 2, x - w * 0.4, y + h / 2), fill=(225, 235, 240, int(110 * a)), outline=(240, 245, 250, al))
    d.polygon(P(x - w * 0.47, y - h * 0.35, x + w * 0.47, y - h * 0.35, x + w * 0.4, y + h / 2 - 4, x - w * 0.4, y + h / 2 - 4), fill=TEA + (al,))
    for k in range(3):  # steam
        sx = x - 20 * sc + k * 20 * sc
        d.arc(P(sx - 10, y - h / 2 - 60 * sc, sx + 10, y - h / 2 - 10), 100, 260, fill=CREAM + (int(150 * a),), width=4 * S)

def espresso_cup(d, x, y, a, sc=1.0):
    if a <= 0: return
    al = int(255 * a); w, h = 120 * sc, 90 * sc
    d.ellipse(P(x - w * 0.9, y + h / 2 - 12, x + w * 0.9, y + h / 2 + 18), fill=(245, 240, 232, al))
    d.polygon(P(x - w / 2, y - h / 2, x + w / 2, y - h / 2, x + w * 0.38, y + h / 2, x - w * 0.38, y + h / 2), fill=(250, 246, 238, al))
    d.arc(P(x + w * 0.35, y - h * 0.3, x + w * 0.8, y + h * 0.2), -90, 90, fill=(250, 246, 238, al), width=int(12 * sc * S))
    d.ellipse(P(x - w / 2 + 6, y - h / 2 - 10, x + w / 2 - 6, y - h / 2 + 10), fill=(170, 105, 50, al))

def person(d, x, y, a, col=CREAM, sc=1.0):
    if a <= 0: return
    al = int(255 * a)
    d.ellipse(P(x - 16 * sc, y - 50 * sc, x + 16 * sc, y - 18 * sc), fill=col + (al,))
    d.rounded_rectangle(P(x - 26 * sc, y - 12 * sc, x + 26 * sc, y + 40 * sc), radius=int(14 * sc * S), fill=col + (al,))

# ---------------- scenes (index = voice line - 1) ----------------
def trade(d, t, L, t_exp, t_imp):
    heading(d, t, "NEPAL'S COFFEE TRADE · 2023/24", 0.0)
    bars(d, t, [("EXPORTS", 88.85, GREEN, t_exp), ("IMPORTS", 443, RED, t_imp)], CX() - 500, 880, 1000, 520, 443)
    src(d, t, "Nepal customs data via Helvetas / OnlineKhabar")

def sc_trade(d, t):  # V02
    L = 1; trade(d, t, L, at(L, "exports"), at(L, "imports"))
    k = ramp(t, at(L, "five times"), 0.35)
    if k > 0: stamp(d, CX(), 300, "≈ 5×", k, RED, -8, 70)

def sc_topics(d, t):  # V03
    L = 2; nepal_map(d, t, Map(79.6, 88.6, 25.9, 30.7, (260, 150, 1400, 520)), 0.3)
    for k, (s, w, col) in enumerate((("HISTORY", "history", AMBER), ("MARKET", "market", TEAL), ("CAFÉS", "cafés", BLUE), ("TEA vs COFFEE", "tea versus", GREEN), ("FUTURE", "future", PURPLE))):
        pill(d, t, at(L, w), s, 250 + k * 355, 760, col, 40)
    chip(d, t, at(L, "biggest"), "+ the biggest opportunity (at the end)", 900, AMBER, 44)

def sc_burma(d, t):  # V05
    L = 4; draw_map(d, t, REG, {"Myanmar": (AMBER, at(L, "Burma"))}, ramp(t, 0, 0.5)); nepal_detail(d, t, REG, ramp(t, 0.3, 0.5), lw=0.55)
    a, b = REG.xy(*PLACES["MYANMAR"]), REG.xy(*PLACES["GULMI"])
    k = ease((t - at(L, "planted") + 1.5) / 1.6)
    if k > 0:
        pts = [(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - math.sin(u * math.pi) * 140) for u in [i / 40 * k for i in range(41)]]
        for i in range(0, len(pts) - 1, 2): d.line(P(*pts[i], *pts[i + 1]), fill=AMBER + (255,), width=6 * S)
    pin(d, t, at(L, "Burma"), a, AMBER, "BURMA (MYANMAR)")
    pin(d, t, at(L, "Aapchaur"), b, NEPAL_RED, "AAPCHAUR, GULMI", anchor="rm")
    chip(d, t, 0.3, "around 1938 · Hira Giri", 110, AMBER, 50)
    src(d, t, "National Tea and Coffee Development Board, Nepal")

def sc_curio(d, t):  # V06
    L = 5; tl(d, t, [("1938", "first seeds", 0.2), ("1940s", "", 0.6), ("1950s", "", 0.9), ("1960s", "still a curiosity", at(L, "curiosity"))], hi=3)
    a = ramp(t, at(L, "few plants"), 0.4)
    for k in range(3): plant(d, CX() - 200 + k * 200, 820, a, 0.8)
    chip(d, t, at(L, "not a business"), "not a business (yet)", 960, GREY, 44)

def tl(d, t, items, hi=None, y=420):
    n = len(items); x0, x1 = 220, ca.W - 220
    a = ramp(t, 0.1, 0.5); d.line(P(x0, y, x0 + (x1 - x0) * a, y), fill=CREAM + (220,), width=6 * S)
    for i, (yr, lab, ts) in enumerate(items):
        x = x0 + (x1 - x0) * i / (n - 1); k = ramp(t, ts, 0.35)
        if k <= 0: continue
        on = i == hi; r = 22 if on else 14; col = AMBER if on else CREAM
        d.ellipse(P(x - r, y - r, x + r, y + r), fill=col + (int(255 * k),))
        text(d, (x, y - 70), yr, 56 if on else 44, col, "Black", anchor="mm", a=k)
        if lab: text(d, (x, y + 70), lab, 36, WHITE, "Bold", anchor="mm", a=k)

def plant(d, x, base, a, sc=1.0):
    if a <= 0: return
    al = int(255 * a)
    d.line(P(x, base, x, base - 220 * sc), fill=(110, 80, 50, al), width=int(8 * sc * S))
    for k in range(5):
        y = base - 50 * sc - k * 38 * sc
        for s in (-1, 1):
            d.ellipse(P(x + s * 12 * sc, y - 12 * sc, x + s * 82 * sc, y + 12 * sc) if s > 0 else P(x - 82 * sc, y - 12 * sc, x - 12 * sc, y + 12 * sc), fill=LEAF + (al,))
        d.ellipse(P(x - 8 * sc, y + 6 * sc, x + 8 * sc, y + 22 * sc), fill=(200, 40, 40, al))

def sc_india(d, t):  # V07
    L = 6; draw_map(d, t, REG, {"India": (AMBER, at(L, "India"))}, ramp(t, 0, 0.5)); nepal_detail(d, t, REG, ramp(t, 0.0, 0.5), lw=0.55)
    a, b = REG.xy(*PLACES["INDIA"]), REG.xy(84.3, 28.0)
    k = ease((t - at(L, "India")) / 1.0)
    if k > 0:
        d.line(P(a[0], a[1], a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k), fill=AMBER + (255,), width=8 * S)
    pin(d, t, at(L, "mid-hills"), b, GREEN, "MID-HILL FARMERS", anchor="lm")
    chip(d, t, 0.3, "late 1960s – 1970s: more seed", 110, AMBER, 50)

def sc_1980s(d, t):  # V08
    L = 7; tl(d, t, [("1938", "first seeds", 0.0), ("1970s", "more seed", 0.0), ("1983/84", "first coffee company", at(L, "Nepal Coffee")), ("TODAY", "", 99)], hi=2)
    chip(d, t, at(L, "Manigram"), "Nepal Coffee Company · Manigram, Rupandehi", 700, AMBER, 50)
    chip(d, t, at(L, "buying"), "buys cherries from farmers", 840, GREEN, 46)

# coffee districts (approx. centroids), checked against coffee-area maps Sunil shared: Rukum, Baglung, Gulmi,
# Arghakhanchi, Palpa, Syangja, Parbat, Kaski, Tanahun, Lamjung, Gorkha, Dhading, Nuwakot, Rasuwa, Kavre,
# Sindhupalchok, Lalitpur, Makwanpur, Sindhuli, Ilam
DOTS = [(82.6, 28.65), (83.3, 28.27), (83.28, 28.07), (83.1, 27.95), (83.6, 27.85), (83.85, 28.0), (83.65, 28.2), (84.0, 28.3),
        (84.25, 27.95), (84.4, 28.22), (84.7, 28.1), (84.9, 27.9), (85.2, 27.95), (85.3, 28.12), (85.65, 27.55), (85.75, 27.85),
        (85.33, 27.5), (85.0, 27.45), (85.95, 27.2), (87.92, 26.92)]
def nepal_frame(d, t, m):
    spaced(d, t, 0.3, m.xy(86.2, 29.6), "CHINA", 44); spaced(d, t, 0.3, m.xy(82.3, 26.6), "INDIA", 44)

def sc_districts(d, t):  # V09
    L = 8; nepal_frame(d, t, NEP)
    t0 = at(L, "spread")
    nepal_map(d, t, NEP, 0.0, coffee={n: t0 + 0.12 * i for i, n in enumerate(COFFEE)}, labels=t0 + 0.4)
    city(d, t, 0.6, NEP, 85.32, 27.70, "KATHMANDU", dx=20, dy=-6)
    chip(d, t, at(L, "National Tea"), "National Tea and Coffee Development Board", 110, AMBER, 46)
    chip(d, t, at(L, "dozens"), "coffee in dozens of hill districts", 1000, GREEN, 44)
    src(d, t, "District borders: Survey Dept. of Nepal / OCHA · coffee areas approximate")

def sc_kavre(d, t):  # V11
    L = 10; nepal_frame(d, t, NEP)
    nepal_map(d, t, NEP, 0.0, coffee={n: at(L, "many others") + 0.05 * i for i, n in enumerate(COFFEE)},
              hot={"Kabhrepalanchok": (AMBER, at(L, "Kavre")), "Gulmi": (AMBER, at(L, "Gulmi"))})
    pin(d, t, at(L, "Kavre"), NEP.xy(*PLACES["KAVRE"]), AMBER, "KAVRE", sz=48)
    pin(d, t, at(L, "Gulmi"), NEP.xy(*PLACES["GULMI"]), AMBER, "GULMI", sz=48, anchor="rm")
    chip(d, t, at(L, "many others"), "+ many other mid-hill districts", 1000, GREEN, 44)

def sc_prod(d, t):  # V12
    L = 11; heading(d, t, "GREEN COFFEE PRODUCED IN NEPAL", 0.0)
    bars(d, t, [("2020/21", 314.5, GREY, at(L, "three hundred")), ("2024/25", 641.9, AMBER, at(L, "six hundred"))], CX() - 500, 880, 1000, 540, 641.9)
    k = ramp(t, at(L, "double"), 0.35)
    if k > 0: stamp(d, CX() + 560, 360, "× 2", k, GREEN, -8, 80)
    src(d, t, "NTCDB figures via OnlineKhabar / Pardafas")

def sc_farmers(d, t):  # V13
    L = 12
    for k in range(30):
        x = 200 + (k % 10) * 90; y = 380 + (k // 10) * 150
        person(d, x, y, ramp(t, at(L, "thirty") + 0.03 * k, 0.25), mix(CREAM, AMBER, (k % 3) / 3), 1.1)
    text(d, (650, 860), "~30,000 farmers", 70, AMBER, "Black", anchor="mm", a=ramp(t, at(L, "farmers"), 0.4))
    a = ramp(t, at(L, "five thousand"), 0.4)
    if a > 0:
        for r in range(6):
            d.rounded_rectangle(P(1220, 300 + r * 80, 1720, 360 + r * 80), radius=20 * S, fill=mix(LEAF, (60, 110, 60), r / 6) + (int(255 * a),))
        text(d, (1470, 860), "5,000+ hectares", 70, GREEN, "Black", anchor="mm", a=a)
    src(d, t, "2024 reports; NTCDB area 2024/25")

def sc_trade2(d, t):  # V14
    L = 13; trade(d, t, L, at(L, "exported"), at(L, "imported"))
    chip(d, t, at(L, "paradox"), "THE PARADOX", 230, RED, 50)

def sc_why(d, t):  # V15
    L = 14; heading(d, t, "WHY?", 0.0)
    for k, (title_, items, col, ts) in enumerate((("NEPALI BEANS", ["small amounts", "costly to grow", "→ buyers abroad pay for quality"], GREEN, at(L, "small amounts")),
                                                   ("IMPORTED COFFEE", ["cheaper", "→ cafés at home", "keeps up with demand"], GREY, at(L, "Cafés at home")))):
        x = CX() + (k * 2 - 1) * 430; a = ramp(t, ts, 0.4)
        if a <= 0: continue
        d.rounded_rectangle(P(x - 380, 260, x + 380, 860), radius=30 * S, fill=col + (int(45 * a),), outline=col + (int(255 * a),), width=5 * S)
        text(d, (x, 340), title_, 58, WHITE, "Black", anchor="mm", a=a)
        for j, s in enumerate(items): text(d, (x, 480 + j * 110), s, 44, CREAM, "Bold", anchor="mm", a=ramp(t, ts + 0.6 + 0.5 * j, 0.35))

def sc_demand(d, t):  # V16
    L = 15; heading(d, t, "HOW MUCH COFFEE DOES NEPAL DRINK?", 0.0)
    x0, x1, y = 200, 1720, 560; sc = (x1 - x0) / 6500
    a = ramp(t, 0.3, 0.4); d.line(P(x0, y, x1, y), fill=CREAM + (int(200 * a),), width=4 * S)
    for v in (0, 2000, 4000, 6000): text(d, (x0 + v * sc, y + 50), f"{v:,} t", 32, CREAM, "Bold", anchor="mm", a=a)
    k = ramp(t, at(L, "from about"), 0.6)
    if k > 0:
        d.rounded_rectangle(P(x0 + 2000 * sc, y - 60, x0 + (2000 + 4000 * k) * sc, y - 10), radius=25 * S, fill=AMBER + (220,))
        text(d, (x0 + 4000 * sc, y - 110), "demand estimates: 2,000 – 6,000 t a year", 42, AMBER, "Black", anchor="mm", a=k)
    k2 = ramp(t, at(L, "far more"), 0.5)
    if k2 > 0:
        d.rounded_rectangle(P(x0, y + 100, x0 + 642 * sc, y + 150), radius=25 * S, fill=GREEN + (int(255 * k2),))
        text(d, (x0 + 642 * sc + 30, y + 125), "grown in Nepal: ~640 t", 42, GREEN, "Black", anchor="lm", a=k2)
    chip(d, t, at(L, "every estimate"), "Nepal drinks far more than it grows", 900, RED, 48)
    src(d, t, "OnlineKhabar, Khabarhub, Ratopati (estimates differ)")

def sc_then(d, t):  # V17
    L = 16; a = ramp(t, 0.3, 0.4)
    text(d, (CX(), 250), "KATHMANDU", 90, AMBER, "Black", anchor="mm", a=a)
    text(d, (CX() - 420, 480), "15–20 YEARS AGO", 56, CREAM, "Black", anchor="mm", a=ramp(t, at(L, "Fifteen"), 0.4))
    text(d, (CX() + 420, 480), "TODAY", 56, GREEN, "Black", anchor="mm", a=ramp(t, at(L, "rare"), 0.4))
    m = ramp(t, at(L, "espresso"), 0.4)
    if m > 0:
        espresso_cup(d, CX() - 420, 680, m, 1.3)
        text(d, (CX() - 420, 840), "espresso machine = rare", 40, CREAM, "Bold", anchor="mm", a=m)
    for k in range(6): café(d, CX() + 250 + (k % 3) * 170, 640 + (k // 3) * 170, ramp(t, at(L, "rare") + 0.1 * k, 0.3), 0.55)

def size_scene(d, t, L, hi):
    heading(d, t, "CAFÉS IN NEPAL: SMALL TO BIG", 0.0)
    labs = [("SMALL", "one machine · a few tables · owner-barista"), ("MIDDLE", "specialty · roast Nepali beans · pour-over · cold brew"), ("BIG", "local chains · dozens of branches · barista schools")]
    for k, (s, sub) in enumerate(labs):
        x = CX() + (k - 1) * 580; on = k == hi; a = ramp(t, 0.2 + 0.15 * k, 0.35) * (1 if on or k < hi else 0.35)
        if k > hi: a *= 0.6
        sc = [0.6, 0.85, 1.1][k]
        for j in range([1, 2, 4][k]): café(d, x - ([0, 60, 150][k]) + j * 100, 430, a, sc * (0.8 if k == 2 else 1))
        col = [AMBER, TEAL, PURPLE][k]
        d.rounded_rectangle(P(x - 260, 600, x + 260, 690), radius=45 * S, fill=col + (int(80 * a),), outline=col + (int(255 * a),), width=(6 if on else 3) * S)
        text(d, (x, 645), s, 52, WHITE, "Black", anchor="mm", a=a)
        if on:
            for j, ln in enumerate(sub.split(" · ")): text(d, (x, 760 + j * 60), ln, 38, CREAM, "Bold", anchor="mm", a=ramp(t, 0.6 + 0.6 * j, 0.35))

def sc_small(d, t): size_scene(d, t, 18, 0)   # V19
def sc_mid(d, t): size_scene(d, t, 19, 1)     # V20
def sc_big(d, t): size_scene(d, t, 20, 2)     # V21

def sc_rival(d, t):  # V23
    L = 22; text(d, (CX(), 200), "THE RIVAL", 70, CREAM, "Black", anchor="mm", a=ramp(t, 0.2, 0.4))
    espresso_cup(d, CX() - 380, 560, ramp(t, 0.3, 0.4), 2.0); chiya_glass(d, CX() + 380, 560, ramp(t, at(L, "tea"), 0.4), 2.2)
    text(d, (CX() - 380, 800), "COFFEE", 64, AMBER, "Black", anchor="mm", a=ramp(t, 0.3, 0.4))
    text(d, (CX() + 380, 800), "TEA", 64, TEA, "Black", anchor="mm", a=ramp(t, at(L, "tea"), 0.4))
    text(d, (CX(), 560), "vs", 80, WHITE, "Black", anchor="mm", a=ramp(t, at(L, "rival"), 0.3))

def sc_scale(d, t):  # V24
    L = 23; heading(d, t, "NEPAL 2023/24: TEA vs COFFEE", 0.0)
    y0 = 900; k1 = ease((t - at(L, "twenty-seven")) / 1.0); k2 = ramp(t, at(L, "dozens"), 0.6)
    d.rectangle(P(CX() - 420, y0 - 520 * k1, CX() - 120, y0), fill=TEA + (255,))
    text(d, (CX() - 270, y0 - 520 * k1 - 50), "TEA ≈ 27,000 t", 50, TEA, "Black", anchor="mm", a=min(1, k1 * 2))
    d.rectangle(P(CX() + 120, y0 - 600 * 501 / 27000 * k2 - 4, CX() + 420, y0), fill=AMBER + (255,))
    text(d, (CX() + 270, y0 - 70), "COFFEE ≈ 500 t", 50, AMBER, "Black", anchor="mm", a=k2)
    d.line(P(CX() - 520, y0, CX() + 520, y0), fill=CREAM + (200,), width=4 * S)
    chip(d, t, at(L, "dozens"), "dozens of times more tea", 220, TEA, 46)
    src(d, t, "NTCDB tea statistics 2023/24; coffee 2023/24 ≈ 501 t (NTCDB via myRepublica)")

def sc_doors2(d, t):  # V26
    L = 25; heading(d, t, "IS COFFEE REPLACING TEA?", 0.0)
    k = ramp(t, at(L, "Not really"), 0.3)
    if k > 0: stamp(d, CX(), 230, "NOT REALLY", k, GREEN, -4, 50)
    door(d, t, at(L, "tea shop"), "CHIYA SHOP", "daily life", CX() - 440, 560, TEA, w=700, h=260)
    door(d, t, at(L, "the café"), "CAFÉ", "meet · work · spend time", CX() + 440, 560, AMBER, w=700, h=260)
    for k2 in range(4): person(d, CX() - 120 + k2 * 80, 900, ramp(t, at(L, "Young people") + 0.1 * k2, 0.3), CREAM, 1.3)

def sc_together(d, t):  # V27
    L = 26; chiya_glass(d, CX() - 200, 520, ramp(t, 0.2, 0.4), 2.0); espresso_cup(d, CX() + 200, 540, ramp(t, 0.4, 0.4), 1.8)
    check(d, CX() - 200, 300, ramp(t, at(L, "next to"), 0.3), GREEN, r=40); check(d, CX() + 200, 300, ramp(t, at(L, "next to"), 0.3), GREEN, r=40)
    text(d, (CX(), 820), "GROWING TOGETHER", 80, GREEN, "Black", anchor="mm", a=ramp(t, at(L, "next to"), 0.4))

def sc_chal(d, t):  # V28
    L = 27; text(d, (CX(), 420), "BRIGHT FUTURE", 80, GREEN, "Black", anchor="mm", a=ramp(t, 0.2, 0.4))
    text(d, (CX(), 600), "REAL CHALLENGES", 100, RED, "Black", anchor="mm", a=ramp(t, at(L, "challenges"), 0.4))

def sc_chal3(d, t):  # V29
    L = 28; heading(d, t, "THE CHALLENGES", 0.0)
    items = [("FEWER HANDS", "young people work abroad", "abroad", BLUE), ("PESTS", "white stem borer", "Pests", RED), ("CONSISTENCY", "many small farms", "small farms", AMBER)]
    for k, (s, sub, w, col) in enumerate(items):
        door(d, t, at(L, w), s, sub, CX() + (k - 1) * 600, 520, col, w=560, h=260)

def sc_process(d, t):  # V30
    L = 29; heading(d, t, "STILL DEVELOPING", 0.0)
    flow(d, t, [("CHERRY", at(L, "Processing")), ("PULPING", at(L, "Processing") + 0.4), ("DRYING", at(L, "grading") - 0.2), ("GRADING", at(L, "grading"))], 450, 300, 1620, sz=46)
    chip(d, t, at(L, "fair"), "fair prices keep farmers growing coffee", 750, GREEN, 48)

def sc_gap(d, t):  # V31
    L = 30; heading(d, t, "OPPORTUNITY 1 · CLOSE THE GAP", 0.0)
    x0, y = 260, 520; sc = 1400 / 6000; k = ramp(t, at(L, "close the gap"), 1.2)
    d.rounded_rectangle(P(x0, y - 50, x0 + 2800 * sc, y + 10), radius=30 * S, fill=GREY + (180,))
    text(d, (x0 + 2800 * sc + 20, y - 20), "demand", 40, CREAM, "Bold", anchor="lm")
    d.rounded_rectangle(P(x0, y + 50, x0 + (640 + 1200 * k) * sc, y + 110), radius=30 * S, fill=GREEN + (255,))
    text(d, (x0 + (640 + 1200 * k) * sc + 20, y + 80), "grown at home", 40, GREEN, "Bold", anchor="lm")
    chip(d, t, at(L, "every good tonne"), "every good tonne already has buyers at home", 800, AMBER, 46)

def sc_spec(d, t):  # V32
    L = 31; heading(d, t, "OPPORTUNITY 2 · QUALITY", 0.0)
    a = ramp(t, at(L, "specialty"), 0.4); r = 200 + 6 * math.sin(t * 4) * a
    d.ellipse(P(CX() - r, 480 - r, CX() + r, 480 + r), fill=AMBER + (int(70 * a),), outline=AMBER + (int(255 * a),), width=8 * S)
    text(d, (CX(), 480), "SPECIALTY", 56, WHITE, "Black", anchor="mm", a=a)
    for k, (s, w) in enumerate((("CAREFUL PICKING", "picking"), ("PROCESSING", "processing"), ("A FARM YOU CAN TRACE", "trace"))):
        pill(d, t, at(L, w), s, CX() + (k - 1) * 560, 800, GREEN, 42)

def sc_skills(d, t):  # V33
    L = 32; heading(d, t, "OPPORTUNITY 3 · SKILLS", 0.0)
    items = [("BARISTA", "baristas", AMBER), ("ROASTER", "roasters", RED), ("TRAINER", "trainers", GREEN), ("COFFEE TASTER", "tasters", BLUE), ("FARM-TOUR GUIDE", "farm-tour", TEAL)]
    for k, (s, w, col) in enumerate(items):
        x = CX() + ((k % 3) - 1) * 580 + (290 if k >= 3 else 0); y = 400 + (k // 3) * 300
        door(d, t, at(L, w), s, "", x, y, col, w=520, h=200)
    chip(d, t, at(L, "farm to the cup"), "connect the farm to the cup", 950, AMBER, 46)

def sc_unlock(d, t):  # V34
    L = 33; lock(d, CX(), 330, ramp(t, 0.2, 0.4), opened=ramp(t, at(L, "Nepali beans"), 0.5))
    a = ramp(t, at(L, "Nepali beans"), 0.4)
    text(d, (CX(), 640), "NEPALI BEANS", 100, AMBER, "Black", anchor="mm", a=a)
    text(d, (CX(), 760), "IN NEPALI CUPS", 100, WHITE, "Black", anchor="mm", a=ramp(t, at(L, "Nepali cups"), 0.4))
    flow(d, t, [("CAFÉS SERVE IT", at(L, "proudly")), ("FARMERS GROW MORE", at(L, "farmers grow")), ("THE CHAIN GROWS", at(L, "whole chain"))], 940, 300, 1620, sz=40)

def sc_recap(d, t):  # V35
    L = 34; heading(d, t, "RECAP", 0.0)
    tl(d, t, [("1938", "first seeds", at(L, "1938")), ("1980s", "a business", at(L, "1980s")), ("× 2", "production", at(L, "doubled")), ("CAFÉS", "city love", at(L, "cities")), ("TEA", "still king", at(L, "tea is")), ("FUTURE", "quality · skills", at(L, "the future"))], y=440)
    text(d, (CX(), 800), "NEPALI BEANS IN NEPALI CUPS", 70, AMBER, "Black", anchor="mm", a=ramp(t, at(L, "Nepali beans"), 0.4))

def D(i): return round(DUR[i] + 1.4, 1)
SCENES = {
    "n_trade": (sc_trade, D(1)), "n_topics": (sc_topics, D(2)), "n_burma": (sc_burma, D(4)), "n_curio": (sc_curio, D(5)), "n_india": (sc_india, D(6)),
    "n_1980s": (sc_1980s, D(7)), "n_districts": (sc_districts, D(8)), "n_kavre": (sc_kavre, D(10)), "n_prod": (sc_prod, D(11)), "n_farmers": (sc_farmers, D(12)),
    "n_trade2": (sc_trade2, D(13)), "n_why": (sc_why, D(14)), "n_demand": (sc_demand, D(15)), "n_then": (sc_then, D(16)), "n_small": (sc_small, D(18)),
    "n_mid": (sc_mid, D(19)), "n_big": (sc_big, D(20)), "n_rival": (sc_rival, D(22)), "n_scale": (sc_scale, D(23)), "n_doors": (sc_doors2, D(25)),
    "n_together": (sc_together, D(26)), "n_chal": (sc_chal, D(27)), "n_chal3": (sc_chal3, D(28)), "n_process": (sc_process, D(29)), "n_gap": (sc_gap, D(30)),
    "n_spec": (sc_spec, D(31)), "n_skills": (sc_skills, D(32)), "n_unlock": (sc_unlock, D(33)), "n_recap": (sc_recap, D(34)),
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
