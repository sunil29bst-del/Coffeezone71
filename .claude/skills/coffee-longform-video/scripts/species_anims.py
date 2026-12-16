#!/usr/bin/env python3
"""Animated explainers for Coffee Zone · Bean to Cup Ep. 1: the 4 coffee species (Arabica, Robusta, Liberica, Excelsa).
Same look as cup_anims.py.

Usage: python3 species_anims.py <out_dir> [name ...]      # render scenes (default: all)
       python3 species_anims.py <out_dir> --stills         # 2 PNGs per scene, for a quick layout check
Maps need Natural Earth 1:110m countries GeoJSON: set GEOJSON=path (default production/video5/data/ne_110m_countries.geojson).

Pieces you can reuse for any bean/origin video:
  bean()       roasted bean seen flat-side up: oval / round / teardrop / almond, with its centre line
  draw_map()   equirectangular country map of a lon/lat box into a screen rectangle, with highlighted countries
  pin(), chip(), card_head()
Times inside each scene are seconds from the start of its voice line (estimated from the word position).
"""
import json, math, os, random, sys
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cup_anims as ca
from cup_anims import P, ramp, ease, mix, text, title, label, leader, AMBER, CREAM, RED, GREEN, ESP, MILK, FOAM, COFFEE

S = ca.S
BLUE = (110, 160, 235)
SP = {  # colour, short facts
    "ARABICA": AMBER, "ROBUSTA": (226, 96, 64), "LIBERICA": GREEN, "EXCELSA": BLUE}
ROAST, ROAST_D, ROAST_L = (104, 58, 30), (62, 32, 16), (150, 92, 52)

# ---------------- beans ----------------
BEAN = {  # length, width, shape, crease
    "ARABICA": (300, 200, "oval", "s"), "ROBUSTA": (250, 214, "round", "straight"),
    "LIBERICA": (410, 236, "tear", "curve"), "EXCELSA": (286, 168, "almond", "curve")}

def bean_pts(L, Wd, shape, n=120):
    pts = []
    for i in range(n):
        u = 2 * math.pi * i / n; c, s = math.cos(u), math.sin(u)
        if shape == "oval":   x, y = L / 2 * c, Wd / 2 * s
        elif shape == "round": x, y = L / 2 * c, Wd / 2 * math.copysign(abs(s) ** 0.85, s)
        elif shape == "almond": x, y = L / 2 * c, Wd / 2 * math.copysign(abs(s) ** 1.45, s)
        else:  # teardrop, one side longer, slightly irregular
            x = L / 2 * c; y = Wd / 2 * s * (1 + 0.30 * c) * (1.0 if s > 0 else 0.86)
            y += 6 * math.sin(3 * u); x += 0.05 * L * s * s * (1 if c > 0 else 0.4)
        pts.append((x, y))
    return pts

def bean(d, cx, cy, name, sc=1.0, ang=0.0, a=1.0, col=None):
    """roasted bean, flat side up, centred at (cx,cy); sc scales it, ang in degrees"""
    if a <= 0: return
    L, Wd, shape, crease = BEAN[name]; L *= sc; Wd *= sc
    ca_, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    def tr(x, y): return (cx + x * ca_ - y * sa, cy + x * sa + y * ca_)
    al = int(255 * a)
    d.polygon([tuple(P(*tr(x + 6 * sc, y + 10 * sc))) for x, y in bean_pts(L, Wd, shape)], fill=(0, 0, 0, int(90 * a)))
    d.polygon([tuple(P(*tr(x, y))) for x, y in bean_pts(L, Wd, shape)], fill=(col or ROAST_D) + (al,))
    d.polygon([tuple(P(*tr(x * 0.93, y * 0.9 - 2 * sc))) for x, y in bean_pts(L, Wd, shape)], fill=(col or ROAST) + (al,))
    d.polygon([tuple(P(*tr(x * 0.55 - 0.12 * L, y * 0.42 - 0.2 * Wd))) for x, y in bean_pts(L, Wd, shape)],
              fill=ROAST_L + (int(110 * a),))
    # centre line
    cl = []
    for i in range(41):
        k = i / 40; x = (-0.40 + 0.80 * k) * L
        if crease == "s": y = 0.07 * Wd * math.sin(2 * math.pi * k)
        elif crease == "curve": y = 0.06 * Wd * math.sin(math.pi * k) + (0.03 * Wd if shape == "tear" else 0)
        else: y = 0
        cl.append(tr(x, y))
    d.line([tuple(P(*p)) for p in cl], fill=(28, 14, 6, al), width=int(9 * sc * S) or S, joint="curve")
    d.line([tuple(P(p[0], p[1] - 5 * sc)) for p in cl], fill=(150, 96, 56, int(120 * a)), width=max(1, int(3 * sc * S)), joint="curve")

def bean_name(d, t, t0, cx, y, name, sz=40, a_mul=1.0):
    a = ramp(t, t0, 0.4) * a_mul
    text(d, (cx, y), name, sz, SP[name], "Black", anchor="mm", a=a)

def chip(d, t, t0, xy, s, col=AMBER, sz=38, anchor="l", fill=True, a_mul=1.0):
    """rounded label box; anchor l = xy is the left edge, m = centre"""
    a = ramp(t, t0, 0.35) * a_mul
    if a <= 0: return 0
    f = ca.font(sz, "ExtraBold"); w = f.getlength(s) / S + 2 * 26; h = sz * 1.55
    x, y = xy; y += (1 - a) * 12
    if anchor == "m": x -= w / 2
    d.rounded_rectangle(P(x, y - h / 2, x + w, y + h / 2), radius=int(h / 2 * S),
                        fill=(col + (int(60 * a),)) if fill else None, outline=col + (int(255 * a),), width=3 * S)
    text(d, (x + 26, y), s, sz, (255, 255, 255), "ExtraBold", anchor="lm", a=a)
    return w

