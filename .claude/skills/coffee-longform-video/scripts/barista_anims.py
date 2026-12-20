#!/usr/bin/env python3
"""Animated explainers for Coffee Zone · Barista Academy: Who is a barista? Job, skills and the career path to café owner
(Video 13). Same look as cup_anims.py; builds on interview_anims.py (chip, heading, badge, wrap) and specialty_anims.py
(stamp, flow).

Usage: python3 barista_anims.py <out_dir> [name ...]   |   python3 barista_anims.py <out_dir> --stills [name ...]
Timings follow the words: at(i, "word") = the moment that word is said in voice line i (character share of the line),
read from BA_VOICE (lines.json + durs.json). New pieces: stairs() the career staircase, door() a side-door card,
tile() a numbered job tile, photo_card() a photo in a frame (PHOTO = Sunil's training photo).
"""
import json, math, os, sys
from multiprocessing import Pool
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cup_anims as ca
from cup_anims import P, ramp, ease, mix, text, AMBER, CREAM, RED, GREEN
from workflow_anims import check, cross
from interview_anims import CARD, INK, CX, heading, chip, badge, wrap
from specialty_anims import stamp, flow

S = ca.S
GREY = (150, 150, 160); BLUE = (110, 170, 230); TEAL = (70, 180, 170); PURPLE = (170, 120, 220); WHITE = (255, 255, 255)
VOICE = os.environ.get("BA_VOICE", "/home/user/Coffeezone71/production/video13/voiceover")
PHOTO = os.environ.get("BA_PHOTO", "/root/.claude/uploads/8bfbf637-501a-5165-b07b-d0f9d9bf48a7/d2977077-image.jpg")
LINES = json.load(open(f"{VOICE}/lines.json")); DUR = json.load(open(f"{VOICE}/durs.json"))
LEAD = 0.25

def at(i, word, k=0):
    """seconds into the animation for line i (0-based) when `word` (k-th match) is said"""
    s = LINES[i].lower(); p = -1
    for _ in range(k + 1): p = s.find(word.lower(), p + 1)
    return LEAD + DUR[i] * max(p, 0) / len(s)

# ---------------- pieces ----------------
STEPS = [("BARISTA", "makes drinks · serves guests", AMBER), ("SENIOR BARISTA", "or shift supervisor", AMBER),
         ("ASSISTANT MANAGER", "", TEAL), ("CAFÉ MANAGER", "team · schedule · stock · costs", TEAL), ("AREA MANAGER", "several cafés", PURPLE)]

def stairs(d, t, shows, hi=None, x0=170, y0=930, sx=330, sy=125, labels=True, owner=None, oxy=(1690, 330)):
    """career staircase: shows[i] = time step i appears; hi = highlighted step; owner = time the key/café appears on top"""
    for i, ts in enumerate(shows):
        a = ramp(t, ts, 0.4)
        if a <= 0: continue
        x = x0 + i * sx; y = y0 - i * sy; lab, sub, col = STEPS[i]
        on = hi is None or i == hi; al = 255 if on else 120
        dy = (1 - a) * 30
        d.rounded_rectangle(P(x, y - 40 + dy, x + sx - 16, y + 40 + dy), radius=14 * S, fill=mix((60, 42, 28), col, 0.55 if on else 0.15) + (int(al * a),),
                            outline=col + (int(255 * a),), width=(6 if i == hi else 3) * S)
        if labels:
            text(d, (x + (sx - 16) / 2, y - 6 + dy), lab, 25 if len(lab) > 14 else 32, WHITE, "Black", anchor="mm", a=a * (1 if on else 0.6))
            if sub and (hi == i or hi is None):
                text(d, (x + (sx - 16) / 2, y + 66 + dy), sub, 26, CREAM, "Bold", anchor="mm", a=a * (1 if on else 0.6))
        text(d, (x + 30, y - 72 + dy), str(i + 1), 34, col, "Black", anchor="mm", a=a * 0.9)
    if owner is not None:
        a = ramp(t, owner, 0.5)
        if a > 0:
            x, y = oxy
            café(d, x, y, a, 1.0 + 0.04 * math.sin(t * 4) * a)
            text(d, (x, y + 150), "YOUR OWN CAFÉ", 44, AMBER, "Black", anchor="mm", a=a)

