#!/usr/bin/env python3
"""Animated explainers for Coffee Zone · Coffee Knowledge: coffee roast profiles (Video 17).
Builds on process_anims (cherry/bean helpers, coffee_bag, arrow, at() timing via PR_VOICE) and specialty_anims.bean.

Usage: python3 roast_anims.py <out_dir> [name ...]   |   python3 roast_anims.py <out_dir> --stills [name ...]
Voice dir from RO_VOICE (lines.json + durs.json). New pieces: graph()/curve() a roast-curve chart (bean temperature vs
minutes, an ILLUSTRATIVE curve, labelled so), bt() the model curve, stagebar() DRYING | BROWNING | DEVELOPMENT,
rbean() a bean in any roast colour (oily sheen for dark), toast() the bread analogy, small_bag().
`--check` lists every at() word that is missing from its line (at() silently falls back to the start).
"""
import math, os, sys
os.environ["PR_VOICE"] = os.environ["BA_VOICE"] = os.environ.get("RO_VOICE", "/home/user/Coffeezone71/production/video17/voiceover")
from multiprocessing import Pool
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cup_anims as ca
from cup_anims import P, ramp, ease, mix, text, AMBER, CREAM, RED, GREEN
from workflow_anims import check, cross
from interview_anims import CX, heading, chip
from specialty_anims import stamp
from barista_anims import at as _at, pill, lock, DUR, LINES, GREY, BLUE, TEAL, PURPLE, WHITE
from latte_anims import topcup
import process_anims as pa

S = ca.S
MISSING = []
def at(i, w, k=0):
    if w.lower() not in LINES[i].lower(): MISSING.append((i + 1, w))
    return _at(i, w, k)

C_GREEN = (150, 165, 120); C_YEL = (214, 192, 120); C_TAN = (190, 140, 88); C_LIGHT = (160, 105, 62)
C_MED = (120, 74, 44); C_DARK = (66, 40, 28); C_VDARK = (44, 28, 20)
LEVELS = [("LIGHT", C_LIGHT), ("MEDIUM", C_MED), ("DARK", C_DARK)]

# ---------------- pieces ----------------
def rbean(d, x, y, r, a, col, ang=20, oily=False):
    if a <= 0: return
    al = int(255 * a)
    L = Image.new("RGBA", (int(r * 4 * S), int(r * 4 * S)), (0, 0, 0, 0)); dl = ImageDraw.Draw(L); c = r * 2 * S
    dl.ellipse((c - r * 0.75 * S, c - r * S, c + r * 0.75 * S, c + r * S), fill=col + (al,), outline=mix(col, (255, 255, 255), 0.25) + (al,), width=int(2 * S))
    dl.arc((c - r * 0.5 * S, c - r * 0.95 * S, c + r * 0.3 * S, c + r * 0.95 * S), -70, 70, fill=mix(col, (20, 12, 6), 0.55) + (al,), width=int(max(2, r * 0.09) * S))
    if oily: dl.ellipse((c - r * 0.5 * S, c - r * 0.75 * S, c - r * 0.15 * S, c - r * 0.3 * S), fill=(255, 255, 255, int(150 * a)))
    L = L.rotate(ang, resample=Image.BICUBIC); d._image.alpha_composite(L, (int((x - r * 2) * S), int((y - r * 2) * S)))

def roast_col(k):
    """k 0 green → 0.25 yellow → 0.5 tan → 0.7 light brown → 0.85 medium → 1 dark"""
    pts = [(0, C_GREEN), (0.25, C_YEL), (0.5, C_TAN), (0.7, C_LIGHT), (0.85, C_MED), (1.0, C_DARK)]
    for (k0, c0), (k1, c1) in zip(pts, pts[1:]):
        if k <= k1: return mix(c0, c1, max(0, (k - k0) / (k1 - k0)))
    return C_DARK

def bt(m, A=140, k=5.0, tp=1.2, charge=200):
    """illustrative bean-temperature curve (°C) at minute m"""
    if m < tp: return charge - (charge - 90) * (m / tp) ** 0.6
    return 90 + A * (1 - math.exp(-(m - tp) / k))

def m_at(temp, A=140, k=5.0, tp=1.2):
    return tp - k * math.log(1 - (temp - 90) / A)

class Graph:
    def __init__(self, x, y, w, h, tmax=14, y0=40, y1=240):
        self.x, self.y, self.w, self.h, self.tmax, self.y0, self.y1 = x, y, w, h, tmax, y0, y1
    def xy(self, m, c): return (self.x + self.w * m / self.tmax, self.y + self.h * (1 - (c - self.y0) / (self.y1 - self.y0)))

def graph(d, t, g, a, note=True, ylab=True):
    if a <= 0: return
    al = int(255 * a)
    d.rounded_rectangle(P(g.x - 110, g.y - 50, g.x + g.w + 50, g.y + g.h + 100), radius=28 * S, fill=(26, 16, 10, int(220 * a)))
    for c in range(50, 241, 50):
        _, yy = g.xy(0, c); d.line(P(g.x, yy, g.x + g.w, yy), fill=(90, 70, 52, int(120 * a)), width=1 * S)
        if ylab: text(d, (g.x - 18, yy), f"{c}°", 26, GREY, "Bold", anchor="rm", a=a)
    d.line(P(g.x, g.y, g.x, g.y + g.h), fill=CREAM + (al,), width=3 * S)
    d.line(P(g.x, g.y + g.h, g.x + g.w, g.y + g.h), fill=CREAM + (al,), width=3 * S)
    text(d, (g.x + g.w, g.y + g.h + 40), "TIME (minutes) →", 28, GREY, "Bold", anchor="rm", a=a)
    text(d, (g.x - 90, g.y - 22), "BEAN °C", 26, GREY, "Bold", anchor="lm", a=a)
    if note: text(d, (g.x + 6, g.y + g.h + 40), "illustrative curve", 24, GREY, "Bold", anchor="lm", a=a * 0.8)