def card_head(d, t, num, name, sci, t_sci=0.6):
    col = SP[name]; a = ramp(t, 0.0, 0.5); dx = (1 - a) * -50
    text(d, (110 + dx, 250), f"NUMBER {num}", 40, CREAM, "Bold", a=a)
    text(d, (104 + dx, 300), name, 132, col, "Black", a=a)
    if sci: text(d, (112, 470), sci, 50, CREAM, "MediumItalic", a=ramp(t, t_sci, 0.5))

# ---------------- maps ----------------
GEO = os.environ.get("GEOJSON", os.path.join(os.path.dirname(__file__), "../../../../production/video5/data/ne_110m_countries.geojson"))
_COUNTRIES = None
def countries():
    global _COUNTRIES
    if _COUNTRIES is None:
        g = json.load(open(GEO)); _COUNTRIES = []
        for f in g["features"]:
            geo = f["geometry"]; polys = geo["coordinates"] if geo["type"] == "MultiPolygon" else [geo["coordinates"]]
            _COUNTRIES.append((f["properties"]["ADMIN"], [p[0] for p in polys]))
    return _COUNTRIES

class Map:
    def __init__(self, lon0, lon1, lat0, lat1, rect):
        self.lon0, self.lon1, self.lat0, self.lat1 = lon0, lon1, lat0, lat1
        x, y, w, h = rect; k = math.cos(math.radians((lat0 + lat1) / 2))
        sx = w / ((lon1 - lon0) * k); sy = h / (lat1 - lat0); self.s = min(sx, sy); self.k = k
        self.ox = x + (w - (lon1 - lon0) * k * self.s) / 2; self.oy = y + (h - (lat1 - lat0) * self.s) / 2
    def xy(self, lon, lat): return (self.ox + (lon - self.lon0) * self.k * self.s, self.oy + (self.lat1 - lat) * self.s)

def draw_map(d, t, m, hl=None, a=1.0):
    """hl: {ADMIN name: (colour, t0)}"""
    if a <= 0: return
    hl = hl or {}
    for name, rings in countries():
        for ring in rings:
            if all(not (m.lon0 - 15 < lon < m.lon1 + 15 and m.lat0 - 15 < lat < m.lat1 + 15) for lon, lat in ring[::4] + ring[-1:]): continue
            pts = [tuple(P(*m.xy(lon, lat))) for lon, lat in ring]
            if len(pts) < 3: continue
            fillc = (70, 50, 36)
            if name in hl:
                col, t0 = hl[name]; fillc = mix(fillc, col, ramp(t, t0, 0.6))
            d.polygon(pts, fill=fillc + (int(255 * a),), outline=(128, 100, 74, int(255 * a)))

def pin(d, t, t0, xy, col=AMBER, lab=None, lab_dx=34, sz=40, anchor="lm"):
    a = ramp(t, t0, 0.35)
    if a <= 0: return
    x, y = xy; pr = 14 + 30 * ((t - t0) % 1.6) / 1.6
    d.ellipse(P(x - pr, y - pr, x + pr, y + pr), outline=col + (int(200 * a * (1 - (pr - 14) / 30)),), width=3 * S)
    d.ellipse(P(x - 12, y - 12, x + 12, y + 12), fill=col + (int(255 * a),), outline=(255, 255, 255, int(255 * a)), width=3 * S)
    if lab:
        tx = x + lab_dx if anchor[0] == "l" else x - lab_dx
        f = ca.font(sz, "ExtraBold"); w = f.getlength(lab) / S
        bx0 = tx - 12 if anchor[0] == "l" else tx - w - 12
        d.rounded_rectangle(P(bx0, y - sz * 0.75, bx0 + w + 24, y + sz * 0.75), radius=10 * S, fill=(20, 12, 8, int(200 * a)))
        text(d, (tx, y), lab, sz, (255, 255, 255), anchor=anchor, a=a)

def glow_blob(d, t, t0, m, pts_lonlat, col):
    a = ramp(t, t0, 0.7)
    if a <= 0: return
    d.polygon([tuple(P(*m.xy(*p))) for p in pts_lonlat], fill=col + (int(120 * a),), outline=col + (int(255 * a),))

AFRICA = Map(-20, 55, -36, 38, (900, 120, 940, 900))
SEA = Map(92, 130, -11, 24, (780, 150, 1080, 860))

# ---------------- scenes ----------------
def topcup(d, a, cx, cy, R):
    d.ellipse(P(cx - R - 24, cy - R - 24, cx + R + 24, cy + R + 24), fill=(246, 244, 239, int(255 * a)))
    for i in range(10):
        rr = R - i * R / 10
        d.ellipse(P(cx - rr, cy - rr, cx + rr, cy + rr), fill=mix((70, 36, 14), (170, 104, 50), i / 9) + (int(255 * a),))

ROW = {"ARABICA": 330, "ROBUSTA": 750, "LIBERICA": 1190, "EXCELSA": 1610}