def café(d, x, y, a, sc=1.0):
    al = int(255 * a); w, h = 220 * sc, 150 * sc
    d.rectangle(P(x - w / 2, y - h / 2 + 30, x + w / 2, y + h / 2 + 30), fill=(245, 230, 205, al))
    d.polygon(P(x - w / 2 - 20, y - h / 2 + 34, x, y - h / 2 - 50, x + w / 2 + 20, y - h / 2 + 34), fill=AMBER + (al,))
    for k in range(5):  # awning stripes
        xs = x - w / 2 + k * w / 5
        d.rectangle(P(xs, y - h / 2 + 30, xs + w / 10, y - h / 2 + 58), fill=RED + (al,))
    d.rectangle(P(x - 30 * sc, y + 10, x + 30 * sc, y + h / 2 + 30), fill=(90, 55, 30, al))
    d.rectangle(P(x - w / 2 + 18, y + 6, x - 50 * sc, y + 60), fill=(150, 200, 230, al))
    d.rectangle(P(x + 50 * sc, y + 6, x + w / 2 - 18, y + 60), fill=(150, 200, 230, al))

def key(d, x, y, a, sc=1.0, col=AMBER):
    if a <= 0: return
    al = int(255 * a); r = 46 * sc
    d.ellipse(P(x - r, y - r, x + r, y + r), outline=col + (al,), width=int(14 * sc * S))
    d.rectangle(P(x + r - 4, y - 9 * sc, x + r + 150 * sc, y + 9 * sc), fill=col + (al,))
    for k in (0.55, 0.85): d.rectangle(P(x + r + 150 * sc * k, y, x + r + 150 * sc * k + 16 * sc, y + 38 * sc), fill=col + (al,))

def lock(d, x, y, a, opened=0.0, col=AMBER):
    if a <= 0: return
    al = int(255 * a); lift = 50 * ease(opened)
    d.arc(P(x - 70, y - 150 - lift, x + 70, y + 10 - lift), 180, 360, fill=col + (al,), width=18 * S)
    d.line(P(x - 61, y - 70 - lift, x - 61, y - 20 - lift * (1 - opened)), fill=col + (al,), width=18 * S)
    d.line(P(x + 61, y - 70 - lift, x + 61, y - 20), fill=col + (al,), width=18 * S)
    d.rounded_rectangle(P(x - 110, y - 30, x + 110, y + 130), radius=24 * S, fill=col + (al,))
    d.ellipse(P(x - 18, y + 20, x + 18, y + 56), fill=(40, 25, 12, al)); d.rectangle(P(x - 7, y + 40, x + 7, y + 92), fill=(40, 25, 12, al))

def tile(d, t, ts, n, s, x, y, col=AMBER, w=300, h=200, dim=False):
    a = ramp(t, ts, 0.35)
    if a <= 0: return
    sc = 0.85 + 0.15 * ease(a); al = 120 if dim else 255
    d.rounded_rectangle(P(x - w / 2 * sc, y - h / 2 * sc, x + w / 2 * sc, y + h / 2 * sc), radius=26 * S, fill=col + (int(60 * a),), outline=col + (int(al * a),), width=5 * S)
    text(d, (x, y - 40), str(n), 70, col, "Black", anchor="mm", a=a)
    text(d, (x, y + 45), s, 40, WHITE, "Black", anchor="mm", a=a * (0.6 if dim else 1))