def curve(d, g, f, m0, m1, col, a, w=7, n=120):
    if a <= 0 or m1 <= m0: return
    pts = [tuple(P(*g.xy(m0 + (m1 - m0) * i / n, f(m0 + (m1 - m0) * i / n)))) for i in range(n + 1)]
    d.line(pts, fill=col + (int(255 * a),), width=w * S, joint="curve")

def marker(d, t, t0, g, m, c, lab, col=AMBER, dx=24, dy=-50, sub=None, anchor="lm"):
    a = ramp(t, t0, 0.35)
    if a <= 0: return
    x, y = g.xy(m, c); r = 13 + 4 * math.sin((t - t0) * 5) * (a >= 1)
    d.ellipse(P(x - r, y - r, x + r, y + r), fill=col + (int(255 * a),), outline=(255, 255, 255, int(255 * a)), width=3 * S)
    d.line(P(x, y, x + dx * 0.6, y + dy * 0.8), fill=col + (int(255 * a),), width=3 * S)
    text(d, (x + dx, y + dy), lab, 38, WHITE, "Black", anchor=anchor, a=a)
    if sub: text(d, (x + dx, y + dy + 42), sub, 28, CREAM, "Bold", anchor=anchor, a=a)

STAGES = [("DRYING", C_YEL), ("BROWNING", C_TAN), ("DEVELOPMENT", C_MED)]
def stagebar(d, t, active, a, y=990):
    if a <= 0: return
    x0, w = 360, 400
    for i, (s, col) in enumerate(STAGES):
        on = i == active; x = x0 + i * (w + 0)
        d.rounded_rectangle(P(x + 6, y - 34, x + w - 6, y + 34), radius=16 * S, fill=col + (int((220 if on else 50) * a),),
                            outline=col + (int(255 * a),), width=3 * S)
        text(d, (x + w / 2, y), s, 34, (30, 18, 10) if on else CREAM, "Black", anchor="mm", a=a)
    xc = x0 + 2 * w; d.line(P(xc, y - 50, xc, y + 50), fill=RED + (int(255 * a),), width=4 * S)
    text(d, (xc, y - 64), "FIRST CRACK", 22, RED, "Black", anchor="mm", a=a)

def toast(d, x, y, w, k, a):
    if a <= 0: return
    al = int(255 * a); col = mix((236, 214, 170), (205, 140, 60), min(1, k * 2)) if k < 0.5 else mix((205, 140, 60), (60, 34, 20), (k - 0.5) * 2)
    crust = mix(col, (40, 22, 10), 0.35)
    h = w * 1.05
    d.rounded_rectangle(P(x - w / 2, y - h / 2 + w * 0.22, x + w / 2, y + h / 2), radius=18 * S, fill=crust + (al,))
    d.ellipse(P(x - w / 2, y - h / 2, x + w / 2, y - h / 2 + w * 0.5), fill=crust + (al,))
    i = 14
    d.rounded_rectangle(P(x - w / 2 + i, y - h / 2 + w * 0.22, x + w / 2 - i, y + h / 2 - i), radius=12 * S, fill=col + (al,))
    d.ellipse(P(x - w / 2 + i, y - h / 2 + i, x + w / 2 - i, y - h / 2 + w * 0.5 - i + 20), fill=col + (al,))

def small_bag(d, x, y, a, lab, sub, col):
    if a <= 0: return
    al = int(255 * a); w, h = 300, 400
    d.polygon(P(x - w / 2, y - h / 2 + 30, x + w / 2, y - h / 2 + 30, x + w / 2 - 8, y + h / 2, x - w / 2 + 8, y + h / 2), fill=(150, 112, 75, al))
    d.rectangle(P(x - w / 2, y - h / 2, x + w / 2, y - h / 2 + 36), fill=(120, 88, 58, al))
    d.rounded_rectangle(P(x - w / 2 + 30, y - 80, x + w / 2 - 30, y + 120), radius=14 * S, fill=(246, 240, 228, al))
    text(d, (x, y - 30), lab, 36, col, "Black", anchor="mm", a=a)
    text(d, (x, y + 50), sub, 26, (70, 50, 35), "Bold", anchor="mm", a=a)

def card(d, x0, y0, x1, y1, col, a):
    if a <= 0: return
    d.rounded_rectangle(P(x0, y0, x1, y1), radius=28 * S, fill=(34, 22, 14, int(235 * a)), outline=col + (int(255 * a),), width=4 * S)

def ambient(d, t):
    """faint beans drifting up behind every scene, so no frame is ever an empty background"""
    for i in range(9):
        ph = (t * 0.035 + i * 0.113) % 1
        x = 110 + (i * 233) % 1720 + 30 * math.sin(t * 0.6 + i); y = 1140 - ph * 1260
        rbean(d, x, y, 26 + (i % 3) * 8, 0.10 + 0.04 * (i % 2), (150, 100, 60), ang=(t * 12 + i * 40) % 360)

def ghost(d, g, f, m1, col, a):
    curve(d, g, f, 0, m1, mix(col, (40, 28, 20), 0.55), a * 0.6, w=4)

def dim_then(t, t_word, early=0.2):
    """alpha: 0.35 from `early`, full from the word"""
    return max(0.35 * ramp(t, early, 0.4), ramp(t, t_word, 0.35))