def sc_hook1(d, t):  # V01: one cup -> two plants
    a = 1 - ramp(t, 1.6, 0.5)
    if a > 0: topcup(d, a, 960, 520, 200 * (1 + 0.05 * t))
    for i, nm in enumerate(("ARABICA", "ROBUSTA")):
        k = ramp(t, 1.8, 0.9); x = 960 + (ROW[nm] + (0 if i == 0 else 0) - 960) * k
        x = 960 + ((-260 if i == 0 else 260)) * k
        bean(d, x, 500, nm, sc=0.4 + 0.6 * k, ang=-20 + 30 * i, a=k)
        bean_name(d, t, 2.6, x, 720, nm, 52)
    text(d, (960, 880), "ONE OF TWO PLANTS", 46, CREAM, "Bold", anchor="mm", a=ramp(t, 3.3, 0.4))

def sc_hook2(d, t):  # V02: four coffees, one argued about
    for i, nm in enumerate(("ARABICA", "ROBUSTA", "LIBERICA", "EXCELSA")):
        if i < 2:
            k = ramp(t, 0.0, 0.9); x0 = 960 + (-260 if i == 0 else 260); x = x0 + (ROW[nm] - x0) * k
            bean(d, x, 500, nm, sc=1 - 0.2 * k, ang=-20 + 30 * i + (20 - 30 * i) * k)
            text(d, (x, 720 - 40 * k), nm, 52 - 8 * k, SP[nm], "Black", anchor="mm")
        else:
            a = ramp(t, 0.7 + 0.3 * (i - 2), 0.5)
            bean(d, ROW[nm], 500 + (1 - a) * 40, nm, sc=0.8, a=a)
            bean_name(d, t, 0.8 + 0.3 * (i - 2), ROW[nm], 680, nm, 44)
    text(d, (960, 180), "4 COFFEES WORTH KNOWING", 64, AMBER, "Black", anchor="mm", a=ramp(t, 0.8, 0.5))
    a = ramp(t, 3.4, 0.4)
    if a > 0:
        x = ROW["EXCELSA"]; r = 52 * (0.6 + 0.4 * a)
        d.ellipse(P(x + 90 - r, 380 - r, x + 90 + r, 380 + r), fill=BLUE + (int(255 * a),))
        text(d, (x + 90, 382), "?", 70, (255, 255, 255), "Black", anchor="mm", a=a)
        text(d, (x, 800), "scientists still argue", 36, CREAM, "SemiBold", anchor="mm", a=a)

def sc_cherry(d, t):  # V05
    cx, cy, R = 620, 560, 230
    a = ramp(t, 0.0, 0.5)
    d.line(P(120, 250, cx - 40, cy - R + 10), fill=(90, 120, 60, int(255 * a)), width=12 * S)
    d.ellipse(P(230, 230, 470, 330), fill=(70, 130, 70, int(255 * a)))
    k = ramp(t, 2.6, 0.8)   # cut open
    d.ellipse(P(cx - R, cy - R, cx + R, cy + R), fill=(196, 30, 40, int(255 * a)))
    d.ellipse(P(cx - R * 0.7, cy - R * 0.75, cx - R * 0.2, cy - R * 0.35), fill=(240, 120, 120, int(120 * a * (1 - k))))
    if k > 0:
        r2 = R * 0.90
        d.ellipse(P(cx - r2, cy - r2, cx + r2, cy + r2), fill=(236, 214, 150, int(255 * k)))
        for sgn in (-1, 1):   # two seeds, flat sides facing each other
            x0 = cx + sgn * 8; bw, bh = 120, 290
            box = P(x0 - bw if sgn < 0 else x0, cy - bh / 2, x0 if sgn < 0 else x0 + bw, cy + bh / 2)
            d.chord(box, 90 if sgn < 0 else 270, 270 if sgn < 0 else 90, fill=(166, 176, 120, int(255 * k)), outline=(110, 120, 70, int(255 * k)), width=3 * S)
    label(d, t, 3.0, (980, 380), "SEED = COFFEE BEAN", "two seeds in each cherry", AMBER, sz=54)
    leader(d, t, 3.0, 700, 520, 970, 420, AMBER)
    label(d, t, 4.8, (980, 600), "COFFEE CHERRY", "the fruit of the coffee plant", (240, 90, 90), sz=54)
    leader(d, t, 4.8, 820, 660, 970, 640, (240, 90, 90))
    x = 980
    for w, t0 in (("SHAPE", 10.4), ("CAFFEINE", 11.0), ("TASTE", 11.8)):
        x += chip(d, t, t0, (x, 840), w, AMBER, 40) + 20
    text(d, (980, 740), "Different plants = different seeds", 40, CREAM, "SemiBold", a=ramp(t, 5.6, 0.5))

def sc_arabica(d, t):  # V06
    card_head(d, t, 1, "ARABICA", "Coffea arabica")
    draw_map(d, t, AFRICA, {"Ethiopia": (AMBER, 4.6), "South Sudan": (AMBER, 5.5)}, a=ramp(t, 0.3, 0.6))
    pin(d, t, 4.6, AFRICA.xy(39.5, 8.5), AMBER, "ETHIOPIA")
    pin(d, t, 5.5, AFRICA.xy(30.5, 7.0), AMBER, "SOUTH SUDAN", anchor="rm")
    text(d, (110, 600), "WILD ORIGIN: highland forests", 38, CREAM, "SemiBold", a=ramp(t, 4.4, 0.4))
    text(d, (110, 720), "GROWN TODAY", 38, AMBER, "Black", a=ramp(t, 6.8, 0.4))
    y = 800
    for w, t0 in (("LATIN AMERICA", 8.4), ("AFRICA", 9.5), ("ASIA", 10.3)):
        chip(d, t, t0, (110, y), w, AMBER, 38); y += 80