def door(d, t, ts, s, sub, x, y, col, w=520, h=230):
    a = ramp(t, ts, 0.35)
    if a <= 0: return
    dy = (1 - a) * 24
    d.rounded_rectangle(P(x - w / 2, y - h / 2 + dy, x + w / 2, y + h / 2 + dy), radius=22 * S, fill=col + (int(50 * a),), outline=col + (int(255 * a),), width=5 * S)
    # small door icon
    dx = x - w / 2 + 70
    d.rounded_rectangle(P(dx - 34, y - 56 + dy, dx + 34, y + 56 + dy), radius=8 * S, outline=col + (int(255 * a),), width=6 * S)
    d.polygon(P(dx - 34, y - 56 + dy, dx + 4, y - 44 + dy, dx + 4, y + 66 + dy, dx - 34, y + 56 + dy), fill=col + (int(200 * a),))
    d.ellipse(P(dx - 12, y + dy, dx - 2, y + 10 + dy), fill=(255, 255, 255, int(255 * a)))
    text(d, (x + 40, y - 22 + dy), s, 44 if len(s) < 14 else 38, WHITE, "Black", anchor="mm", a=a)
    if sub: text(d, (x + 40, y + 40 + dy), sub, 28, CREAM, "Bold", anchor="mm", a=a)

_ph = None
def photo_card(d, a, cx, cy, h=760, crop=(0.0, 0.08, 1.0, 0.72), zoom=1.0):
    global _ph
    if a <= 0: return
    if _ph is None: _ph = Image.open(PHOTO).convert("RGB")
    iw, ih = _ph.size; c = (int(crop[0] * iw), int(crop[1] * ih), int(crop[2] * iw), int(crop[3] * ih))
    im = _ph.crop(c); w = h * im.width / im.height
    im = im.resize((int(w * S * zoom), int(h * S * zoom)), Image.LANCZOS)
    ox, oy = (im.width - int(w * S)) // 2, (im.height - int(h * S)) // 2
    im = im.crop((ox, oy, ox + int(w * S), oy + int(h * S))).convert("RGBA"); im.putalpha(int(255 * a))
    d.rounded_rectangle(P(cx - w / 2 - 10, cy - h / 2 - 10, cx + w / 2 + 10, cy + h / 2 + 10), radius=20 * S, fill=CREAM + (int(255 * a),))
    d._image.alpha_composite(im, (int((cx - w / 2) * S), int((cy - h / 2) * S)))
    return w

def pill(d, t, ts, s, x, y, col=AMBER, sz=42):
    a = ramp(t, ts, 0.35)
    if a <= 0: return
    w = ca.font(sz).getlength(s) / S + 60; h = sz * 1.6; y += (1 - a) * 14
    d.rounded_rectangle(P(x - w / 2, y - h / 2, x + w / 2, y + h / 2), radius=int(h / 2 * S), fill=col + (int(70 * a),), outline=col + (int(255 * a),), width=3 * S)
    text(d, (x, y), s, sz, WHITE, anchor="mm", a=a)

def cupicon(d, x, y, a, sc=1.0, col=CREAM):
    if a <= 0: return
    al = int(255 * a); w, h = 120 * sc, 110 * sc
    d.polygon(P(x - w / 2, y - h / 2, x + w / 2, y - h / 2, x + w * 0.38, y + h / 2, x - w * 0.38, y + h / 2), fill=col + (al,))
    d.arc(P(x + w * 0.3, y - h * 0.35, x + w * 0.8, y + h * 0.2), -90, 90, fill=col + (al,), width=int(12 * sc * S))
    d.ellipse(P(x - w / 2, y - h / 2 - 12 * sc, x + w / 2, y - h / 2 + 12 * sc), fill=(150, 95, 50, al))

# ---------------- scenes (index = voice line - 1) ----------------
def sc_hook2(d, t):  # V02
    L = 1
    stairs(d, t, [0.3, 0.6, 0.9, 1.2, 1.5], labels=True, owner=at(L, "café"), x0=110, sx=300, oxy=(1720, 210))
    key(d, 1290, 230, ramp(t, at(L, "café") + 0.5, 0.4), 0.8)

def sc_loop(d, t):  # V03
    L = 2
    flow(d, t, [("BARISTA", at(L, "whole")), ("LEAD", at(L, "step by")), ("TRAIN", at(L, "step.") ), ("CAFÉ", at(L, "end"))], 300, 360, 1560, sz=46)
    lock(d, CX(), 620, ramp(t, at(L, "one skill"), 0.4))
    text(d, (CX(), 880), "THE ONE SKILL", 70, AMBER, "Black", anchor="mm", a=ramp(t, at(L, "one skill"), 0.4))
    text(d, (CX(), 960), "revealed at the end", 40, CREAM, "Bold", anchor="mm", a=ramp(t, at(L, "run a café"), 0.4))