# ---------------- scenes (index = voice line - 1) ----------------
def sc_hook(d, t):  # V01
    L = 0
    chip(d, t, at(L, "Same"), "SAME GREEN COFFEE · SAME FARM · SAME MACHINE", 110, AMBER, 42)
    for k, (x, col, chips, w0) in enumerate(((CX() - 420, C_LIGHT, [("BRIGHT", "bright"), ("FRUITY", "fruity")], "One cup"),
                                             (CX() + 420, C_DARK, [("DARK CHOCOLATE", "chocolate"), ("SMOKE", "smoke")], "The other"))):
        topcup(d, t, x, 450, 180, at(L, w0))
        rbean(d, x + 230, 600, 46, ramp(t, at(L, w0) + 0.3, 0.4), col, oily=k == 1)
        for i, (s, w) in enumerate(chips): pill(d, t, at(L, w), s, x, 760 + i * 100, (230, 200, 60) if k == 0 else (150, 95, 60), 46)

def sc_curves(d, t):  # V02
    L = 1
    g = Graph(620, 220, 1100, 560, tmax=14)
    rbean(d, 250, 500, 90, ramp(t, 0.1, 0.4), C_GREEN)
    text(d, (250, 650), "GREEN BEAN", 40, C_GREEN, "Black", anchor="mm", a=ramp(t, 0.1, 0.4))
    graph(d, t, g, ramp(t, 0.2, 0.4))
    ghost(d, g, lambda m: bt(m, 140, 3.4, 1.0), 7.0, AMBER, ramp(t, 0.3, 0.5)); ghost(d, g, lambda m: bt(m, 140, 6.0, 1.3), 12.5, RED, ramp(t, 0.3, 0.5))
    text(d, (1170, 150), "SAME BEAN · TWO PATHS", 46, AMBER, "Black", anchor="mm", a=ramp(t, 0.2, 0.4))
    k1 = ramp(t, at(L, "roast profile"), 1.2); k2 = ramp(t, at(L, "heated"), 1.2)
    curve(d, g, lambda m: bt(m, 140, 3.4, 1.0), 0, 0.01 + 7.0 * k1, AMBER, ramp(t, at(L, "roast profile"), 0.2))
    curve(d, g, lambda m: bt(m, 140, 6.0, 1.3), 0, 0.01 + 12.5 * k2, RED, ramp(t, at(L, "heated"), 0.2))
    pill(d, t, at(L, "heated"), "HOW HOT", 1100, 940, AMBER, 44)
    pill(d, t, at(L, "how long"), "HOW LONG", 1450, 940, RED, 44)

def sc_promise(d, t):  # V03
    L = 2
    chip(d, t, at(L, "step by step"), "ROASTING, STEP BY STEP", 120, AMBER, 46)
    a = max(ramp(t, 0.1, 0.4) * 0.8, ramp(t, at(L, "myth"), 0.4))
    card(d, 180, 280, 960, 920, RED, a)
    text(d, (570, 400), "THE BIGGEST MYTH", 46, RED, "Black", anchor="mm", a=a)
    text(d, (570, 520), "DARK ROAST =", 62, WHITE, "Black", anchor="mm", a=a)
    text(d, (570, 600), "MORE CAFFEINE?", 62, WHITE, "Black", anchor="mm", a=a)
    lock(d, 570, 860, a * 0.9)
    pa.coffee_bag(d, t, 1440, 560, ramp(t, 0.3, 0.4), [("ROAST DATE", "?"), ("ROAST LEVEL", "?"), ("FOR", "?"), ("NOTES", "?")])

def sc_toast(d, t):  # V06
    L = 5
    pill(d, t, at(L, "heat"), "HEAT", 760, 150, RED, 50)
    pill(d, t, at(L, "time"), "TIME", 1160, 150, AMBER, 50)
    for i, (w, lab, k) in enumerate((("pale", "PALE & SOFT", 0.05), ("golden", "GOLDEN & SWEET", 0.45), ("dark", "DARK & BITTER", 0.95))):
        x = 480 + i * 480; a = ramp(t, at(L, w), 0.4)
        toast(d, x, 560, 300, 0.05 + (k - 0.05) * ease(ramp(t, at(L, w), 0.8)), ramp(t, 0.1 + 0.12 * i, 0.4))
        text(d, (x, 830), lab, 46, WHITE, "Black", anchor="mm", a=a)
    chip(d, t, 0.15, "like toasting bread", 960, CREAM, 42)

def sc_levelprof(d, t):  # V07
    L = 6
    a1 = dim_then(t, at(L, "roast level"), 0.1); a2 = dim_then(t, at(L, "roast profile"), 0.3)
    card(d, 120, 200, 920, 880, AMBER, a1); card(d, 1000, 200, 1800, 880, PURPLE, a2)
    text(d, (520, 290), "ROAST LEVEL", 62, AMBER, "Black", anchor="mm", a=a1)
    text(d, (520, 370), "how far it goes", 44, CREAM, "Bold", anchor="mm", a=a1)
    for i, (s, col) in enumerate(LEVELS):
        w = ("light", "medium", "dark")[i]; ab = dim_then(t, at(L, w), 0.3 + 0.1 * i)
        rbean(d, 300 + i * 220, 580, 70, ab, col, oily=i == 2)
        text(d, (300 + i * 220, 720), s, 38, WHITE, "Black", anchor="mm", a=ab)
    text(d, (1400, 290), "ROAST PROFILE", 62, PURPLE, "Black", anchor="mm", a=a2)
    text(d, (1400, 370), "the path to get there", 44, CREAM, "Bold", anchor="mm", a=a2)
    g = Graph(1140, 440, 560, 330, tmax=13)
    if a2 > 0:
        d.line(P(g.x, g.y, g.x, g.y + g.h), fill=CREAM + (int(255 * a2),), width=3 * S)
        d.line(P(g.x, g.y + g.h, g.x + g.w, g.y + g.h), fill=CREAM + (int(255 * a2),), width=3 * S)
        ghost(d, g, lambda m: bt(m, 140, 4.8, 1.2), 12, PURPLE, a2)
        k = ramp(t, at(L, "path"), 1.5)
        curve(d, g, lambda m: bt(m, 140, 4.8, 1.2), 0, 0.01 + 12 * k, PURPLE, a2, w=6)
        text(d, (g.x + g.w, g.y + g.h + 34), "heat + time", 30, GREY, "Bold", anchor="rm", a=a2)