def sc_robusta(d, t):  # V10
    card_head(d, t, 2, "ROBUSTA", "Coffea canephora", t_sci=3.3)
    draw_map(d, t, AFRICA, a=ramp(t, 0.3, 0.6))
    region = [(-13, 10), (-8, 11), (0, 9), (10, 7), (20, 6), (30, 4), (31, -2), (28, -7), (20, -8), (12, -5), (9, 0), (2, 5), (-8, 5), (-13, 7)]
    glow_blob(d, t, 6.8, AFRICA, region, SP["ROBUSTA"])
    text(d, AFRICA.xy(12, 1.5), "CENTRAL & WEST AFRICA", 40, (255, 255, 255), "Black", anchor="mm", a=ramp(t, 7.0, 0.4))
    text(d, (110, 600), "lowland forests", 44, CREAM, "SemiBold", a=ramp(t, 6.8, 0.4))
    text(d, (1830, 1030), "native range, simplified", 26, CREAM, "Medium", anchor="rs", a=ramp(t, 7.0, 0.4) * 0.8)

def sc_caffeine(d, t):  # V11 second half: bars at ~3.5 s
    title(d, t, "CAFFEINE", "roughly, compared per bean")
    rows = (("ARABICA", 1.0, "1×"), ("ROBUSTA", 2.0, "up to ~2×"))
    for i, (nm, v, lab) in enumerate(rows):
        y = 420 + i * 220; a = ramp(t, 0.3 + i * 0.6, 0.4)
        text(d, (110, y), nm, 58, SP[nm], "Black", anchor="lm", a=a)
        k = ease((t - 0.6 - i * 1.0) / 1.4) * v
        if k > 0:
            d.rounded_rectangle(P(520, y - 50, 520 + 520 * k, y + 50), radius=20 * S, fill=SP[nm] + (int(255 * a),))
        text(d, (540 + 520 * v, y), lab, 52, (255, 255, 255), "Black", anchor="lm", a=ramp(t, 1.4 + i * 1.0, 0.4))
    a = ramp(t, 3.6, 0.5)
    if a > 0:
        d.rounded_rectangle(P(110, 780, 1350, 900), radius=24 * S, fill=(70, 190, 110, int(50 * a)), outline=GREEN + (int(255 * a),), width=3 * S)
        text(d, (150, 840), "Caffeine is bitter, and it helps protect the plant from insects", 40, (255, 255, 255), "Bold", anchor="lm", a=a)
    text(d, (110, 1010), "Approximate · varies by bean and roast · source: coffee chemistry reviews (e.g. PMC8163633)", 26, CREAM, "Medium", a=ramp(t, 0.8, 0.4) * 0.8)

def sc_vietnam(d, t):  # V14, last part
    draw_map(d, t, SEA, {"Vietnam": (SP["ROBUSTA"], 0.3)}, a=ramp(t, 0.0, 0.4))
    pin(d, t, 0.6, SEA.xy(108.0, 12.7), SP["ROBUSTA"], "VIETNAM", anchor="rm")
    text(d, (110, 380), "VIETNAM", 96, SP["ROBUSTA"], "Black", a=ramp(t, 0.4, 0.4))
    text(d, (110, 500), "the world's biggest", 46, CREAM, "SemiBold", a=ramp(t, 0.8, 0.4))
    text(d, (110, 560), "Robusta producer", 46, CREAM, "SemiBold", a=ramp(t, 0.8, 0.4))
    text(d, (110, 1010), "Source: USDA FAS, Coffee: World Markets and Trade (2026)", 26, CREAM, "Medium", a=ramp(t, 1.0, 0.4) * 0.8)

def sc_liberica(d, t):  # V15
    card_head(d, t, 3, "LIBERICA", "Coffea liberica")
    draw_map(d, t, AFRICA, {"Liberia": (GREEN, 2.6)}, a=ramp(t, 0.3, 0.6))
    pin(d, t, 2.7, AFRICA.xy(-9.4, 6.4), GREEN, "LIBERIA", anchor="rm")
    text(d, (110, 600), "named after Liberia, West Africa", 40, CREAM, "SemiBold", a=ramp(t, 2.7, 0.4))
    a = ramp(t, 6.4, 0.3)
    text(d, (110, 800), "A GIANT", 110 * (0.85 + 0.15 * a), GREEN, "Black", anchor="lm", a=a)

def bush(d, cx, base, h, a, leaf=(64, 128, 62), big=1.0, cherries=12, seed=1):
    rnd = random.Random(seed); al = int(255 * a)
    d.rectangle(P(cx - 10 * big, base - h * 0.35, cx + 10 * big, base), fill=(96, 66, 40, al))
    for _ in range(int(26 * (1 + big) / 2)):
        x = cx + rnd.uniform(-0.38, 0.38) * h * (0.75 if big < 1.5 else 0.6); y = base - rnd.uniform(0.3, 0.98) * h
        rw, rh = 34 * big * rnd.uniform(0.8, 1.2), 18 * big * rnd.uniform(0.8, 1.2)
        d.ellipse(P(x - rw, y - rh, x + rw, y + rh), fill=mix(leaf, (110, 170, 90), rnd.random() * 0.5) + (al,))
    for _ in range(cherries):
        x = cx + rnd.uniform(-0.3, 0.3) * h * (0.75 if big < 1.5 else 0.55); y = base - rnd.uniform(0.35, 0.85) * h; r = 7 * big
        d.ellipse(P(x - r, y - r, x + r, y + r), fill=(200, 36, 40, al))

