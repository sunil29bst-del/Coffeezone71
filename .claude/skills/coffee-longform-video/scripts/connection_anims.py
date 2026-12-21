#!/usr/bin/env python3
"""Animated explainers for Coffee Zone · Barista Academy: Latte art vs customer connection (Video 15).
Builds on barista_anims (at() word timing, pill, lock, café, cupicon), customer_anims (person busts, say() bubbles),
latte_anims (top-view cup, heart shape) and interview/specialty helpers (chip, heading, stamp, flow).

Usage: python3 connection_anims.py <out_dir> [name ...]   |   python3 connection_anims.py <out_dir> --stills [name ...]
Voice dir from CC_VOICE (lines.json + durs.json). New pieces: photo_art() real latte-art photos as the crema (assets/art_heart.png, art_rosetta.png), score() round scoreboard,
lid() takeaway lid, handoff() the four-step hand-off cards, timer().
"""
import math, os, sys
os.environ.setdefault("BA_VOICE", os.environ.get("CC_VOICE", "/home/user/Coffeezone71/production/video15/voiceover"))
from multiprocessing import Pool
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cup_anims as ca
from cup_anims import P, ramp, ease, mix, text, AMBER, CREAM, RED, GREEN
from workflow_anims import check, cross
from interview_anims import CARD, INK, CX, heading, chip, badge, wrap
from specialty_anims import stamp
from customer_anims import person, say
from latte_anims import topcup, heart_pts, white
from barista_anims import at, pill, lock, café, DUR, GREY, BLUE, TEAL, PURPLE, WHITE

S = ca.S
MILK = (246, 242, 232); CREMA = (176, 112, 58)

# ---------------- pieces ----------------
def heart_art(d, cx, cy, size, a):
    if a <= 0: return
    d.polygon([tuple(P(*p)) for p in heart_pts(cx, cy, size, 1.0)], fill=MILK + (int(255 * a),))

def rosetta(d, cx, cy, size, a, leaves=7):
    """rosetta seen from above: stacked crescents, a heart on top, a line pulled through"""
    if a <= 0: return
    al = int(255 * a)
    for i in range(leaves):
        k = i / (leaves - 1); y = cy + size * 0.85 - k * size * 1.45; w = size * (1.05 - 0.55 * k); h = size * 0.30
        d.ellipse(P(cx - w, y - h, cx + w, y + h), fill=MILK + (al,))
        d.ellipse(P(cx - w * 0.86, y - h * 1.15, cx + w * 0.86, y + h * 0.55), fill=CREMA + (al,))
    heart_art(d, cx, cy - size * 0.78, size * 0.32, a)
    d.line(P(cx, cy - size * 0.95, cx, cy + size * 1.05), fill=CREMA + (al,), width=int(5 * S))

ART_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
_ART = {}
def photo_art(d, cx, cy, R, kind, a):
    """paste a real latte-art photo (assets/art_<kind>.png, crema cut to a circle) as the crema of a top-view cup"""
    if a <= 0: return
    n = max(2, int(2 * R * S)); key = (kind, n)
    if key not in _ART:
        if (kind, 0) not in _ART: _ART[(kind, 0)] = Image.open(os.path.join(ART_DIR, f"art_{kind}.png")).convert("RGBA")
        _ART[key] = _ART[(kind, 0)].resize((n, n), Image.LANCZOS)
    im = _ART[key]
    if a < 1:
        im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
    d._image.alpha_composite(im, (int((cx - R) * S), int((cy - R) * S)))

def art_cup(d, t, cx, cy, R, appear, kind="heart", a=None):
    a = topcup(d, t, cx, cy, R, appear, a)
    if kind in ("heart", "rosetta"): photo_art(d, cx, cy, R, kind, a)
    return a

def lid(d, cx, cy, R, a, drop=1.0):
    if a <= 0: return
    y = cy - (1 - drop) * 420; al = int(255 * a)
    d.ellipse(P(cx - R - 30, y - R - 30, cx + R + 30, y + R + 30), fill=(235, 232, 226, al), outline=(190, 185, 178, al), width=6 * S)
    d.ellipse(P(cx - R + 20, y - R + 20, cx + R - 20, y + R - 20), outline=(205, 200, 192, al), width=4 * S)
    d.rounded_rectangle(P(cx - 40, y - R + 40, cx + 40, y - R + 70), radius=12 * S, fill=(150, 140, 130, al))