def sc_same(d, t):  # V08
    L = 7
    g = Graph(260, 200, 1300, 620, tmax=13)
    graph(d, t, g, ramp(t, 0.1, 0.4))
    end = 205
    mf, ms = m_at(end, 140, 3.2, 1.0), m_at(end, 140, 6.0, 1.3)
    ghost(d, g, lambda m: bt(m, 140, 3.2, 1.0), mf, RED, ramp(t, 0.3, 0.5)); ghost(d, g, lambda m: bt(m, 140, 6.0, 1.3), ms, BLUE, ramp(t, 0.3, 0.5))
    text(d, (g.x + g.w / 2, 150), "SAME END COLOUR · TWO PATHS", 46, AMBER, "Black", anchor="mm", a=ramp(t, 0.2, 0.4))
    kf = ramp(t, at(L, "fast"), 1.0); ks = ramp(t, at(L, "slow"), 1.6)
    curve(d, g, lambda m: bt(m, 140, 3.2, 1.0), 0, 0.01 + mf * kf, RED, ramp(t, at(L, "fast"), 0.2))
    curve(d, g, lambda m: bt(m, 140, 6.0, 1.3), 0, 0.01 + ms * ks, BLUE, ramp(t, at(L, "slow"), 0.2))
    marker(d, t, at(L, "fast") + 0.9, g, mf, end, "FAST & HOT", RED, dx=-30, dy=-80, anchor="rm")
    marker(d, t, at(L, "slow") + 1.5, g, ms, end, "SLOW & GENTLE", BLUE, dx=-30, dy=80, anchor="rm")
    a = ramp(t, at(L, "same colour"), 0.4)
    if a > 0:
        _, yy = g.xy(0, end); d.line(P(g.x, yy, g.x + g.w, yy), fill=AMBER + (int(160 * a),), width=3 * S)
        text(d, (g.x + g.w - 10, yy - 30), "same end colour", 34, AMBER, "Black", anchor="rm", a=a)
    pill(d, t, at(L, "different"), "…but a different taste", CX(), 1000, GREEN, 46)

def sc_turning(d, t):  # V10
    L = 9
    g = Graph(300, 200, 1300, 620, tmax=12)
    graph(d, t, g, ramp(t, 0.1, 0.4))
    ghost(d, g, bt, 11.5, AMBER, ramp(t, 0.2, 0.5))
    k = ramp(t, at(L, "drop"), DUR[L] - at(L, "drop"))
    curve(d, g, bt, 0, 0.01 + 6 * k, AMBER, ramp(t, at(L, "drop"), 0.2))
    marker(d, t, at(L, "drop"), g, 0, 200, "CHARGE", CREAM, dx=40, dy=-40, sub="cold beans in")
    marker(d, t, at(L, "turning point"), g, 1.2, bt(1.2), "TURNING POINT", AMBER, dx=50, dy=60, sub="the lowest reading")
    pill(d, t, at(L, "falls"), "reading falls ↓", 1150, 330, BLUE, 42)
    pill(d, t, at(L, "climb"), "then climbs ↑", 1150, 430, RED, 42)

def sc_drying(d, t):  # V11
    L = 10
    k = ramp(t, at(L, "drying"), max(1, at(L, "yellow") - at(L, "drying") + 0.6)) * 0.27
    for i in range(6):
        rbean(d, 360 + i * 240, 420 + 12 * math.sin(t * 2 + i), 80, ramp(t, 0.1 + 0.05 * i, 0.4), roast_col(k), ang=10 + i * 25)
    text(d, (CX(), 160), "STAGE 1 · DRYING", 64, C_YEL, "Black", anchor="mm", a=ramp(t, 0.1, 0.4))
    pill(d, t, at(L, "Water"), "water leaves the bean", 560, 660, BLUE, 44)
    pill(d, t, at(L, "green to yellow"), "green → yellow", 1360, 660, C_YEL, 44)
    pill(d, t, at(L, "hay"), "smells like hay · bread dough", CX(), 790, CREAM, 44)
    stagebar(d, t, 0, ramp(t, 0.3, 0.4))