def sc_word(d, t):  # V05
    L = 4
    text(d, (CX(), 260), "barista", 170, AMBER, "Black", anchor="mm", a=ramp(t, 0.3, 0.5))
    a = ramp(t, at(L, "Italian"), 0.4)
    if a > 0:  # Italian flag
        x, y = CX() - 330, 500
        for k, c in enumerate(((0, 146, 70), (245, 245, 240), (206, 43, 55))):
            d.rectangle(P(x - 90 + k * 60, y - 60, x - 30 + k * 60, y + 60), fill=c + (int(255 * a),))
        text(d, (x + 130, y), "ITALIAN", 64, WHITE, "Black", anchor="lm", a=a)
    chip(d, t, at(L, "simply"), "= the person who works behind the bar", 720, AMBER, 50)
    chip(d, t, 0.5, "a coffee professional", 860, GREEN, 40)

def sc_more(d, t):  # V06
    L = 5
    a = ramp(t, 0.3, 0.4); x, y = CX(), 300
    d.ellipse(P(x - 90, y - 90, x + 90, y + 90), fill=(80, 80, 90, int(255 * a)), outline=CREAM + (int(255 * a),), width=6 * S)
    text(d, (x, y), "PUSH", 40, WHITE, "Black", anchor="mm", a=a)
    cross(d, x + 110, y - 80, ramp(t, at(L, "presses"), 0.3), r=40)
    text(d, (x, 440), "just pressing a button?", 46, CREAM, "Bold", anchor="mm", a=a)
    for k, (s, w, col) in enumerate((("COFFEE WITH SKILL", "prepares", AMBER), ("CARES FOR THE GUEST", "guest", GREEN), ("CLEAN · SAFE · READY", "clean", BLUE))):
        ts = at(L, w); xx = CX() + (k - 1) * 560; aa = ramp(t, ts, 0.35)
        if aa <= 0: continue
        d.rounded_rectangle(P(xx - 250, 580 + (1 - aa) * 20, xx + 250, 800 + (1 - aa) * 20), radius=26 * S, fill=col + (int(55 * aa),), outline=col + (int(255 * aa),), width=5 * S)
        check(d, xx, 640, aa, col, r=30)
        text(d, (xx, 740), s, 38, WHITE, "Black", anchor="mm", a=aa)

def sc_chef(d, t):  # V07
    L = 6
    a = ramp(t, 0.3, 0.4)
    for k, s in enumerate(("CHEF", "BARISTA")):
        x = CX() + (k * 2 - 1) * 430; aa = ramp(t, 0.3 + k * at(L, "chef for"), 0.4)
        text(d, (x, 250), s, 80, AMBER if k else CREAM, "Black", anchor="mm", a=aa)
        text(d, (x, 340), ("food" if not k else "drinks"), 44, CREAM, "Bold", anchor="mm", a=aa)
    text(d, (CX(), 260), "=", 90, WHITE, "Black", anchor="mm", a=ramp(t, at(L, "chef for"), 0.3))
    flow(d, t, [("SAME INGREDIENTS", at(L, "Everyone")), ("SKILL", at(L, "skill")), ("THE CUP", at(L, "cup"))], 640, 360, 1560, sz=48)

TILES = ["DRINKS", "THE GUEST", "CLEAN & SAFE", "THE BAR", "TEAMWORK"]
TCOL = [AMBER, GREEN, BLUE, TEAL, PURPLE]
def sc_five(d, t):  # V08
    L = 7
    heading(d, t, "THE 5 JOBS OF A BARISTA", 0.2)
    for k, s in enumerate(TILES):
        tile(d, t, at(L, "five") + 0.18 * k, k + 1, s, 260 + k * 350, 560, TCOL[k], w=320)

