#!/usr/bin/env python3
"""Animated explainers for Coffee Zone · Barista Career Ep. 1: barista interview questions. Same look as cup_anims.py.

Usage: python3 interview_anims.py <out_dir> [--vertical] [name ...]
       python3 interview_anims.py <out_dir> [--vertical] --stills [name ...]

--vertical renders 1080x1920 (for the 9:16 cut): every layout reads ca.W / ca.H, so the same scene works both ways;
in vertical the content stays above y≈1250 so the burned-in captions (edit_video.py, y = 0.70·H) never cover it.

Reusable pieces: qcard() quote card with a "QUESTION n" badge, tips() check/cross list, compare() wrong-vs-right,
steps() numbered circles, bubble() speech bubble, wrap() text wrapping.
Times inside a scene are seconds from the start of its voice line (estimated from the character position).
"""
import os, sys
from multiprocessing import Pool
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cup_anims as ca
from cup_anims import P, ramp, ease, mix, text, AMBER, CREAM, RED, GREEN, ESP, MILK, FOAM
from workflow_anims import check, cross

S = ca.S
CARD = (250, 244, 232); INK = (52, 32, 18)

def V(): return ca.H > ca.W
def CX(): return ca.W / 2

def wrap(s, sz, maxw, w="ExtraBold"):
    f = ca.font(sz, w); out, cur = [], ""
    for word in s.split():
        nx = (cur + " " + word).strip()
        if f.getlength(nx) / S > maxw and cur: out.append(cur); cur = word
        else: cur = nx
    return out + ([cur] if cur else [])

def heading(d, t, s, t0=0.0, col=AMBER):
    a = ramp(t, t0, 0.5); y = (250 if V() else 90) + (1 - a) * -20
    for k, ln in enumerate(wrap(s, 64, ca.W - 120, "Black")):
        text(d, (CX(), y + k * 76), ln, 64, col, "Black", anchor="ma", a=a)

def badge(d, t, t0, s, y, col=AMBER):
    a = ramp(t, t0, 0.4)
    if a <= 0: return
    f = ca.font(40, "Black"); w = f.getlength(s) / S + 64; x = CX() - w / 2
    d.rounded_rectangle(P(x, y - 32, x + w, y + 32), radius=32 * S, fill=col + (int(255 * a),))
    text(d, (CX(), y), s, 40, (20, 12, 6), "Black", anchor="mm", a=a)

def qcard(d, t, q, t0=0.3, label=None, red=False, top=None):
    """white quote card that pops in; returns its bottom y"""
    vert = V(); sz = 60 if vert else 66; maxw = (ca.W - 200) if vert else 1380
    lines = wrap(f"“{q}”", sz, maxw - 80); lh = sz * 1.25
    top = top if top is not None else (400 if vert else 230)
    h = len(lines) * lh + 90; w = min(maxw, max(ca.font(sz).getlength(l) / S for l in lines) + 120)
    if label: badge(d, t, t0 - 0.25, label, top - 10, RED if red else AMBER)
    a = ramp(t, t0, 0.45)
    if a <= 0: return top + 40 + h
    sc = 0.9 + 0.1 * ease(a); y0 = top + 40; cx = CX(); cy = y0 + h / 2
    pulse = (0.5 + 0.5 * __import__("math").sin(t * 5)) if red and t > t0 + 0.5 else 0
    edge = mix(AMBER, RED, 1.0 if red else 0) if red else AMBER
    d.rounded_rectangle(P(cx - w / 2 * sc, cy - h / 2 * sc, cx + w / 2 * sc, cy + h / 2 * sc), radius=28 * S,
                        fill=CARD + (int(250 * a),), outline=edge + (int(255 * a),), width=int((6 + 6 * pulse) * S))
    for k, ln in enumerate(lines):
        text(d, (cx, cy - (len(lines) - 1) * lh / 2 + k * lh), ln, sz, INK, "ExtraBold", anchor="mm", a=a)
    return y0 + h