def phone(d, x, y, a, sc=1.0):
    if a <= 0: return
    al = int(255 * a)
    d.rounded_rectangle(P(x - 26 * sc, y - 48 * sc, x + 26 * sc, y + 48 * sc), radius=int(10 * sc * S), fill=(40, 40, 50, al), outline=(200, 200, 210, al), width=2 * S)
    d.rectangle(P(x - 20 * sc, y - 38 * sc, x + 20 * sc, y + 36 * sc), fill=(90, 150, 220, al))

def score(d, t, art, conn, rnd=None, t0=0.0, draw=0):
    """scoreboard at the top: LATTE ART n · CONNECTION n (draws shown when > 0)"""
    a = ramp(t, t0, 0.4)
    if a <= 0: return
    y = 120
    if rnd: text(d, (CX(), 60), rnd, 40, AMBER, "Black", anchor="mm", a=a)
    for x, lab, n, col in ((CX() - 300, "LATTE ART", art, CREAM), (CX() + 300, "CONNECTION", conn, GREEN)):
        d.rounded_rectangle(P(x - 250, y - 10, x + 250, y + 110), radius=24 * S, fill=(30, 20, 14, int(230 * a)), outline=col + (int(255 * a),), width=4 * S)
        text(d, (x - 220, y + 50), lab, 40, col, "Black", anchor="lm", a=a)
        text(d, (x + 205, y + 50), str(n), 72, WHITE, "Black", anchor="rm", a=a)
    if draw: text(d, (CX(), y + 150), f"+ {draw} DRAW", 32, (200, 195, 190), "Black", anchor="mm", a=a)

def point(d, t, t0, side, s="+1"):
    """'+1' flies into one side of the scoreboard"""
    k = ramp(t, t0, 0.6)
    if k <= 0: return
    x = CX() + (-300 if side == "art" else 300) + 140; y = 520 - k * 330
    text(d, (x, y), s, 80, AMBER if side == "art" else GREEN, "Black", anchor="mm", a=1 - max(0, (k - 0.85) / 0.15))

def timer(d, cx, cy, r, k, a, col=AMBER, lab=None):
    if a <= 0: return
    al = int(255 * a)
    d.ellipse(P(cx - r, cy - r, cx + r, cy + r), outline=CREAM + (al,), width=10 * S)
    if k > 0: d.pieslice(P(cx - r + 16, cy - r + 16, cx + r - 16, cy + r - 16), -90, -90 + 360 * k, fill=col + (int(200 * a),))
    d.rectangle(P(cx - 16, cy - r - 34, cx + 16, cy - r - 8), fill=CREAM + (al,))
    if lab: text(d, (cx, cy + r + 50), lab, 44, WHITE, "Black", anchor="mm", a=a)

def xcard(d, t, t0, s, x, y, w=380, h=150):
    a = ramp(t, t0, 0.35)
    if a <= 0: return
    d.rounded_rectangle(P(x - w / 2, y - h / 2, x + w / 2, y + h / 2), radius=24 * S, fill=(40, 22, 18, int(235 * a)), outline=RED + (int(255 * a),), width=4 * S)
    cross(d, x - w / 2 + 60, y, a, RED, 26)
    text(d, (x + 30, y), s, 38, WHITE, "Black", anchor="mm", a=a)

HAND = [("1", "LOOK UP · SAY THE NAME"), ("2", "ART + HANDLE FACE THE GUEST"), ("3", "NAME THE DRINK + A WARM LINE"), ("4", "CHECK BACK ONCE")]
def handoff(d, t, shows, active=None, y0=300, done=None):
    for i, (n, s) in enumerate(HAND):
        a = ramp(t, shows[i], 0.4)
        if a <= 0: continue
        y = y0 + i * 165; on = i == active; col = AMBER if on or active is None else GREY
        d.rounded_rectangle(P(360, y - 62, 1560, y + 62), radius=28 * S, fill=(36, 24, 16, int(235 * a)), outline=col + (int(255 * a),), width=(6 if on else 3) * S)
        d.ellipse(P(400, y - 42, 484, y + 42), fill=col + (int(255 * a),))
        text(d, (442, y), n, 50, (20, 12, 6), "Black", anchor="mm", a=a)
        text(d, (530, y), s, 50, WHITE if (on or active is None) else (200, 195, 190), "Black", anchor="lm", a=a)
        if done and i < done: check(d, 1490, y, a, GREEN, 30)