def sc_people(d, t):  # V16
    L = 15
    heading(d, t, "PEOPLE SKILLS", 0.2, GREEN)
    for k, (s, w) in enumerate((("PATIENCE", "patience"), ("A CALM VOICE IN THE RUSH", "calm"), ("CARE FOR ONE GUEST", "caring"))):
        pill(d, t, at(L, w), s, CX(), 330 + k * 140, GREEN, 50)
    a = ramp(t, at(L, "Honestly"), 0.4)
    if a > 0:
        r = 70 + 6 * math.sin(t * 5)
        d.ellipse(P(CX() - 560 - r, 860 - r, CX() - 560 + r, 860 + r), fill=AMBER + (int(80 * a),), outline=AMBER + (int(255 * a),), width=5 * S)
        text(d, (CX() - 560, 860), "♥", 70, AMBER, "Black", anchor="mm", a=a)
        text(d, (CX() + 60, 860), "what guests remember", 64, AMBER, "Black", anchor="mm", a=a)

def sc_ladder0(d, t):  # V17
    L = 16
    heading(d, t, "WHERE CAN IT TAKE YOU?", 0.2)
    stairs(d, t, [at(L, "path") + 0.15 * k for k in range(5)], labels=False)
    text(d, (CX(), 300), "a common path in cafés", 46, CREAM, "Bold", anchor="mm", a=ramp(t, at(L, "common"), 0.4))

def sc_ladder1(d, t):  # V18
    L = 17
    heading(d, t, "THE CAREER LADDER", 0.0)
    stairs(d, t, [0.2, at(L, "senior"), 99, 99, 99], hi=0 if t < at(L, "senior") else 1)
    if t > at(L, "running"): chip(d, t, at(L, "running"), "runs the bar during a shift", 260, AMBER, 44)

def sc_ladder2(d, t):  # V19
    L = 18
    heading(d, t, "THE CAREER LADDER", 0.0)
    stairs(d, t, [0.0, 0.0, at(L, "assistant"), at(L, "café manager"), 99], hi=2 if t < at(L, "café manager") else 3)
    for k, w in enumerate(("team", "schedule", "stock", "costs", "results")):
        pill(d, t, at(L, w), w.upper(), 330 + k * 300, 250, TEAL, 40)

def sc_ladder3(d, t):  # V20
    L = 19
    heading(d, t, "THE CAREER LADDER", 0.0)
    stairs(d, t, [0.0, 0.0, 0.0, 0.0, at(L, "move up")], hi=4)
    for k in range(4):
        café(d, 300 + k * 260, 300, ramp(t, at(L, "several") + 0.12 * k, 0.3), 0.6)

def sc_trainer(d, t):  # V21
    L = 20
    a = ramp(t, 0.2, 0.5)
    text(d, (420, 260), "NOT ONLY", 70, CREAM, "Black", anchor="mm", a=a)
    text(d, (420, 350), "A LADDER", 70, CREAM, "Black", anchor="mm", a=a)
    door(d, t, at(L, "side doors"), "SIDE DOORS", "", 420, 520, AMBER, w=520, h=150)
    door(d, t, at(L, "trainer"), "TRAINER", "teach new baristas", 420, 760, GREEN, w=560, h=200)
    photo_card(d, ramp(t, at(L, "trainer"), 0.5), 1290, 545, h=820, crop=(0.0, 0.10, 1.0, 0.70), zoom=1.0 + 0.04 * t / 8)