def sc_tree(d, t):  # V16
    base = 960
    d.line(P(80, base, 1840, base), fill=(120, 90, 60, 255), width=4 * S)
    # person
    a = ramp(t, 0.0, 0.4); px = 300; ph = 300
    d.ellipse(P(px - 26, base - ph, px + 26, base - ph + 52), fill=(230, 222, 210, int(255 * a)))
    d.rounded_rectangle(P(px - 40, base - ph + 60, px + 40, base - 110), radius=24 * S, fill=(230, 222, 210, int(255 * a)))
    d.rectangle(P(px - 34, base - 120, px - 8, base), fill=(230, 222, 210, int(255 * a)))
    d.rectangle(P(px + 8, base - 120, px + 34, base), fill=(230, 222, 210, int(255 * a)))
    text(d, (px, base + 50), "PERSON", 34, CREAM, "Bold", anchor="mm", a=a)
    # arabica bush (as usually grown on farms)
    a2 = ramp(t, 0.3, 0.5); bush(d, 640, base, 330 * (0.6 + 0.4 * a2), a2, big=0.8, cherries=14, seed=3)
    text(d, (640, base + 50), "ARABICA", 34, AMBER, "Black", anchor="mm", a=a2)
    # liberica tree grows
    g = ease((t - 0.6) / 1.8); h = 760 * (0.25 + 0.75 * g)
    if g > 0:
        cx = 1110
        d.polygon([tuple(P(*p)) for p in [(cx - 26, base), (cx + 26, base), (cx + 14, base - h * 0.55), (cx - 14, base - h * 0.55)]], fill=(100, 70, 42, 255))
        rnd = random.Random(9)
        for _ in range(34):
            x = cx + rnd.uniform(-0.33, 0.33) * h; y = base - h * rnd.uniform(0.45, 1.0)
            rw, rh = 64 * rnd.uniform(0.8, 1.2) * (0.5 + 0.5 * g), 30 * rnd.uniform(0.8, 1.2) * (0.5 + 0.5 * g)
            d.ellipse(P(x - rw, y - rh, x + rw, y + rh), fill=mix((52, 112, 56), (96, 160, 80), rnd.random() * 0.6) + (255,))
        ka = ramp(t, 4.9, 0.4)
        for _ in range(16):
            x = cx + rnd.uniform(-0.25, 0.25) * h; y = base - h * rnd.uniform(0.5, 0.9); r = 14
            d.ellipse(P(x - r, y - r, x + r, y + r), fill=(200, 36, 40, int(255 * ka)))
        text(d, (cx, base + 50), "LIBERICA", 34, GREEN, "Black", anchor="mm", a=g)
    x0 = 1560
    for i, (w, t0) in enumerate((("CAN GROW INTO A TREE", 2.0), ("BIG LEAVES", 4.0), ("BIG CHERRIES", 4.9), ("LARGEST BEANS", 6.4))):
        chip(d, t, t0, (1420, 240 + i * 100), w, GREEN, 34)
    text(d, (110, 90), "not to scale · farmed Arabica is usually pruned to stay low", 26, CREAM, "Medium", anchor="la", a=ramp(t, 1.0, 0.4) * 0.8)

def beans_row(d, t, focus, shown, labels):
    """all beans to the same scale; focus is bright, the rest dimmed. labels: [(text, t0)]"""
    for nm in ("ARABICA", "ROBUSTA", "LIBERICA", "EXCELSA"):
        if nm not in shown: continue
        f = nm == focus; a = 1.0 if f else 0.35
        a *= ramp(t, 0.0 if not f else 0.0, 0.4)
        pop = 1 + 0.06 * ramp(t, 0.2, 0.4) * (1 - ramp(t, 0.6, 0.4)) if f else 1
        bean(d, ROW[nm], 460, nm, sc=0.82 * pop, a=a)
        text(d, (ROW[nm], 650), nm, 44 if f else 36, SP[nm], "Black", anchor="mm", a=a)
    text(d, (960, 120), "BEANS SHOWN AT THE SAME SCALE", 34, CREAM, "Bold", anchor="mm", a=ramp(t, 0.2, 0.4) * 0.8)
    x = 0; ws = []
    f = ca.font(44, "ExtraBold")
    total = sum(f.getlength(s) / S + 52 + 24 for s, _ in labels) - 24
    x = 960 - total / 2
    for s, t0 in labels:
        x += chip(d, t, t0, (x, 830), s, SP[focus], 44) + 24

def sc_b_arabica(d, t): beans_row(d, t, "ARABICA", ["ARABICA"], [("OVAL", 0.6), ("CURVY CENTRE LINE", 1.9)])
def sc_b_robusta(d, t): beans_row(d, t, "ROBUSTA", ["ARABICA", "ROBUSTA"], [("SMALLER", 0.6), ("ROUNDER", 1.2), ("STRAIGHTER LINE", 2.3)])
def sc_b_liberica(d, t): beans_row(d, t, "LIBERICA", ["ARABICA", "ROBUSTA", "LIBERICA"], [("BIG & IRREGULAR", 1.2), ("TEARDROP", 3.1), ("ONE SIDE LONGER", 4.0)])
def sc_b_excelsa(d, t): beans_row(d, t, "EXCELSA", ["ARABICA", "ROBUSTA", "LIBERICA", "EXCELSA"], [("SMALLER THAN LIBERICA", 0.9), ("ALMOND-SHAPED", 2.3)])