def src(d, t, s):
    text(d, (ca.W - 60, ca.H - 40), "Source: " + s, 24, (200, 180, 160), "Medium", anchor="rm", a=ramp(t, 0.5, 0.5))

# ---------------- scenes (index = voice line - 1) ----------------
def sc_hook(d, t):  # V01
    L = 0
    d.line(P(CX(), 150, CX(), 960), fill=(120, 100, 80, int(200 * ramp(t, 0.1, 0.4))), width=3 * S)
    aL = ramp(t, 0.2, 0.5); aR = ramp(t, at(L, "The other"), 0.5)
    art_cup(d, t, 480, 470, 170, 0.2, "rosetta")
    if aL > 0:
        person(d, 480, 800, aL, face="flat", apron=(70, 60, 54)); phone(d, 545, 860, aL, 1.0)
        d.line(P(455, 700, 520, 730), fill=(50, 32, 20, int(255 * aL)), width=4 * S)  # eyes down
    pill(d, t, at(L, "never looks"), "never looks up", 480, 1000, GREY, 40)
    art_cup(d, t, 1440, 470, 170, at(L, "The other"), "heart")
    if aR > 0: person(d, 1440, 800, aR, face="smile", apron=(70, 60, 54))
    say(d, t, at(L, "your name"), 1650, 700, "Sara!", sz=48, w=240)
    pill(d, t, at(L, "a smile"), "a smile · your name", 1440, 1000, GREEN, 40)

def sc_doors(d, t):  # V02
    L = 1
    for k, x in enumerate((CX() - 380, CX() + 380)):
        a = ramp(t, 0.2 + 0.3 * k, 0.5); café(d, x, 620, a, 1.3)
        text(d, (x, 330), "?", 140, AMBER, "Black", anchor="mm", a=ramp(t, at(L, "which"), 0.4))
    a = ramp(t, 0.2, 0.5); art_cup(d, t, CX() - 380, 900, 70, 0.2, "rosetta"); art_cup(d, t, CX() + 380, 900, 70, 0.5, "heart")
    chip(d, t, 0.1, "tomorrow morning…", 140, AMBER, 46)

def sc_loop(d, t):  # V03
    L = 2
    score(d, t, 0, 0, "5 ROUNDS", 0.2)
    a = ramp(t, at(L, "at the end"), 0.5)
    lock(d, CX(), 560, a)
    text(d, (CX(), 790), "THE 10-SECOND HAND-OFF", 64, AMBER, "Black", anchor="mm", a=a)
    pill(d, t, at(L, "uses both"), "uses both", CX(), 900, GREEN, 44)

def sc_milk(d, t):  # V06
    L = 5
    heading(d, t, "MORE THAN DECORATION", 0.0)
    x1, x2, y = CX() - 400, CX() + 400, 520
    art_cup(d, t, x1, y, 190, at(L, "only pour"), "heart")
    a = topcup(d, t, x2, y, 190, at(L, "only pour") + 0.3)
    if a > 0:
        for i in range(26):
            ang = i * 2.4; rr = 30 + (i * 37) % 150
            bx, by = x2 + rr * math.cos(ang), y + rr * math.sin(ang); br = 10 + (i * 7) % 16
            d.ellipse(P(bx - br, by - br, bx + br, by + br), fill=(240, 232, 215, int(200 * a)), outline=(255, 255, 255, int(255 * a)), width=2 * S)
    check(d, x1 + 170, y - 170, ramp(t, at(L, "silky"), 0.4), GREEN, 40); cross(d, x2 + 170, y - 170, ramp(t, at(L, "silky") + 0.2, 0.4), RED, 40)
    pill(d, t, at(L, "well-pulled"), "good crema + silky milk", x1, 800, GREEN, 38); pill(d, t, at(L, "silky") + 0.2, "big bubbles = no pattern", x2, 800, RED, 38)
    chip(d, t, at(L, "quiet sign"), "a clean pattern = made with care", 950, AMBER, 48)