def tips(d, t, items, y0, gap=None, sz=None, x0=None):
    """items: (text, t0, ok) → ✓ / ✗ rows, left-aligned block centred on screen"""
    vert = V(); sz = sz or (52 if vert else 56); gap = gap or (108 if vert else 100)
    f = ca.font(sz); wmax = max(f.getlength(s) / S for s, _, _ in items) + 80
    x = x0 if x0 is not None else CX() - wmax / 2
    for i, (s, ts, ok) in enumerate(items):
        a = ramp(t, ts, 0.35)
        if a <= 0: continue
        y = y0 + i * gap; dx = (1 - a) * -30
        (check if ok else cross)(d, x + 30 + dx, y, a, r=30)
        text(d, (x + 82 + dx, y), s, sz, (255, 255, 255) if ok else (235, 200, 190), "ExtraBold", anchor="lm", a=a)
        if not ok and t > ts + 0.5:  # strike through
            k = ease((t - ts - 0.5) / 0.4); w = f.getlength(s) / S
            d.line(P(x + 82, y + 2, x + 82 + w * k, y + 2), fill=RED + (int(255 * a),), width=6 * S)

def chip(d, t, t0, s, y, col=AMBER, sz=40):
    a = ramp(t, t0, 0.35)
    if a <= 0: return
    f = ca.font(sz); w = f.getlength(s) / S + 64; h = sz * 1.6; x = CX() - w / 2; y += (1 - a) * 14
    d.rounded_rectangle(P(x, y - h / 2, x + w, y + h / 2), radius=int(h / 2 * S), fill=col + (int(70 * a),), outline=col + (int(255 * a),), width=3 * S)
    text(d, (CX(), y), s, sz, (255, 255, 255), anchor="mm", a=a)

def compare(d, t, bad, good, tb, tg):
    vert = V()
    boxes = [(bad, tb, RED, False), (good, tg, GREEN, True)]
    for i, (s, ts, col, ok) in enumerate(boxes):
        a = ramp(t, ts, 0.45)
        if a <= 0: continue
        if vert: cx, cy, w, h = CX(), 520 + i * 470, 900, 380
        else: cx, cy, w, h = ca.W / 2 + (-430 if i == 0 else 430), 560, 780, 520
        cy += (1 - a) * 30
        d.rounded_rectangle(P(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), radius=30 * S, fill=col + (int(40 * a),), outline=col + (int(255 * a),), width=5 * S)
        (check if ok else cross)(d, cx, cy - h / 2 + 80, a, r=46)
        lines = wrap(s, 58, w - 90)
        for k, ln in enumerate(lines):
            text(d, (cx, cy + 40 + (k - (len(lines) - 1) / 2) * 72), ln, 58, (255, 255, 255), anchor="mm", a=a)

def steps(d, t, items, y=None):
    """numbered circles; items (label, t0)"""
    vert = V(); n = len(items)
    for i, (s, ts) in enumerate(items):
        a = ramp(t, ts, 0.4)
        if a <= 0: continue
        if vert: cx, cy = CX() - 250, 520 + i * 230
        else: cx, cy = ca.W / 2 + (i - (n - 1) / 2) * 520, y or 520
        r = 95 * (0.8 + 0.2 * ease(a))
        d.ellipse(P(cx - r, cy - r, cx + r, cy + r), fill=GREEN + (int(255 * a),))
        text(d, (cx, cy), str(i + 1), 90, (255, 255, 255), "Black", anchor="mm", a=a)
        if vert: text(d, (cx + 140, cy), s, 64, (255, 255, 255), anchor="lm", a=a)
        else: text(d, (cx, cy + 150), s, 60, (255, 255, 255), anchor="ma", a=a)
        if i < n - 1 and t > ts + 0.3 and not vert:
            k = ease((t - ts - 0.3) / 0.3); x1 = cx + 120; x2 = cx + 120 + (280 * k)
            d.line(P(x1, cy, x2, cy), fill=CREAM + (int(200 * a),), width=6 * S)

def bubble(d, t, t0, s, col=RED):
    a = ramp(t, t0, 0.4)
    if a <= 0: return
    vert = V(); w = 880 if vert else 1100; lines = wrap(s, 70, w - 120); h = len(lines) * 88 + 110
    cx, cy = CX(), (640 if vert else 470)
    sc = 0.85 + 0.15 * ease(a)
    box = P(cx - w / 2 * sc, cy - h / 2 * sc, cx + w / 2 * sc, cy + h / 2 * sc)
    d.rounded_rectangle(box, radius=50 * S, fill=(255, 255, 255, int(245 * a)), outline=col + (int(255 * a),), width=7 * S)
    tail = [(cx - 120, cy + h / 2 * sc - 4), (cx - 30, cy + h / 2 * sc - 4), (cx - 170, cy + h / 2 * sc + 90)]
    d.polygon([tuple(P(*p)) for p in tail], fill=(255, 255, 255, int(245 * a)))
    for k, ln in enumerate(lines):
        text(d, (cx, cy + (k - (len(lines) - 1) / 2) * 88), ln, 70, INK, "ExtraBold", anchor="mm", a=a)