def flavour(d, t, nm, groups, note=None):
    col = SP[nm]
    bean(d, 430, 470, nm, sc=1.0, ang=-15, a=ramp(t, 0.0, 0.5))
    text(d, (430, 760), nm, 64, col, "Black", anchor="mm", a=ramp(t, 0.1, 0.4))
    text(d, (430, 830), "in the cup", 36, CREAM, "SemiBold", anchor="mm", a=ramp(t, 0.1, 0.4))
    y = 260
    for words in groups:
        x = 860
        for w, t0 in words:
            x += chip(d, t, t0, (x, y), w, col, 46) + 22
        y += 130
    if note:
        s, t0 = note; a = ramp(t, t0, 0.4)
        text(d, (860, y + 20), s, 40, CREAM, "SemiBold", anchor="lm", a=a)

def sc_f_arabica(d, t): flavour(d, t, "ARABICA", [[("SWEETER", 1.4), ("MORE ACIDITY", 2.8)], [("FRUIT", 3.8), ("FLOWERS", 4.3)], [("CARAMEL", 5.0), ("CHOCOLATE", 5.8)]])
def sc_f_robusta(d, t): flavour(d, t, "ROBUSTA", [[("STRONGER", 0.7), ("MORE BITTER", 1.7)], [("NUTTY", 2.6), ("EARTHY", 3.0)], [("DARK CHOCOLATE", 3.5)]])
def sc_f_liberica(d, t): flavour(d, t, "LIBERICA", [[("BOLD", 1.8), ("SMOKY", 2.3), ("WOODY", 3.0)], [("FLORAL OR RIPE-FRUIT AROMA", 4.7)]], ("You either love it… or you don't.", 7.3))
def sc_f_excelsa(d, t): flavour(d, t, "EXCELSA", [[("TART", 1.4), ("FRUITY", 2.0)], [("DARK", 3.2), ("ROASTY", 3.8)]], ("…at the same time", 4.4))

def sc_history(d, t):  # V18
    title(d, t, "WHY LIBERICA SPREAD IN ASIA", "a short history")
    xs = (330, 960, 1590); y = 560
    a = ramp(t, 0.3, 0.6)
    d.line(P(xs[0], y, xs[0] + (xs[2] - xs[0]) * ease((t - 0.3) / 9.5), y), fill=CREAM + (160,), width=4 * S)
    # 1: rust leaf
    a1 = ramp(t, 1.8, 0.5)
    if a1 > 0:
        lx, ly = xs[0], y - 150
        d.ellipse(P(lx - 120, ly - 60, lx + 120, ly + 60), fill=(80, 140, 70, int(255 * a1)))
        d.line(P(lx - 110, ly, lx + 110, ly), fill=(50, 90, 40, int(255 * a1)), width=4 * S)
        rnd = random.Random(4); kr = ramp(t, 2.3, 1.5)
        for _ in range(int(16 * kr)):
            rx, ry, r = lx + rnd.uniform(-90, 90), ly + rnd.uniform(-38, 38), rnd.uniform(8, 18)
            d.ellipse(P(rx - r, ry - r, rx + r, ry + r), fill=(222, 128, 30, int(230 * a1)))
    label(d, t, 1.8, (xs[0], y + 60), "LATE 1800s", "leaf rust hits Arabica", RED, anchor="ma", sz=44)
    text(d, (xs[0], y + 180), "in parts of Asia", 32, CREAM, "Medium", anchor="ma", a=ramp(t, 4.8, 0.4))
    for i, (nm, t0, s1, s2) in enumerate((("LIBERICA", 6.6, "THEN", "some farmers plant Liberica"), ("ROBUSTA", 7.9, "LATER", "most switch to Robusta"))):
        x = xs[i + 1]; a2 = ramp(t, t0, 0.5)
        bean(d, x, y - 150, nm, sc=0.55, a=a2)
        d.ellipse(P(x - 14, y - 14, x + 14, y + 14), fill=SP[nm] + (int(255 * a2),))
        label(d, t, t0, (x, y + 60), s1, s2, SP[nm], anchor="ma", sz=44)
    d.ellipse(P(xs[0] - 14, y - 14, xs[0] + 14, y + 14), fill=RED + (int(255 * a1),))

def sc_sea_lib(d, t):  # V19
    draw_map(d, t, SEA, {"Philippines": (GREEN, 4.6), "Malaysia": (GREEN, 4.9), "Indonesia": (GREEN, 5.2)}, a=ramp(t, 0.0, 0.5))
    text(d, (110, 300), "LIBERICA TODAY", 64, GREEN, "Black", a=ramp(t, 0.2, 0.4))
    chip(d, t, 1.2, (110, 420), "A TINY SHARE OF WORLD COFFEE", GREEN, 36)
    chip(d, t, 4.6, (110, 520), "MOSTLY SOUTHEAST ASIA", GREEN, 36)
    pin(d, t, 6.1, SEA.xy(121.0, 13.8), GREEN, "PHILIPPINES", anchor="lm")
    a = ramp(t, 8.0, 0.4)
    text(d, (110, 680), "“Kapeng Barako”", 60, (255, 255, 255), "BlackItalic", a=a)
    text(d, (110, 760), "the famous Liberica of the Philippines", 34, CREAM, "Medium", a=a)

def sc_sea_exc(d, t):  # V23 last part
    draw_map(d, t, SEA, {"Vietnam": (BLUE, 1.4), "Philippines": (BLUE, 2.3)}, a=ramp(t, 0.0, 0.4))
    text(d, (110, 300), "EXCELSA", 80, BLUE, "Black", a=ramp(t, 0.0, 0.4))
    chip(d, t, 0.2, (110, 430), "GROWN MAINLY IN SOUTHEAST ASIA", BLUE, 34)
    pin(d, t, 1.5, SEA.xy(108.0, 12.7), BLUE, "VIETNAM", anchor="rm")
    pin(d, t, 2.4, SEA.xy(121.0, 13.8), BLUE, "PHILIPPINES", anchor="lm")