def sc_study(d, t):  # V07
    L = 6
    heading(d, t, "LATTE ART & PRICE", 0.0)
    for k, (x, kind) in enumerate(((CX() - 380, None), (CX() + 380, "heart"))):
        a = topcup(d, t, x, 470, 160, 0.3 + 0.3 * k)
        if kind: photo_art(d, x, 470, 160, "heart", a)
        text(d, (x, 700), "same latte" if not kind else "+ latte art", 42, WHITE, "Black", anchor="mm", a=a)
    k = ramp(t, at(L, "eleven"), 0.6)
    if k > 0:
        stamp(d, CX() + 380, 820, "+11–13 %", k, GREEN, -6, 78)
        text(d, (CX() - 380, 820), "price people expected →", 44, CREAM, "Black", anchor="mm", a=k)
    chip(d, t, at(L, "one study"), "one study · 2015", 975, AMBER, 40)
    src(d, t, "Van Doorn et al., Journal of Sensory Studies, 2015 (expected price, not sales)")

def sc_photo(d, t):  # V08
    L = 7
    a = ramp(t, at(L, "photograph") - 0.6, 0.5)
    art_cup(d, t, CX() - 260, 560, 210, 0.2, "rosetta")
    if a > 0:
        x, y = CX() + 380, 560; al = int(255 * a)
        d.rounded_rectangle(P(x - 170, y - 320, x + 170, y + 320), radius=40 * S, fill=(30, 30, 38, al), outline=(210, 210, 220, al), width=5 * S)
        d.rectangle(P(x - 145, y - 270, x + 145, y + 250), fill=(40, 30, 24, al))
        topcup(d, t, x, y - 10, 110, 0, a); photo_art(d, x, y - 10, 110, "rosetta", a)
        f = ramp(t, at(L, "photograph"), 0.25) * (1 - ramp(t, at(L, "photograph") + 0.3, 0.4))
        if f > 0: d.rectangle(P(x - 145, y - 270, x + 145, y + 250), fill=(255, 255, 255, int(200 * f)))
    chip(d, t, 0.2, "the first impression", 140, AMBER, 48)
    pill(d, t, at(L, "share"), "photographed · shared", CX() + 380, 960, BLUE, 40)