def sc_crack(d, t):  # V13
    L = 12
    t0 = at(L, "first crack"); tp = at(L, "pop")
    a = ramp(t, 0.1, 0.4)
    bx, by = 420, 480
    rbean(d, bx, by, 150, a, C_TAN, ang=15)
    if t > tp:
        for j in range(5):
            ph = ((t - tp) * 1.4 + j * 0.37) % 1
            ang = j * 1.3 + 0.4; rr = 170 + ph * 120
            x, y = bx + rr * math.cos(ang), by + rr * math.sin(ang) * 0.9
            al = int(255 * (1 - ph))
            for q in range(3):
                aa = ang + (q - 1) * 0.35
                d.line(P(x, y, x + 30 * math.cos(aa), y + 30 * math.sin(aa)), fill=(255, 230, 160, al), width=4 * S)
        text(d, (bx, by + 250), "POP!  POP!", 60, (255, 230, 160), "Black", anchor="mm", a=ramp(t, tp, 0.3))
    pill(d, t, at(L, "Steam"), "steam + gas inside", bx, 860, CREAM, 40)
    g = Graph(900, 220, 860, 520, tmax=12)
    graph(d, t, g, a)
    mfc = m_at(200)
    k = ramp(t, 0.2, max(0.5, t0 - 0.2))
    curve(d, g, bt, 0, 0.01 + mfc * k, AMBER, a)
    marker(d, t, at(L, "two hundred"), g, mfc, 200, "FIRST CRACK ≈ 200 °C", RED, dx=-30, dy=-90, sub="depends on the machine", anchor="rm")
    stagebar(d, t, 1, ramp(t, 0.3, 0.4))

def sc_dev(d, t):  # V15
    L = 14
    g = Graph(260, 200, 1060, 600, tmax=12)
    graph(d, t, g, ramp(t, 0.1, 0.4))
    mfc, mend = m_at(200), m_at(209)
    curve(d, g, bt, 0, mend, AMBER, ramp(t, 0.1, 0.4))
    a = ramp(t, at(L, "development"), 0.5)
    if a > 0:
        x0, _ = g.xy(mfc, 0); x1, _ = g.xy(mend, 0)
        d.rectangle(P(x0, g.y, x1, g.y + g.h), fill=C_MED + (int(110 * a),))
        text(d, ((x0 + x1) / 2, g.y + g.h - 110), "DEVELOPMENT", 30, WHITE, "Black", anchor="mm", a=a)
        text(d, ((x0 + x1) / 2, g.y + g.h - 70), "TIME", 30, WHITE, "Black", anchor="mm", a=a)
    marker(d, t, 0.3, g, mfc, 200, "FIRST CRACK", RED, dx=-40, dy=70, anchor="rm")
    text(d, (1580, 280), "LONGER DEVELOPMENT", 40, AMBER, "Black", anchor="mm", a=ramp(t, at(L, "longer"), 0.4))
    pill(d, t, at(L, "sweetness"), "+ more sweetness", 1580, 420, GREEN, 44)
    pill(d, t, at(L, "body"), "+ more body", 1580, 540, GREEN, 44)
    pill(d, t, at(L, "acidity"), "– less acidity", 1580, 660, RED, 44)
    stagebar(d, t, 2, ramp(t, 0.3, 0.4))

def sc_share(d, t):  # V16
    L = 15
    text(d, (CX(), 170), "DEVELOPMENT AS A SHARE OF THE ROAST", 52, AMBER, "Black", anchor="mm", a=ramp(t, 0.1, 0.4))
    a = ramp(t, 0.2, 1.0); x0, x1, y = 260, 1660, 420
    if a > 0:
        xs = x0 + (x1 - x0) * 0.78
        d.rounded_rectangle(P(x0, y - 60, x0 + (x1 - x0) * ease(a), y + 60), radius=20 * S, fill=C_TAN + (230,))
        if a > 0.78: d.rounded_rectangle(P(xs, y - 60, x0 + (x1 - x0) * ease(a), y + 60), radius=20 * S, fill=C_MED + (255,))
        text(d, ((x0 + xs) / 2, y), "before first crack", 40, (40, 25, 12), "Black", anchor="mm", a=a)
        if a > 0.9: text(d, ((xs + x1) / 2, y), "development", 34, WHITE, "Black", anchor="mm", a=1)
        text(d, (CX(), y + 120), "whole roast time", 36, GREY, "Bold", anchor="mm", a=a)
    stamp(d, CX(), 720, "A GUIDE, NOT A RULE", ramp(t, at(L, "guide"), 0.3), AMBER, -4, 64)
    pill(d, t, at(L, "no single"), "no single perfect number", CX(), 900, CREAM, 44)

def sc_faults(d, t):  # V19
    L = 18
    for k, (x, col, title, w0, kk, tp, notes) in enumerate((
            (500, RED, "TOO FAST", "Too fast", 2.6, 0.9, [("burnt outside", "scorch"), ("raw & sour inside", "sour")]),
            (1420, BLUE, "TOO SLOW / STALLS", "Too slow", 9.0, 1.4, [("flat", "flat"), ("baked", "baked")]))):
        a = dim_then(t, at(L, w0), 0.1 + 0.2 * k)
        card(d, x - 420, 150, x + 420, 960, col, a)
        text(d, (x, 220), title, 54, col, "Black", anchor="mm", a=a)
        g = Graph(x - 330, 300, 660, 260, tmax=13)
        if a > 0:
            d.line(P(g.x, g.y + g.h, g.x + g.w, g.y + g.h), fill=CREAM + (int(255 * a),), width=3 * S)
            d.line(P(g.x, g.y, g.x, g.y + g.h), fill=CREAM + (int(255 * a),), width=3 * S)
            if k == 0: curve(d, g, lambda m: bt(m, 150, 2.2, 0.8), 0, 0.01 + 6 * ramp(t, at(L, w0), 1.0), col, a, w=6)
            else: curve(d, g, lambda m: bt(m, 105, 4.0, 1.4) if m < 7 else bt(7, 105, 4.0, 1.4) + 1.2 * (m - 7), 0, 0.01 + 13 * ramp(t, at(L, w0), 1.4), col, a, w=6)
        # bean cut open
        ab = ramp(t, at(L, notes[0][1]) - 0.2, 0.4); bx, by = x - 200, 730
        if ab > 0:
            outer = (50, 30, 20) if k == 0 else (150, 110, 75); inner = C_YEL if k == 0 else (160, 120, 85)
            d.ellipse(P(bx - 90, by - 120, bx + 90, by + 120), fill=outer + (int(255 * ab),))
            d.ellipse(P(bx - 55, by - 80, bx + 55, by + 80), fill=inner + (int(255 * ab),))
        for i, (s, w) in enumerate(notes): pill(d, t, at(L, w), s, x + 170, 680 + i * 110, col, 40)