def sc_sea_travel(d, t):  # V27
    draw_map(d, t, SEA, {n: (BLUE, 0.4 + 0.2 * i) for i, n in enumerate(("Vietnam", "Philippines", "Malaysia", "Indonesia"))}, a=ramp(t, 0.0, 0.4))
    text(d, (110, 300), "IN SOUTHEAST ASIA?", 64, AMBER, "Black", a=ramp(t, 0.2, 0.4))
    text(d, (110, 400), "look for", 44, CREAM, "SemiBold", a=ramp(t, 1.6, 0.4))
    chip(d, t, 2.0, (110, 500), "LIBERICA", GREEN, 52); chip(d, t, 2.6, (110, 620), "EXCELSA", BLUE, 52)
    text(d, (110, 760), "hard to find anywhere else", 38, CREAM, "SemiBold", a=ramp(t, 4.0, 0.4))

def box(d, t, t0, xy, w, h, s1, s2, col, a_mul=1.0):
    a = ramp(t, t0, 0.45) * a_mul
    if a <= 0: return
    x, y = xy
    d.rounded_rectangle(P(x - w / 2, y - h / 2, x + w / 2, y + h / 2), radius=22 * S, fill=col + (int(50 * a),), outline=col + (int(255 * a),), width=4 * S)
    text(d, (x, y - (18 if s2 else 0)), s1, 44, (255, 255, 255), "Black", anchor="mm", a=a)
    if s2: text(d, (x, y + 30), s2, 30, CREAM, "MediumItalic", anchor="mm", a=a)

def tree_lines(d, t, t0, top, kids, col=CREAM):
    a = ramp(t, t0, 0.45)
    if a <= 0: return
    for k in kids: d.line(P(top[0], top[1], k[0], k[1]), fill=col + (int(200 * a),), width=4 * S)

def sc_exc1(d, t):  # V21
    card_head(d, t, 4, "EXCELSA", None)
    a = ramp(t, 2.6, 0.4)
    if a > 0:
        x, y = 860, 370; r = 50
        d.ellipse(P(x - r, y - r, x + r, y + r), fill=BLUE + (int(255 * a),)); text(d, (x, y + 2), "?", 64, (255, 255, 255), "Black", anchor="mm", a=a)
        text(d, (110, 520), "the one scientists argue about", 44, CREAM, "SemiBold", a=a)
    text(d, (1350, 240), "FOR YEARS (since 2006):", 36, CREAM, "Bold", anchor="mm", a=ramp(t, 3.8, 0.4))
    box(d, t, 4.0, (1350, 400), 560, 120, "Coffea liberica", "one species", GREEN)
    tree_lines(d, t, 6.6, (1350, 460), [(1150, 640), (1550, 640)])
    box(d, t, 6.7, (1150, 700), 400, 120, "LIBERICA", "var. liberica", GREEN)
    box(d, t, 7.7, (1550, 700), 400, 120, "EXCELSA", "var. dewevrei", BLUE)
    text(d, (1350, 830), "grouped as a variety of the same plant", 34, CREAM, "Medium", anchor="mm", a=ramp(t, 7.9, 0.4))

def sc_exc2(d, t):  # V22
    k = ramp(t, 3.6, 1.0); tx = 1350 - 200 * k
    box(d, t, -1, (tx, 400), 560, 120, "Coffea liberica", "", GREEN)
    d.line(P(tx, 460, 1150, 640), fill=CREAM + (200,), width=4 * S)
    if k < 1: d.line(P(tx, 460, 1550, 640), fill=CREAM + (int(200 * (1 - k)),), width=4 * S)
    box(d, t, -1, (1150, 700), 400, 120, "LIBERICA", "Coffea liberica", GREEN)
    box(d, t, -1, (1550 + 110 * k, 700 - 180 * k), 400, 120, "EXCELSA", "Coffea dewevrei" if k > 0.5 else "var. dewevrei", BLUE)
    a = ramp(t, 0.2, 0.4)
    if a > 0:   # DNA helix
        for i in range(40):
            yy = 260 + i * 10; ph = i * 0.45 + t * 2
            x1, x2 = 230 + 60 * math.sin(ph), 230 - 60 * math.sin(ph)
            d.ellipse(P(x1 - 6, yy - 6, x1 + 6, yy + 6), fill=BLUE + (int(255 * a),)); d.ellipse(P(x2 - 6, yy - 6, x2 + 6, yy + 6), fill=AMBER + (int(255 * a),))
            if i % 3 == 0: d.line(P(x1, yy, x2, yy), fill=CREAM + (int(120 * a),), width=2 * S)
    text(d, (360, 330), "2025", 110, BLUE, "Black", a=ramp(t, 1.4, 0.4))
    text(d, (366, 470), "GENETIC STUDY", 50, (255, 255, 255), "Black", a=ramp(t, 0.3, 0.4))
    a2 = ramp(t, 3.7, 0.4)
    text(d, (366, 560), "argued: Excelsa is", 40, CREAM, "SemiBold", a=a2)
    text(d, (366, 620), "ITS OWN SPECIES", 56, GREEN, "Black", a=a2)
    a3 = ramp(t, 5.8, 0.4)
    if a3 > 0:
        d.rounded_rectangle(P(110, 780, 1830, 900), radius=24 * S, fill=AMBER + (int(40 * a3),), outline=AMBER + (int(255 * a3),), width=3 * S)
        text(d, (970, 840), "On a label you may see  EXCELSA  or  LIBERICA (var. dewevrei)", 40, (255, 255, 255), "Bold", anchor="mm", a=a3)
    text(d, (110, 1010), "Sources: Davis et al. 2025 · Kew Plants of the World Online · SCA", 26, CREAM, "Medium", a=ramp(t, 1.0, 0.4) * 0.8)