def sc_doors(d, t):  # V22
    L = 21
    heading(d, t, "MORE SIDE DOORS", 0.0)
    items = [("ROASTER", "roasting", "roasting", AMBER), ("QUALITY", "quality control", "quality", BLUE), ("Q GRADER", "certified taster", "Q Grader", GREEN),
             ("COMPETITIONS", "latte art · barista", "compete", RED), ("EQUIPMENT", "machines & tech", "equipment", TEAL), ("CONSULTANT", "helps new cafés open", "consultant", PURPLE)]
    for k, (s, sub, w, col) in enumerate(items):
        x = CX() + ((k % 3) - 1) * 580; y = 400 + (k // 3) * 320
        door(d, t, at(L, w), s, sub, x, y, col)

def sc_cert(d, t):  # V23
    L = 22
    a = ramp(t, 0.3, 0.5); x, y = CX(), 480
    if a > 0:
        d.rounded_rectangle(P(x - 520, y - 260, x + 520, y + 260), radius=20 * S, fill=CARD + (int(250 * a),), outline=AMBER + (int(255 * a),), width=10 * S)
        text(d, (x, y - 170), "CERTIFICATE", 40, (120, 90, 60), "Black", anchor="mm", a=a)
        text(d, (x, y - 70), "Coffee Skills Program", 66, INK, "Black", anchor="mm", a=ramp(t, at(L, "Coffee Skills"), 0.4))
        text(d, (x, y + 10), "Specialty Coffee Association", 40, (110, 80, 50), "Bold", anchor="mm", a=ramp(t, at(L, "Specialty"), 0.4))
        for k, s in enumerate(("FOUNDATION", "INTERMEDIATE", "PROFESSIONAL")):
            text(d, (x + (k - 1) * 330, y + 120), s, 32, (110, 80, 50), "Black", anchor="mm", a=ramp(t, at(L, "Program") + 0.3 * k, 0.3))
        r = 64; sx, sy = x + 500, y - 240; aa = ramp(t, at(L, "standards"), 0.4)
        d.ellipse(P(sx - r, sy - r, sx + r, sy + r), fill=AMBER + (int(255 * aa),)); check(d, sx, sy, aa, WHITE, r=34)
    pill(d, t, at(L, "not required"), "helpful, not required", CX() - 280, 880, GREY, 42)
    pill(d, t, at(L, "standards"), "learn the standards", CX() + 300, 880, GREEN, 42)

STEP_T = ["LEARN THE WHOLE CAFÉ", "LEARN THE BUSINESS", "PLAN BEFORE YOU SPEND", "BEANS · EQUIPMENT · SUPPLIERS", "HIRE & TRAIN YOUR TEAM"]
def step_head(d, t, n):
    a = ramp(t, 0.15, 0.4)
    for k in range(5):
        x = CX() + (k - 2) * 150; on = k == n; done = k < n
        col = AMBER if on else (GREEN if done else (90, 70, 55))
        r = 40 if on else 30
        d.ellipse(P(x - r, 110 - r, x + r, 110 + r), fill=col + (int(255 * a),))
        text(d, (x, 110), str(k + 1), 40 if on else 30, WHITE, "Black", anchor="mm", a=a)
    text(d, (CX(), 215), f"STEP {n + 1} · {STEP_T[n]}", 60, AMBER, "Black", anchor="mm", a=a)

def sc_business(d, t):  # V26
    L = 25; step_head(d, t, 1)
    for k, (s, w, col) in enumerate((("COSTS", "Costs", AMBER), ("STAFF SCHEDULES", "schedules", TEAL), ("STOCK CONTROL", "stock", BLUE), ("REPORTS", "reports", GREEN))):
        x = CX() + (k - 1.5) * 430; a = ramp(t, at(L, w), 0.35)
        if a <= 0: continue
        d.rounded_rectangle(P(x - 190, 420, x + 190, 720), radius=24 * S, fill=col + (int(50 * a),), outline=col + (int(255 * a),), width=5 * S)
        # little bars as a "report"
        for b in range(4):
            hgt = [60, 110, 80, 150][b] * ease((t - at(L, w)) / 0.6)
            d.rectangle(P(x - 110 + b * 60, 620 - hgt, x - 70 + b * 60, 620), fill=col + (int(255 * a),))
        text(d, (x, 670), s, 34, WHITE, "Black", anchor="mm", a=a)
    chip(d, t, at(L, "healthy"), "is the café healthy?", 860, GREEN, 48)

def sc_plan(d, t):  # V27
    L = 26; step_head(d, t, 2)
    for k, (s, w) in enumerate((("CUSTOMERS", "customers"), ("CONCEPT", "concept"), ("MENU", "menu"), ("LOCATION", "location"))):
        pill(d, t, at(L, w), s, CX() + (k - 1.5) * 420, 360, AMBER, 46)
    a = ramp(t, at(L, "business plan"), 0.4)
    if a > 0:
        x, y = CX() - 300, 660
        d.rounded_rectangle(P(x - 170, y - 200, x + 170, y + 200), radius=14 * S, fill=CARD + (int(250 * a),))
        text(d, (x, y - 140), "BUSINESS PLAN", 34, INK, "Black", anchor="mm", a=a)
        for r in range(5): d.line(P(x - 120, y - 70 + r * 50, x + 120 - (r % 2) * 60, y - 70 + r * 50), fill=(180, 160, 140, int(255 * a)), width=8 * S)
    for k, (s, w, col) in enumerate((("BUDGET", "budget", TEAL), ("SAVINGS FOR SLOW MONTHS", "saved", GREEN))):
        pill(d, t, at(L, w), s, CX() + 330, 600 + k * 140, col, 44)

def sc_team(d, t):  # V29
    L = 28; step_head(d, t, 4)
    for k, (s, w, col) in enumerate((("HIRE FOR ATTITUDE", "hire", GREEN), ("TRAIN FOR SKILL", "train", AMBER))):
        x = CX() + (k * 2 - 1) * 400; a = ramp(t, at(L, w), 0.35)
        if a <= 0: continue
        d.rounded_rectangle(P(x - 330, 330, x + 330, 470), radius=70 * S, fill=col + (int(60 * a),), outline=col + (int(255 * a),), width=5 * S)
        text(d, (x, 400), s, 52, WHITE, "Black", anchor="mm", a=a)
    chip(d, t, at(L, "Your team"), "your team = your café when you're not there", 580, TEAL, 46)
    a = ramp(t, at(L, "Write"), 0.4)
    if a > 0:
        x, y = CX(), 820
        d.rounded_rectangle(P(x - 300, y - 110, x + 300, y + 110), radius=14 * S, fill=(120, 60, 30, int(255 * a)), outline=CREAM + (int(255 * a),), width=4 * S)
        text(d, (x, y - 30), "RECIPES & STANDARDS", 42, CREAM, "Black", anchor="mm", a=a)
        text(d, (x, y + 40), "every cup the same", 34, AMBER, "Bold", anchor="mm", a=ramp(t, at(L, "every cup"), 0.4))

def sc_rules(d, t):  # V30
    L = 29
    heading(d, t, "CHECK YOUR LOCAL RULES EARLY", 0.0)
    for k, (s, w) in enumerate((("LICENCES", "Licences"), ("HEALTH & SAFETY", "health"), ("PERMITS", "permits"))):
        x = CX() + (k - 1) * 520; a = ramp(t, at(L, w), 0.35)
        if a <= 0: continue
        y = 560 + (1 - a) * 30
        d.rounded_rectangle(P(x - 200, y - 230, x + 200, y + 230), radius=14 * S, fill=CARD + (int(250 * a),))
        text(d, (x, y - 150), s, 40 if len(s) < 12 else 34, INK, "Black", anchor="mm", a=a)
        for r in range(4): d.line(P(x - 140, y - 60 + r * 50, x + 140 - (r % 2) * 70, y - 60 + r * 50), fill=(180, 160, 140, int(255 * a)), width=8 * S)
        stamp(d, x + 80, y + 150, "OK", ramp(t, at(L, w) + 0.5, 0.3), GREEN, -10, 40)
    chip(d, t, at(L, "different"), "different in every country", 920, AMBER, 46)

def sc_unlock(d, t):  # V31
    L = 30
    lock(d, CX(), 420, ramp(t, 0.2, 0.4), opened=ramp(t, at(L, "Knowing"), 0.5), col=AMBER)
    a = ramp(t, at(L, "Knowing"), 0.4)
    text(d, (CX(), 720), "KNOW THE NUMBERS", 96, AMBER, "Black", anchor="mm", a=a)
    text(d, (CX(), 830), "BEHIND THE CUP", 96, WHITE, "Black", anchor="mm", a=ramp(t, at(L, "behind the cup"), 0.4))

def sc_cost(d, t):  # V32
    L = 31
    heading(d, t, "EVERY DRINK HAS A COST", 0.0)
    cupicon(d, CX(), 330, ramp(t, 0.3, 0.4), 1.5)
    parts = [("BEANS", "beans", AMBER), ("MILK", "milk", CREAM), ("CUP & LID", "cup and", GREY), ("RENT", "rent", TEAL), ("STAFF", "staff", GREEN), ("ELECTRICITY", "electricity", BLUE)]
    for k, (s, w, col) in enumerate(parts):
        x, y = (CX() + (k - 1) * 330, 560) if k < 3 else (CX() + (k - 4) * 330 + 140, 700)
        pill(d, t, at(L, w), s, x, y, col if col != CREAM else AMBER, 36)
    text(d, (CX() - 400, 700), "a share of:", 34, CREAM, "Bold", anchor="mm", a=ramp(t, at(L, "share"), 0.4))
    chip(d, t, at(L, "Owners"), "know the cost → price the menu right", 880, GREEN, 48)

def sc_waste(d, t):  # V33
    L = 32
    heading(d, t, "SPOT THE WASTE", 0.0)
    for k, (s, w) in enumerate((("SPILLED MILK", "Spilled"), ("WRONG ORDER", "wrong"), ("REMADE DRINK", "remade"))):
        x = CX() + (k - 1) * 520; a = ramp(t, at(L, w), 0.35)
        if a <= 0: continue
        d.rounded_rectangle(P(x - 220, 330, x + 220, 560), radius=26 * S, fill=RED + (int(45 * a),), outline=RED + (int(255 * a),), width=5 * S)
        cross(d, x, 400, a, r=36); text(d, (x, 490), s, 42, WHITE, "Black", anchor="mm", a=a)
    a = ramp(t, at(L, "money"), 0.4)
    if a > 0:
        for k in range(5):
            x = CX() - 240 + k * 120; y = 720 - 10 * math.sin(t * 4 + k)
            d.ellipse(P(x - 46, y - 46, x + 46, y + 46), fill=(240, 190, 60, int(255 * a)), outline=(170, 120, 20, int(255 * a)), width=5 * S)
        text(d, (CX(), 860), "= MONEY", 76, AMBER, "Black", anchor="mm", a=a)
    chip(d, t, at(L, "good managers"), "good managers notice it", 970, GREEN, 40)

def sc_recap(d, t):  # V34
    L = 33
    heading(d, t, "RECAP", 0.0)
    for k, (s, w) in enumerate(zip(TILES, ("makes drinks", "cares", "clean", "runs the station", "team"))):
        tile(d, t, at(L, w), k + 1, s, 260 + k * 350, 330, TCOL[k], w=300, h=170)
    for k, (s, w, col) in enumerate((("LEAD", "lead", TEAL), ("TRAIN", "train", GREEN), ("ROAST", "roast", AMBER), ("TASTE", "taste", BLUE), ("COMPETE", "compete", RED))):
        pill(d, t, at(L, w), s, 250 + k * 300, 640, col, 44)
    a = ramp(t, at(L, "your own café"), 0.4)
    café(d, CX() - 240, 870, a, 0.7); key(d, CX() - 40, 880, a, 0.6)
    text(d, (CX() + 330, 880), "YOUR OWN CAFÉ", 56, AMBER, "Black", anchor="mm", a=a)

def D(i): return round(DUR[i] + 1.4, 1)
SCENES = {
    "b_hook2": (sc_hook2, D(1)), "b_loop": (sc_loop, D(2)), "b_word": (sc_word, D(4)), "b_more": (sc_more, D(5)),
    "b_chef": (sc_chef, D(6)), "b_five": (sc_five, D(7)), "b_people": (sc_people, D(15)), "b_ladder0": (sc_ladder0, D(16)),
    "b_ladder1": (sc_ladder1, D(17)), "b_ladder2": (sc_ladder2, D(18)), "b_ladder3": (sc_ladder3, D(19)), "b_trainer": (sc_trainer, D(20)),
    "b_doors": (sc_doors, D(21)), "b_cert": (sc_cert, D(22)), "b_business": (sc_business, D(25)), "b_plan": (sc_plan, D(26)),
    "b_team": (sc_team, D(28)), "b_rules": (sc_rules, D(29)), "b_unlock": (sc_unlock, D(30)), "b_cost": (sc_cost, D(31)),
    "b_waste": (sc_waste, D(32)), "b_recap": (sc_recap, D(33)),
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