# ---------------- scenes ----------------
def sc_hook(d, t):  # V01
    heading(d, t, "BARISTA INTERVIEW", 0.0)
    y = qcard(d, t, "How do you make a latte?", 0.5, top=(560 if V() else 330))
    a = ramp(t, 2.3, 0.35)
    if a > 0:
        cross(d, CX(), y + 120, a, r=60)
        text(d, (CX(), y + 230), "NOT WHAT DECIDES IT", 54, (255, 205, 195), "Black", anchor="ma", a=a)

def sc_question(d, t):  # V02
    qcard(d, t, "A customer says their drink is wrong. What do you do?", 1.4, label="THE QUESTION THAT DECIDES", top=(560 if V() else 330))

def sc_ten(d, t):  # V03
    heading(d, t, "10 QUESTIONS", 0.6)
    vert = V(); cw, ch = (380, 150) if vert else (300, 230)
    for i in range(10):
        if vert: col, row = i % 2, i // 2; cx = CX() + (col - 0.5) * 430; cy = 470 + row * 168
        else: col, row = i % 5, i // 5; cx = CX() + (col - 2) * 340; cy = 400 + row * 280
        ts = 1.1 + i * 0.13; a = ramp(t, ts, 0.35)
        if a <= 0: continue
        hot = i == 4 and t > 5.0; k = ease((t - 5.0) / 0.4) if hot else 0
        sc = 1 + 0.12 * k; cy += (1 - a) * 20
        dim = 1 - 0.55 * ease((t - 5.0) / 0.4) if (i != 4 and t > 5.0) else 1
        fill = mix(CARD, (255, 215, 140), k)
        d.rounded_rectangle(P(cx - cw / 2 * sc, cy - ch / 2 * sc, cx + cw / 2 * sc, cy + ch / 2 * sc), radius=22 * S,
                            fill=fill + (int(240 * a * dim),), outline=(RED if hot else AMBER) + (int(255 * a * dim),), width=int((4 + 6 * k) * S))
        text(d, (cx, cy), f"Q{i + 1}", 76 if not vert else 66, INK, "Black", anchor="mm", a=a * dim)
    a = ramp(t, 5.3, 0.4)
    if a > 0:
        y = 1295 if vert else 960
        text(d, (CX(), y), "MOST PEOPLE GET #5 WRONG", 56, (255, 205, 195), "Black", anchor="mm", a=a)

def sc_managers(d, t):  # V05
    heading(d, t, "WHAT MANAGERS LOOK FOR", 0.2)
    tips(d, t, [("Perfect latte art", 3.8, False), ("A good attitude", 5.5, True), ("Being reliable", 6.7, True), ("Learning fast", 7.5, True)],
         520 if V() else 360, gap=(130 if V() else 120), sz=(60 if V() else 64))

def make_q(n, q, items, t_q=0.4, red=False, label=None):
    def sc(d, t):
        y = qcard(d, t, q, t_q, label=label or f"QUESTION {n}", red=red)
        if items: tips(d, t, items, y + (110 if V() else 100))
    return sc

def sc_lifestory(d, t):  # V07
    compare(d, t, "Your whole life story", "Connect it to serving people", 0.2, 1.3)