def levels_scene(d, t, L, hi, chips, word_t0):
    for i, (s, col) in enumerate(LEVELS):
        on = i == hi; x = 560 + i * 400; a = ramp(t, 0.1 + 0.1 * i, 0.4) * (1 if on else 0.4)
        rbean(d, x, 260, 95 if on else 70, a, col, oily=i == 2)
        text(d, (x, 410), s, 52 if on else 40, AMBER if on else GREY, "Black", anchor="mm", a=a)
    a = ramp(t, 0.2, 0.4)
    card(d, 360, 480, 1560, 980, LEVELS[hi][1], a)
    text(d, (960, 530), LEVELS[hi][0] + " ROAST TASTES…", 34, GREY, "Black", anchor="mm", a=a)
    topcup(d, t, 590, 740, 125, 0.3)
    rbean(d, 760, 860, 34, ramp(t, 0.5, 0.4), LEVELS[hi][1], oily=hi == 2)
    for i, (s, w) in enumerate(chips):
        pill(d, t, at(L, w), s, 1170, 600 + i * 95, AMBER if i < 2 else CREAM, 42)

def sc_light(d, t):  # V20
    L = 19
    levels_scene(d, t, L, 0, [("BRIGHT ACIDITY", "acidity"), ("FRUITY", "fruity"), ("FLORAL", "floral"), ("TASTE THE ORIGIN", "came from")], "Light")
    chip(d, t, at(L, "came from"), "you taste where the coffee came from", 1010, GREEN, 36)

def sc_medium(d, t):  # V21
    L = 20
    levels_scene(d, t, L, 1, [("BALANCED", "balanced"), ("CARAMEL", "caramel"), ("NUTS", "nuts"), ("SWEETNESS", "sweetness")], "Medium")
    chip(d, t, at(L, "softer"), "softer acidity", 1010, GREEN, 36)