def sc_limits(d, t):  # V09
    L = 8
    heading(d, t, "WHAT LATTE ART CAN'T FIX", 0.0)
    for k, (s, w) in enumerate((("SOUR SHOT", "sour"), ("WRONG DRINK", "wrong"), ("LONG WAIT", "long wait"), ("COLD WELCOME", "cold"))):
        xcard(d, t, at(L, w), s, CX() + (-330 if k % 2 == 0 else 330), 430 + (k // 2) * 230, 560, 170)
    a = ramp(t, at(L, "limits"), 0.4); art_cup(d, t, CX(), 880, 90, at(L, "limits"), "rosetta")

def sc_lid(d, t):  # V10
    L = 9
    art_cup(d, t, CX(), 560, 230, 0.1, "rosetta")
    k = ease((t - at(L, "lid on") + 0.3) / 0.6)
    if k > 0: lid(d, CX(), 560, 230, min(1, k * 1.5), k)
    chip(d, t, 0.1, "takeaway", 140, AMBER, 48)
    chip(d, t, at(L, "may never"), "the guest may never see the art", 960, RED, 46)

def sc_four(d, t):  # V12
    L = 11
    heading(d, t, "CUSTOMER CONNECTION", 0.0, GREEN)
    for k, (s, sub, w, col) in enumerate((("GREET", "warmly", "greet", AMBER), ("LISTEN", "to the order", "listen", TEAL),
                                          ("REMEMBER", "the regulars", "remember", BLUE), ("FIX IT", "fast", "fix", GREEN))):
        a = ramp(t, at(L, w), 0.4); x = 300 + k * 440
        if a <= 0: continue
        d.rounded_rectangle(P(x - 190, 360 - (1 - a) * 20, x + 190, 700), radius=30 * S, fill=col + (int(60 * a),), outline=col + (int(255 * a),), width=4 * S)
        text(d, (x, 450), str(k + 1), 90, col, "Black", anchor="mm", a=a)
        text(d, (x, 570), s, 52, WHITE, "Black", anchor="mm", a=a)
        text(d, (x, 640), sub, 34, (230, 220, 205), "Bold", anchor="mm", a=a)
    chip(d, t, at(L, "four simple"), "4 simple things", 860, GREEN, 46)

def sc_usual(d, t):  # V13
    L = 12
    a = ramp(t, 0.2, 0.5)
    person(d, CX() - 330, 700, a, face="smile", apron=(70, 60, 54)); person(d, CX() + 330, 700, ramp(t, 0.4, 0.5), col=(225, 190, 160), face="smile")
    say(d, t, at(L, "usual"), CX() - 150, 520, "The usual?", sz=52, w=380)
    check(d, CX() + 330, 420, ramp(t, at(L, "telling"), 0.4), GREEN, 40)
    chip(d, t, at(L, "you matter"), "\"you matter here\"", 960, GREEN, 50)

def sc_round(L, n, title, icon, winner, sc0, sc1, draw0=0, draw1=0, word="Point"):
    def f(d, t):
        tw = at(L, word) if word else DUR[L] + 9
        after = t >= tw + 0.6
        a_, c_ = (sc1 if after else sc0); dr = draw1 if after else draw0
        score(d, t, a_, c_, f"ROUND {n}", 0.0, dr)
        text(d, (CX(), 360), title, 72, WHITE, "Black", anchor="mm", a=ramp(t, 0.2, 0.4))
        icon(d, t, L)
        if winner == "art": point(d, t, tw, "art")
        elif winner == "conn": point(d, t, tw, "conn")
        elif winner == "draw":
            k = ramp(t, tw, 0.4)
            if k > 0: stamp(d, CX(), 950, "DRAW", k, GREY, -6, 70)
    return f

def ic_look(d, t, L):
    art_cup(d, t, CX(), 640, 200, 0.3, "rosetta")
    pill(d, t, at(L, "beautiful"), "beautiful art wins", CX(), 920, CREAM, 44)

def ic_taste(d, t, L):
    for k, (s, col) in enumerate((("ESPRESSO", CREMA), ("MILK", MILK))):
        x = CX() - 260 + k * 520; a = ramp(t, at(L, "espresso" if k == 0 else "milk"), 0.4)
        if a <= 0: continue
        d.ellipse(P(x - 120, 520, x + 120, 760), fill=col + (int(255 * a),))
        text(d, (x, 640), s, 40, INK if k else WHITE, "Black", anchor="mm", a=a)
    text(d, (CX(), 640), "+", 80, WHITE, "Black", anchor="mm", a=ramp(t, at(L, "milk"), 0.4))
    pill(d, t, at(L, "not the pattern"), "not the pattern · not the smile", CX(), 810, GREY, 40)

def ic_rush(d, t, L):
    a = ramp(t, at(L, "Ten people"), 0.4)
    for i in range(10):
        x = 300 + i * 145; cupk = ramp(t, at(L, "Ten people") + i * 0.07, 0.3)
        if cupk > 0:
            al = int(255 * cupk)
            d.polygon(P(x - 45, 500, x + 45, 500, x + 34, 600, x - 34, 600), fill=CREAM + (al,))
    timer(d, CX(), 760, 90, min(1, max(0, (t - at(L, "Ten people")) / 4)), a)
    pill(d, t, at(L, "simple heart"), "simple heart + friendly word", CX() - 400, 940, GREEN, 38)
    pill(d, t, at(L, "slow swan"), "slow swan", CX() + 420, 940, GREY, 38)

def ic_takeaway(d, t, L):
    art_cup(d, t, CX(), 640, 170, 0.2, "rosetta")
    k = ease((t - at(L, "lid is on") + 0.2) / 0.6)
    if k > 0: lid(d, CX(), 640, 170, min(1, k * 1.5), k)
    pill(d, t, at(L, "remembers"), "how you treated them", CX(), 940, GREEN, 44)

def ic_mistake(d, t, L):
    xcard(d, t, at(L, "wrong drink"), "WRONG DRINK", CX() - 380, 560, 520, 150)
    a = ramp(t, at(L, "calm apology"), 0.4)
    if a > 0:
        d.rounded_rectangle(P(CX() + 120, 485, CX() + 640, 635), radius=24 * S, fill=(18, 40, 24, int(235 * a)), outline=GREEN + (int(255 * a),), width=4 * S)
        check(d, CX() + 180, 560, a, GREEN, 26)
        text(d, (CX() + 400, 560), "SORRY + REMAKE", 38, WHITE, "Black", anchor="mm", a=a)
    text(d, (CX(), 560), "→", 70, AMBER, "Black", anchor="mm", a=a)
    pill(d, t, at(L, "No pattern"), "no pattern can fix it", CX() - 380, 760, GREY, 38)
    person(d, CX() + 380, 820, ramp(t, at(L, "remake"), 0.4), col=(225, 190, 160), face="smile", sc=0.7)

def sc_final(d, t):  # V19
    L = 18
    score(d, t, 1, 3, "FINAL SCORE", 0.0, 1)
    k = ramp(t, at(L, "connection three"), 0.5)
    if k > 0: stamp(d, CX() + 300, 520, "WINNER", k, GREEN, -8, 80)

def sc_verdict(d, t):  # V20
    L = 19
    a = ramp(t, 0.2, 0.5)
    text(d, (CX(), 300), "CUSTOMER CONNECTION", 84, GREEN, "Black", anchor="mm", a=a)
    text(d, (CX(), 400), "MATTERS MORE", 84, WHITE, "Black", anchor="mm", a=a)
    pill(d, t, at(L, "Guests come"), "guests come back for the people", CX(), 560, AMBER, 46)
    k = ramp(t, at(L, "twist"), 0.4)
    if k > 0: stamp(d, CX(), 800, "BUT…", k, AMBER, -6, 90)

def sc_message(d, t):  # V21
    L = 20
    heading(d, t, "LATTE ART IS PART OF THE CONNECTION", 0.0)
    art_cup(d, t, CX() - 330, 560, 200, 0.2, "rosetta")
    say(d, t, at(L, "I made"), CX() + 400, 540, "I made this for you.", sz=56, w=600)
    k = ramp(t, at(L, "right way"), 0.4)
    if k > 0: text(d, (CX() - 330, 820), "handed the right way", 40, CREAM, "Black", anchor="mm", a=k)
    chip(d, t, at(L, "right order"), "don't choose one · put them in order", 960, AMBER, 46)

def sc_order(d, t):  # V22
    L = 21
    heading(d, t, "AT MY BAR, WE TRAIN IN THIS ORDER", 0.0)
    for k, (n, s, w, col) in enumerate((("1", "PEOPLE", "people", GREEN), ("2", "A GREAT DRINK", "great drink", AMBER), ("3", "THE ART ON TOP", "art on top", CREAM))):
        a = ramp(t, at(L, w), 0.4); y = 330 + k * 200
        if a <= 0: continue
        d.rounded_rectangle(P(460, y, 1460, y + 150), radius=30 * S, fill=col + (int(50 * a),), outline=col + (int(255 * a),), width=4 * S)
        text(d, (540, y + 75), n, 80, col, "Black", anchor="mm", a=a)
        text(d, (640, y + 75), s, 60, WHITE, "Black", anchor="lm", a=a)

def sc_newbie(d, t):  # V23
    L = 22
    heading(d, t, "NEW BARISTAS START WITH THE GUEST", 0.0, GREEN)
    for k, (s, w) in enumerate((("Greet everyone", "greet"), ("Repeat the order back", "repeat"), ("Get the name right", "name"))):
        a = ramp(t, at(L, w), 0.4); y = 400 + k * 160
        check(d, 560, y, a, GREEN, 38); text(d, (630, y), s, 60, WHITE, "Black", anchor="lm", a=a)
    k = ramp(t, at(L, "name"), 0.4)
    if k > 0:
        al = int(255 * k); x, y = 1500, 560
        d.polygon(P(x - 110, y - 150, x + 110, y - 150, x + 85, y + 150, x - 85, y + 150), fill=(245, 242, 236, al))
        text(d, (x, y - 20), "Sara", 54, INK, "Black", anchor="mm", a=k)

def sc_rush(d, t):  # V26
    L = 25
    a = ramp(t, 0.2, 0.4)
    timer(d, CX() - 360, 540, 170, min(1, t / max(1, DUR[L])), a, RED, "THE RUSH")
    art_cup(d, t, CX() + 360, 540, 170, at(L, "simple"), "heart")
    pill(d, t, at(L, "simple"), "keep it simple", CX() + 360, 790, AMBER, 44)
    chip(d, t, at(L, "Speed"), "speed + a smile come first", 950, GREEN, 50)

def sc_unlock(d, t):  # V27
    L = 26
    a = ramp(t, 0.1, 0.4); op = ramp(t, at(L, "promised"), 0.6)
    lock(d, CX(), 470, a, op)
    text(d, (CX(), 720), "THE 10-SECOND HAND-OFF", 72, AMBER, "Black", anchor="mm", a=a)
    pill(d, t, at(L, "every drink"), "how every drink leaves our bar", CX(), 860, GREEN, 46)

def sc_hand(i):
    L = 27 + i
    def f(d, t):
        shows = [0.0 if j < i else (0.2 if j == i else 99) for j in range(4)]
        heading(d, t, "THE 10-SECOND HAND-OFF", 0.0)
        handoff(d, t, shows, active=i, done=i)
    return f

def sc_ten(d, t):  # V32
    L = 31
    heading(d, t, "THE 10-SECOND HAND-OFF", 0.0)
    handoff(d, t, [0.0] * 4, None, y0=270, done=4)
    timer(d, 1720, 520, 110, min(1, t / 2.2), ramp(t, 0.1, 0.4), GREEN, "10 s")
    chip(d, t, at(L, "where"), "where latte art and connection meet", 960, AMBER, 46)

def sc_recap(d, t):  # V33
    L = 32
    heading(d, t, "RECAP", 0.0)
    items = [("Latte art = care + first impression", "shows care", CREAM), ("Connection = why guests come back", "Connection is", GREEN),
             ("Train: people → drink → art", "Train people", AMBER), ("Finish with the 10-second hand-off", "finish every", TEAL)]
    for k, (s, w, col) in enumerate(items):
        a = ramp(t, at(L, w), 0.4); y = 330 + k * 150
        if a <= 0: continue
        d.ellipse(P(380, y - 22, 424, y + 22), fill=col + (int(255 * a),))
        text(d, (460, y), s, 56, WHITE, "Black", anchor="lm", a=a)

def D(i): return round(DUR[i] + 1.4, 1)
SCENES = {
    "c_hook": (sc_hook, D(0)), "c_doors": (sc_doors, D(1)), "c_loop": (sc_loop, D(2)), "c_milk": (sc_milk, D(5)),
    "c_study": (sc_study, D(6)), "c_photo": (sc_photo, D(7)), "c_limits": (sc_limits, D(8)), "c_lid": (sc_lid, D(9)),
    "c_four": (sc_four, D(11)), "c_usual": (sc_usual, D(12)),
    "c_r1": (sc_round(13, 1, "THE FIRST LOOK", ic_look, "art", (0, 0), (1, 0)), D(13)),
    "c_r2": (sc_round(14, 2, "TASTE", ic_taste, "draw", (1, 0), (1, 0), 0, 1, "draw"), D(14)),
    "c_r3": (sc_round(15, 3, "THE MORNING RUSH", ic_rush, "conn", (1, 0), (1, 1), 1, 1), D(15)),
    "c_r4": (sc_round(16, 4, "TAKEAWAY", ic_takeaway, "conn", (1, 1), (1, 2), 1, 1), D(16)),
    "c_r5": (sc_round(17, 5, "A MISTAKE", ic_mistake, "conn", (1, 2), (1, 3), 1, 1), D(17)),
    "c_final": (sc_final, D(18)), "c_verdict": (sc_verdict, D(19)), "c_message": (sc_message, D(20)), "c_order": (sc_order, D(21)),
    "c_newbie": (sc_newbie, D(22)), "c_rush": (sc_rush, D(25)), "c_unlock": (sc_unlock, D(26)),
    "c_h1": (sc_hand(0), D(27)), "c_h2": (sc_hand(1), D(28)), "c_h3": (sc_hand(2), D(29)), "c_h4": (sc_hand(3), D(30)),
    "c_ten": (sc_ten, D(31)), "c_recap": (sc_recap, D(32)),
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