def sc_lattecap(d, t):  # V11
    vert = V(); xs = (CX() - 230, CX() + 230) if vert else (CX() - 380, CX() + 380); base = 900 if vert else 820
    ca.cup(d, t, xs[0], base, 380, 230, 190, [(0.2, ESP, "liquid", 0.3, 0.4), (0.62, MILK, "liquid", 0.6, 0.8), (0.1, FOAM, "foam", 1.3, 0.4)], appear=0.0, glass=True)
    ca.cup(d, t, xs[1], base, 300, 320, 220, [(0.3, ESP, "liquid", 2.4, 0.4), (0.3, MILK, "liquid", 2.7, 0.5), (0.34, FOAM, "foam", 3.1, 0.6)], appear=2.2, handle=True, glass=False)
    for x, s, sub, ts in ((xs[0], "LATTE", "more milk · thin foam", 0.2), (xs[1], "CAPPUCCINO", "more foam", 2.3)):
        a = ramp(t, ts, 0.4)
        text(d, (x, base + 40), s, 56 if vert else 60, (255, 255, 255), "Black", anchor="ma", a=a)
        text(d, (x, base + 112), sub, 34 if vert else 38, CREAM, "Medium", anchor="ma", a=a)
    a = ramp(t, 3.9, 0.4)
    if a > 0:
        check(d, CX() - 230, (300 if vert else 170), a, r=36)
        text(d, (CX() - 180, (300 if vert else 170)), "Homework done", 56, (255, 255, 255), anchor="lm", a=a)

def sc_argue(d, t):  # V13
    bubble(d, t, 0.2, "It's not my fault. I made it right!")
    a = ramp(t, 1.0, 0.35)
    if a > 0:
        y = 1060 if V() else 860
        cross(d, CX() - 230, y, a, r=50)
        text(d, (CX() - 160, y), "WRONG: ARGUE", 70, (255, 205, 195), "Black", anchor="lm", a=a)

def sc_right(d, t):  # V14
    heading(d, t, "THE RIGHT ANSWER", 0.0, GREEN)
    steps(d, t, [("LISTEN", 1.5), ("SAY SORRY", 2.0), ("REMAKE IT", 2.85)], y=470)
    chip(d, t, 4.0, "quickly · with a smile", 1230 if V() else 860, GREEN, 52)

def sc_test(d, t):  # V22
    heading(d, t, "THE PRACTICAL TEST", 0.0)
    vert = V(); y0 = 470 if vert else 330
    tips(d, t, [("Perfect coffee", 0.2, False)], y0)
    a = ramp(t, 1.6, 0.35); text(d, (CX(), y0 + 120), "THEY WATCH:", 46, AMBER, "Black", anchor="ma", a=a)
    tips(d, t, [("How you listen", 2.6, True), ("How clean you work", 3.2, True), ("Asking when unsure", 4.8, True)], y0 + 250)

def sc_dress(d, t):  # V23
    heading(d, t, "INTERVIEW DAY", 0.0)
    tips(d, t, [("Clean, simple clothes", 0.8, True), ("Closed shoes", 2.1, True), ("Arrive 10 minutes early", 2.9, True)],
         520 if V() else 400, gap=(130 if V() else 130), sz=(56 if V() else 64))

def sc_recap(d, t):  # V24
    heading(d, t, "QUICK RECAP", 0.0)
    vert = V(); y0 = 470 if vert else 330
    tips(d, t, [("Answer briefly", 0.7, True), ("Connect it to people", 1.6, True)], y0, gap=110, sz=(54 if vert else 60))
    a = ramp(t, 2.6, 0.4)
    text(d, (CX(), y0 + 290), "Drink is wrong?", 56, AMBER, "Black", anchor="ma", a=a)
    for i, (s, ts) in enumerate((("LISTEN", 5.4), ("SAY SORRY", 5.85), ("REMAKE IT", 6.45))):
        y = y0 + 430 + (i * 100 if vert else 0)
        x = CX() if vert else CX() + (i - 1) * 420
        chip(d, t, ts, s, y, GREEN, 50) if vert else None
        if not vert:
            a = ramp(t, ts, 0.35)
            if a > 0:
                f = ca.font(50); w = f.getlength(s) / S + 64; h = 80
                d.rounded_rectangle(P(x - w / 2, y - h / 2, x + w / 2, y + h / 2), radius=40 * S, fill=GREEN + (int(70 * a),), outline=GREEN + (int(255 * a),), width=3 * S)
                text(d, (x, y), s, 50, (255, 255, 255), anchor="mm", a=a)