def scale(d, x, y, a, lab, val, col, n, beancol, r=26):
    if a <= 0: return
    al = int(255 * a)
    d.rounded_rectangle(P(x - 200, y, x + 200, y + 70), radius=16 * S, fill=(70, 72, 78, al))
    d.rectangle(P(x - 120, y + 18, x + 120, y + 56), fill=(20, 30, 25, al))
    text(d, (x, y + 37), val, 34, (120, 240, 160), "Black", anchor="mm", a=a)
    d.rounded_rectangle(P(x - 220, y - 20, x + 220, y + 4), radius=10 * S, fill=(160, 165, 172, al))
    for i in range(n):
        rbean(d, x - 160 + (i % 7) * 53, y - 50 - (i // 7) * 44, r, a, beancol, ang=(i * 47) % 180)
    text(d, (x, y + 130), lab, 44, col, "Black", anchor="mm", a=a)

def sc_weight(d, t):  # V23
    L = 22
    scale(d, 520, 520, ramp(t, 0.2, 0.4), "GREEN", "100 g", C_GREEN, 21, C_GREEN)
    a = ramp(t, at(L, "twelve"), 0.4)
    pa.arrow(d, 760, 500, 1140, 500, a, AMBER, 7)
    scale(d, 1400, 520, a, "ROASTED", "≈ 80–88 g", AMBER, 21, C_MED)
    pill(d, t, at(L, "twelve"), "loses about 12–20 % of its weight", CX(), 190, AMBER, 46)
    pill(d, t, at(L, "water"), "mostly water", CX(), 300, BLUE, 42)
    ab = ramp(t, at(L, "bigger"), 0.5)
    rbean(d, 760, 880, 46, ab, C_GREEN); pa.arrow(d, 840, 880, 1060, 880, ab, AMBER, 5); rbean(d, 1160, 880, 46 + 18 * ease(ab), ab, C_MED)
    text(d, (1420, 880), "bigger & lighter", 42, WHITE, "Black", anchor="lm", a=ab)

def sc_myth(d, t):  # V24
    L = 23
    a = ramp(t, 0.1, 0.4)
    card(d, 460, 200, 1460, 760, RED, a)
    text(d, (CX(), 300), "THE MYTH", 50, RED, "Black", anchor="mm", a=a)
    text(d, (CX(), 430), "DARK ROAST =", 80, WHITE, "Black", anchor="mm", a=a)
    text(d, (CX(), 530), "MORE CAFFEINE?", 80, WHITE, "Black", anchor="mm", a=a)
    lock(d, CX(), 720, a * (1 - ramp(t, at(L, "Not really") + 0.4, 0.3)), ramp(t, at(L, "stronger"), 0.6))
    stamp(d, CX(), 880, "NOT REALLY", ramp(t, at(L, "Not really"), 0.3), RED, -6, 80)

def sc_scales(d, t):  # V25
    L = 24
    a1 = ramp(t, at(L, "Gram"), 0.4); a2 = ramp(t, at(L, "scoop"), 0.4)
    card(d, 100, 150, 940, 960, GREEN, a1); card(d, 980, 150, 1820, 960, AMBER, a2)
    text(d, (520, 230), "BY WEIGHT", 58, GREEN, "Black", anchor="mm", a=a1)
    for i, (s, col) in enumerate((("LIGHT", C_LIGHT), ("DARK", C_DARK))):
        x = 330 + i * 380
        scale_mini(d, x, 560, a1, col, 10)
        text(d, (x, 690), s, 40, WHITE, "Black", anchor="mm", a=a1)
    text(d, (520, 820), "≈ the same caffeine", 50, WHITE, "Black", anchor="mm", a=ramp(t, at(L, "same caffeine"), 0.4))
    text(d, (1400, 230), "BY SCOOP", 58, AMBER, "Black", anchor="mm", a=a2)
    for i, (s, col, n) in enumerate((("LIGHT", C_LIGHT, 13), ("DARK", C_DARK, 10))):
        x = 1210 + i * 380; ai = a2
        scoop(d, x, 560, ai, col, n)
        text(d, (x, 690), s, 40, WHITE, "Black", anchor="mm", a=ai)
    text(d, (1400, 820), "light: a little more", 50, WHITE, "Black", anchor="mm", a=ramp(t, at(L, "a little more"), 0.4))
    text(d, (1400, 890), "(its beans are denser)", 38, CREAM, "Bold", anchor="mm", a=ramp(t, at(L, "denser"), 0.4))

def scale_mini(d, x, y, a, col, n):
    if a <= 0: return
    al = int(255 * a)
    d.rounded_rectangle(P(x - 130, y, x + 130, y + 50), radius=12 * S, fill=(70, 72, 78, al))
    text(d, (x, y + 25), "10 g", 30, (120, 240, 160), "Black", anchor="mm", a=a)
    d.rounded_rectangle(P(x - 150, y - 16, x + 150, y + 2), radius=8 * S, fill=(160, 165, 172, al))
    for i in range(n): rbean(d, x - 110 + (i % 5) * 55, y - 44 - (i // 5) * 40, 24, a, col, ang=i * 40, oily=col == C_DARK)

def scoop(d, x, y, a, col, n):
    if a <= 0: return
    al = int(255 * a)
    d.chord(P(x - 140, y - 120, x + 140, y + 60), 0, 180, fill=(150, 158, 168, al))
    d.rectangle(P(x + 130, y - 40, x + 230, y - 20), fill=(150, 158, 168, al))
    for i in range(n): rbean(d, x - 105 + (i % 5) * 52, y - 10 - (i // 5) * 34, 22, a, col, ang=i * 40, oily=col == C_DARK)

def sc_strong(d, t):  # V26
    L = 25
    a = ramp(t, 0.1, 0.4)
    topcup(d, t, 420, 520, 170, 0.1)
    rbean(d, 420, 800, 50, a, C_DARK, oily=True)
    text(d, (980, 420), "STRONG TASTE", 70, AMBER, "Black", anchor="mm", a=a)
    text(d, (980, 540), "≠", 110, RED, "Black", anchor="mm", a=ramp(t, at(L, "but"), 0.3))
    text(d, (980, 670), "MORE CAFFEINE", 70, WHITE, "Black", anchor="mm", a=ramp(t, at(L, "but"), 0.3))
    pill(d, t, at(L, "flavour"), "it's flavour, not caffeine", 980, 840, GREEN, 46)

def sc_bags(d, t):  # V27
    L = 26
    for i, (lab, sub, w, col, note) in enumerate((("ESPRESSO", "roast", "espresso", RED, "often developed a little more"),
                                                  ("FILTER", "roast", "filter", BLUE, "often lighter"),
                                                  ("OMNI", "roast", "omni", GREEN, "made for both"))):
        x = 420 + i * 540; a = dim_then(t, at(L, w), 0.1 + 0.15 * i)
        small_bag(d, x, 480, a, lab, sub, col)
        pill(d, t, at(L, w) + 0.6, note, x, 800, col, 36)
    pill(d, t, at(L, "sweetness"), "→ sweetness", 420, 900, AMBER, 36)

def sc_grind(d, t):  # V29
    L = 28
    heading(d, t, "THE ROAST CHANGES HOW WE BREW", 0.0)
    for k, (x, col, w0, title, rows) in enumerate(((520, C_LIGHT, "Lighter", "LIGHTER ROAST", [("harder to extract", "harder"), ("finer grind", "finer"), ("hotter water", "hotter")]),
                                                   (1400, C_DARK, "Darker", "DARKER ROAST", [("extracts easily", "easily"), ("coarser grind", "coarser"), ("cooler water", "cooler")]))):
        a = dim_then(t, at(L, w0), 0.1 + 0.2 * k)
        card(d, x - 400, 200, x + 400, 960, mix(col, (255, 255, 255), 0.3), a)
        rbean(d, x - 260, 320, 60, a, col, oily=k == 1)
        text(d, (x + 40, 320), title, 52, WHITE, "Black", anchor="mm", a=a)
        for i, (s, w) in enumerate(rows):
            pill(d, t, at(L, w), s, x, 500 + i * 140, AMBER if i == 0 else (GREEN if k == 0 else BLUE), 46)
    chip(d, t, at(L, "often"), "starting points, then taste", 1010, GREY, 34)

def sc_bag(d, t):  # V31
    L = 30
    ts = [at(L, "roast date"), at(L, "roast level"), at(L, "espresso"), at(L, "tasting notes")]
    hl = max([i for i, x in enumerate(ts) if t >= x] or [0])
    pa.coffee_bag(d, t, 700, 560, ramp(t, 0.1, 0.4), [("ROAST DATE", "dd · mm"), ("ROAST LEVEL", "MEDIUM"), ("FOR", "ESPRESSO"), ("NOTES", "CARAMEL")],
                  hl=hl, t_hl=ts[hl])
    for i, (s, col) in enumerate((("1 · ROAST DATE", AMBER), ("2 · ROAST LEVEL", AMBER), ("3 · ESPRESSO OR FILTER", AMBER), ("4 · TASTING NOTES", AMBER))):
        pill(d, t, ts[i], s, 1440, 300 + i * 130, col, 44)
    pill(d, t, at(L, "not just"), "not just a best-before date", 1440, 860, RED, 36)

def sc_choose(d, t):  # V32
    L = 31
    heading(d, t, "PICK BY YOUR TASTE", 0.0)
    for i, (like, s, col, w) in enumerate((("Fruity & bright", "LIGHT", C_LIGHT, "fruity"), ("Sweet & balanced", "MEDIUM", C_MED, "Sweet"),
                                           ("Chocolate, bold, with milk", "DARK", C_DARK, "chocolate"))):
        a = dim_then(t, at(L, w), 0.15 + 0.12 * i); y = 330 + i * 200
        aw = ramp(t, at(L, w), 0.35)
        d.rounded_rectangle(P(240, y - 70, 1680, y + 70), radius=30 * S, fill=(36, 24, 16, int(235 * a)), outline=AMBER + (int(255 * a),), width=4 * S)
        text(d, (300, y), like, 54, WHITE, "Black", anchor="lm", a=aw)
        text(d, (1170, y), "→", 60, AMBER, "Black", anchor="mm", a=a)
        rbean(d, 1290, y, 40, a, col, oily=i == 2)
        text(d, (1620, y), s, 60, AMBER, "Black", anchor="rm", a=a)

def sc_recap(d, t):  # V33
    L = 32
    heading(d, t, "RECAP", 0.0)
    items = [("DRYING", "Drying", C_YEL), ("BROWNING", "browning", C_TAN), ("FIRST CRACK", "first crack", RED),
             ("DEVELOPMENT", "development", C_MED), ("2ND CRACK?", "second crack", C_DARK)]
    for i, (s, w, col) in enumerate(items):
        a = dim_then(t, at(L, w), 0.15 + 0.08 * i); x = 230 + i * 365
        d.rounded_rectangle(P(x - 165, 230, x + 165, 330), radius=20 * S, fill=col + (int(220 * a),))
        text(d, (x, 280), s, 34, (255, 255, 255) if i in (2, 3, 4) else (30, 18, 10), "Black", anchor="mm", a=a)
        if i: text(d, (x - 182, 280), "→", 40, AMBER, "Black", anchor="mm", a=a)
    for i, (k, v, w, col) in enumerate((("LEVEL", "how far you go", "level", AMBER), ("PROFILE", "how you get there", "profile", PURPLE),
                                         ("DARK ROAST", "not higher in caffeine", "caffeine", RED))):
        a = dim_then(t, at(L, w), 0.4 + 0.1 * i); y = 480 + i * 160
        d.rounded_rectangle(P(300, y - 60, 1620, y + 60), radius=26 * S, fill=col + (int(45 * a),), outline=col + (int(255 * a),), width=3 * S)
        text(d, (360, y), k, 52, col, "Black", anchor="lm", a=a)
        text(d, (1560, y), v, 48, WHITE, "Black", anchor="rm", a=a)

def D(i): return round(DUR[i] + 1.4, 1)
SCENES = {
    "r_hook": (sc_hook, D(0)), "r_curves": (sc_curves, D(1)), "r_promise": (sc_promise, D(2)), "r_toast": (sc_toast, D(5)),
    "r_levelprof": (sc_levelprof, D(6)), "r_same": (sc_same, D(7)), "r_turning": (sc_turning, D(9)), "r_drying": (sc_drying, D(10)),
    "r_crack": (sc_crack, D(12)), "r_dev": (sc_dev, D(14)), "r_share": (sc_share, D(15)), "r_faults": (sc_faults, D(18)),
    "r_light": (sc_light, D(19)), "r_medium": (sc_medium, D(20)), "r_weight": (sc_weight, D(22)), "r_myth": (sc_myth, D(23)),
    "r_scales": (sc_scales, D(24)), "r_strong": (sc_strong, D(25)), "r_bags": (sc_bags, D(26)), "r_grind": (sc_grind, D(28)),
    "r_bag": (sc_bag, D(30)), "r_choose": (sc_choose, D(31)), "r_recap": (sc_recap, D(32)),
}

def _amb(fn):
    def g(d, t):
        ambient(d, t); fn(d, t)
    return g
SCENES = {k: (_amb(f), dur) for k, (f, dur) in SCENES.items()}

def still(name, t, out):
    fn, _ = SCENES[name]; bg = ca.make_bg()
    ov = Image.new("RGBA", bg.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov); fn(d, t)
    bg.paste(ov, (0, 0), ov); bg.resize((ca.W // 2, ca.H // 2), Image.LANCZOS).save(out)

if __name__ == "__main__":
    ca.SCENES = SCENES; args = sys.argv[1:]
    if args and args[0] == "--check":
        for n, (fn, dur) in SCENES.items():
            bg = Image.new("RGBA", (ca.W * S, ca.H * S)); fn(ImageDraw.Draw(bg), dur * 0.9)
        print(sorted(set(MISSING)) or "all words found"); sys.exit()
    out = args.pop(0); os.makedirs(out, exist_ok=True)
    if args and args[0] == "--stills":
        for n in (args[1:] or list(SCENES)): still(n, SCENES[n][1] * 0.97, f"{out}/{n}.png")
        sys.exit()
    names = args or list(SCENES)
    with Pool(min(4, len(names))) as pool:
        for n in pool.imap_unordered(ca.render, [(n, out) for n in names]): print("done", n, flush=True)