RECAP = [("ARABICA", "high altitude", "oval", "sweet & fruity", 1.0),
         ("ROBUSTA", "low altitude", "round", "bitter · more caffeine", 5.7),
         ("LIBERICA", "giant tree", "huge, uneven", "smoky & bold", 11.0),
         ("EXCELSA", "mostly SE Asia", "almond-shaped", "tart, fruity & dark", 16.2)]
def sc_recap(d, t):  # V25
    title(d, t, "QUICK RECAP", "the 4 coffee species")
    cols = (130, 640, 1010, 1380); hdr = ("SPECIES", "PLANT", "BEAN", "TASTE")
    for x, h in zip(cols, hdr): text(d, (x + (120 if h == "SPECIES" else 0), 270), h, 30, CREAM, "Bold", a=ramp(t, 0.3, 0.4) * 0.85)
    for i, (nm, pl, bn, ts, t0) in enumerate(RECAP):
        y = 380 + i * 170; a = ramp(t, t0, 0.5); col = SP[nm]
        if a <= 0: continue
        d.rounded_rectangle(P(110, y - 72, 1810, y + 72), radius=22 * S, fill=col + (int(38 * a),), outline=col + (int(200 * a),), width=3 * S)
        bean(d, 175, y, nm, sc=0.32, a=a)
        text(d, (250, y), nm, 50, col, "Black", anchor="lm", a=a)
        for x, s, dt in zip(cols[1:], (pl, bn, ts), (0.9, 1.8, 2.8)):
            text(d, (x, y), s, 40, (255, 255, 255), "Bold", anchor="lm", a=ramp(t, t0 + dt, 0.4))

def sc_pick(d, t):  # V26
    title(d, t, "WHICH ONE FIRST?", "depends on how you drink it")
    ca.cup(d, t, 520, 700, 260, 300, 210, [(0.88, COFFEE, "liquid", 3.5, 0.01)], appear=3.4, handle=True, glass=False)
    text(d, (520, 790), "YOU DRINK IT BLACK", 44, (255, 255, 255), "Black", anchor="mm", a=ramp(t, 3.5, 0.4))
    chip(d, t, 5.0, (520, 890), "a good ARABICA", AMBER, 44, anchor="m")
    ca.cup(d, t, 1400, 700, 300, 230, 190, [(0.28, ESP, "liquid", 6.3, 0.01), (0.5, MILK, "liquid", 6.3, 0.01), (0.14, FOAM, "foam", 6.3, 0.01)], appear=6.2, glass=True)
    text(d, (1400, 790), "STRONG ESPRESSO + MILK", 44, (255, 255, 255), "Black", anchor="mm", a=ramp(t, 6.3, 0.4))
    chip(d, t, 9.4, (1400, 890), "a blend with some ROBUSTA", SP["ROBUSTA"], 44, anchor="m")

SCENES = {
    "s_hook1": (sc_hook1, 5.0), "s_hook2": (sc_hook2, 6.4), "s_cherry": (sc_cherry, 13.6),
    "s_arabica": (sc_arabica, 11.8), "s_b_arabica": (sc_b_arabica, 4.6), "s_f_arabica": (sc_f_arabica, 7.6),
    "s_robusta": (sc_robusta, 9.8), "s_caffeine": (sc_caffeine, 9.2), "s_b_robusta": (sc_b_robusta, 4.8),
    "s_f_robusta": (sc_f_robusta, 6.4), "s_vietnam": (sc_vietnam, 4.2),
    "s_liberica": (sc_liberica, 8.2), "s_tree": (sc_tree, 9.4), "s_b_liberica": (sc_b_liberica, 7.0),
    "s_history": (sc_history, 11.8), "s_sea_lib": (sc_sea_lib, 10.4), "s_f_liberica": (sc_f_liberica, 10.4),
    "s_exc1": (sc_exc1, 10.8), "s_exc2": (sc_exc2, 8.8), "s_b_excelsa": (sc_b_excelsa, 4.8), "s_sea_exc": (sc_sea_exc, 4.4),
    "s_f_excelsa": (sc_f_excelsa, 6.2), "s_recap": (sc_recap, 23.2), "s_pick": (sc_pick, 11.4), "s_sea_travel": (sc_sea_travel, 7.8),
}

def still(name, t, out):
    fn, _ = SCENES[name]; bg = ca.make_bg()
    ov = Image.new("RGBA", bg.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov); fn(d, t)
    bg.paste(ov, (0, 0), ov); bg.resize((960, 540), Image.LANCZOS).save(out)

if __name__ == "__main__":
    ca.SCENES = SCENES
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    if len(sys.argv) > 2 and sys.argv[2] == "--stills":
        names = sys.argv[3:] or list(SCENES)
        for n in names:
            dur = SCENES[n][1]
            for i, f in enumerate((0.45, 0.97)): still(n, dur * f, f"{out}/{n}_{i}.png")
        sys.exit()
    names = sys.argv[2:] or list(SCENES)
    with Pool(min(4, len(names))) as pool:
        for n in pool.imap_unordered(ca.render, [(n, out) for n in names]): print("done", n, flush=True)