def sc_endcard(d, t):  # 9:16 end card (no voice)
    heading(d, t, "THAT'S 4 OF 10", 0.1)
    a = ramp(t, 0.3, 0.4)
    for k, ln in enumerate(["The full list of", "barista interview questions:"]):
        text(d, (CX(), 520 + k * 80), ln, 58, (255, 255, 255), anchor="ma", a=a)
    chip(d, t, 0.6, "▶  COFFEE ZONE on YouTube", 820, RED, 54)
    a = ramp(t, 1.0, 0.4); text(d, (CX(), 960), "@coffeezone71", 50, CREAM, "Bold", anchor="ma", a=a)

SCENES = {
    "i_hook": (sc_hook, 4.6), "i_question": (sc_question, 5.7), "i_ten": (sc_ten, 9.4), "i_managers": (sc_managers, 10.0),
    "i_q1": (make_q(1, "Tell me about yourself.", [("About 30 seconds", 2.0, True), ("Who you are", 3.7, True),
             ("Work with customers", 4.4, True), ("Why this job", 5.8, True)]), 8.4),
    "i_life": (sc_lifestory, 4.7),
    "i_q2": (make_q(2, "Why do you want to be a barista?", [("“I love coffee” is fine…", 2.5, True), ("…but add people", 4.0, True),
             ("You enjoy a busy shift", 6.1, True), ("Make someone's morning", 7.8, True)]), 10.2),
    "i_q3": (make_q(3, "Do you have any experience?", [("No experience? That's okay", 2.3, True), ("Jobs with customers", 4.2, True),
             ("Teamwork · cash", 5.4, True), ("Ready to learn", 7.1, True)]), 9.5),
    "i_q4": (make_q(4, "What do you know about coffee?", [("No need to be an expert", 2.7, True), ("Know the basics", 5.0, True),
             ("What espresso is", 5.8, True), ("Latte vs cappuccino", 6.9, True)]), 11.0),
    "i_lattecap": (sc_lattecap, 8.3),
    "i_q5": (make_q(5, "A customer says their drink is wrong. What do you do?", [], t_q=1.9, red=True, label="QUESTION 5 · THE BIG ONE"), 7.0),
    "i_argue": (sc_argue, 4.3), "i_right": (sc_right, 7.0),
    "i_q6": (make_q(6, "How do you handle a rush?", [("Stay calm", 3.4, True), ("Keep your station clean", 4.5, True),
             ("Work in order", 6.2, True), ("Watch: Barista Academy Ep. 5", 7.1, True)]), 11.9),
    "i_q7": (make_q(7, "How do you work in a team?", [("One real example", 2.3, True), ("Helping a coworker", 3.6, True),
             ("Covering a task", 4.9, True)]), 8.5),
    "i_q8": (make_q(8, "What's your availability?", [("Be honest", 2.2, True), ("Early mornings", 3.6, True), ("Weekends", 4.5, True),
             ("Say clearly which shifts", 5.2, True)]), 8.6),
    "i_q9": (make_q(9, "What does good customer service mean to you?", [("Every customer feels welcome", 5.3, True),
             ("The order is right", 5.8, True), ("Remember regulars", 7.2, True)]), 9.9),
    "i_q10": (make_q(10, "Do you have any questions for us?", [("Always say YES", 2.5, True), ("What does training look like?", 3.2, True),
              ("What makes someone great here?", 4.9, True)]), 8.3),
    "i_test": (sc_test, 7.6), "i_dress": (sc_dress, 5.6), "i_recap": (sc_recap, 8.6), "i_end": (sc_endcard, 6.0),
}

def still(name, t, out):
    fn, _ = SCENES[name]; bg = ca.make_bg()
    ov = Image.new("RGBA", bg.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov); fn(d, t)
    bg.paste(ov, (0, 0), ov); bg.resize((ca.W // 2, ca.H // 2), Image.LANCZOS).save(out)

if __name__ == "__main__":
    ca.SCENES = SCENES; args = sys.argv[1:]; out = args.pop(0)
    if "--vertical" in args: args.remove("--vertical"); ca.W, ca.H = 1080, 1920
    os.makedirs(out, exist_ok=True)
    if args and args[0] == "--stills":
        for n in (args[1:] or list(SCENES)): still(n, SCENES[n][1] * 0.97, f"{out}/{n}.png")
        sys.exit()
    names = args or list(SCENES)
    with Pool(min(4, len(names))) as pool:
        for n in pool.imap_unordered(ca.render, [(n, out) for n in names]): print("done", n, flush=True)
