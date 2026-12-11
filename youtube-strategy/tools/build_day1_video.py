#!/usr/bin/env python3
"""Coffee Zone Day 1 editor: builds the 16:9 video from voice lines, footage, stock and graphics."""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.abspath(__file__))
U = "/root/.claude/uploads/8bfbf637-501a-5165-b07b-d0f9d9bf48a7"
ST = f"{ROOT}/stock"
VO = f"{ROOT}/voiceover/lines"
WORK = f"{ROOT}/work"
OUT = f"{ROOT}/out"
os.makedirs(WORK, exist_ok=True); os.makedirs(OUT, exist_ok=True)
W, H, FPS = 1920, 1080, 30
FONT = "/usr/share/fonts/opentype/inter/"
AMBER, CREAM, RED, GREEN, DARK = (242, 159, 5), (255, 244, 224), (226, 60, 50), (70, 190, 110), (20, 14, 10)

SRC = {
    "A": f"{U}/5fbd647f-218871.mp4",  # two cups, sour vs good
    "B": f"{U}/13ebf3d2-214712.mp4",  # vertical stream into cup
    "C": f"{U}/2d109799-218866.mp4",  # shot into glass, own machine
    "D": f"{U}/2ec0802d-218884.mp4",  # beans into hoppers
    "E": f"{U}/5702fe83-215385.mp4",  # selfie tasting (vertical)
    "F": f"{U}/857dc28b-211925.mp4",  # crema spoon (vertical)
    "G": f"{U}/87a0185b-218865.mp4",  # machine pan
    "Hh": f"{U}/9733a417-218864.mp4", # shot into glass
    "I": f"{U}/bb24079b-218880.mp4",  # bean bags
    "J": f"{U}/bb2d8339-218876.mp4",  # tasting at bar
    "L": f"{U}/dce9a264-218886.mp4",  # beans texture
    "M": f"{U}/fbcb9a28-218868.mp4",  # Sunil at bar
    "P1": f"{U}/b5514165-image.jpg", "P2": f"{U}/2d5fbae5-image.jpg", "P3": f"{U}/161b018e-image.jpg",
    "P4": f"{U}/6ee46aa9-image.jpg", "P6": f"{U}/5433e644-image.jpg", "P7": f"{U}/4434b62f-image.jpg",
}
for i in range(1, 17):
    SRC[f"s{i:02d}"] = f"{ST}/s{i:02d}.mp4"

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        print(" ".join(cmd)[:2000]); print(r.stderr[-3000:]); sys.exit(1)
    return r.stdout

def probe(path, what="format=duration", sel=None):
    return run(["ffprobe", "-v", "error"] + (["-select_streams", sel] if sel else []) + ["-show_entries", what, "-of", "json", path])

def dur(path):
    return float(json.loads(probe(path))["format"]["duration"])

def dims(path):
    s = json.loads(probe(path, "stream=width,height", "v:0"))["streams"][0]
    return s["width"], s["height"]

# ---------- text / graphics rendering ----------
def font(weight, size):
    return ImageFont.truetype(FONT + {"xb": "Inter-ExtraBold.otf", "b": "Inter-Bold.otf", "sb": "Inter-SemiBold.otf", "m": "Inter-Medium.otf"}[weight], size)

def lower_third(path, title, sub=None, color=AMBER, pos="bl"):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    ft, fs = font("xb", 66), font("sb", 40)
    tw = d.textlength(title, font=ft); sw = d.textlength(sub, font=fs) if sub else 0
    bw = int(max(tw, sw) + 90); bh = 120 + (62 if sub else 0)
    x = 80 if pos == "bl" else (W - bw) // 2; y = H - bh - 90 if pos != "top" else 80
    d.rounded_rectangle([x, y, x + bw, y + bh], 18, fill=(15, 10, 6, 205))
    d.rectangle([x, y, x + 12, y + bh], fill=color + (255,))
    d.text((x + 45, y + 22), title, font=ft, fill=(255, 255, 255, 255))
    if sub: d.text((x + 45, y + 110), sub, font=fs, fill=CREAM + (255,))
    img.save(path)

def badge(path, text, color, pos=(0.5, 0.18)):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    f = font("xb", 76); tw = d.textlength(text, font=f)
    bw, bh = int(tw + 80), 120
    x, y = int(W * pos[0] - bw / 2), int(H * pos[1] - bh / 2)
    d.rounded_rectangle([x, y, x + bw, y + bh], 60, fill=color + (235,))
    d.text((x + 40, y + 14), text, font=f, fill=(255, 255, 255, 255))
    img.save(path)

def big_x(path):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    cx, cy, r = W - 260, 230, 120
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED + (235,))
    for a, b in (((-55, -55), (55, 55)), ((-55, 55), (55, -55))):
        d.line([cx + a[0], cy + a[1], cx + b[0], cy + b[1]], fill=(255, 255, 255, 255), width=26)
    img.save(path)

def graphic_frame(path, title, rows, revealed, footer=None):
    """Full-frame panel: title + rows of (label, desc, color); only first `revealed` rows shown."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rounded_rectangle([140, 110, W - 140, H - 110], 36, fill=(14, 9, 6, 215))
    d.text((210, 165), title, font=font("xb", 72), fill=AMBER + (255,))
    y = 300; rh = (H - 110 - 90 - 300) / max(len(rows), 1)
    for i, (lab, desc, col) in enumerate(rows):
        if i >= revealed: break
        yy = int(y + i * rh)
        d.rounded_rectangle([210, yy + 10, 240, yy + rh - 25], 10, fill=col + (255,))
        d.text((280, yy + 2), lab, font=font("xb", 64), fill=(255, 255, 255, 255))
        d.text((280, yy + 82), desc, font=font("m", 40), fill=CREAM + (255,))
    if footer: d.text((210, H - 185), footer, font=font("sb", 36), fill=(200, 190, 175, 255))
    img.save(path)

def slider(path, title, sub):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rounded_rectangle([140, 160, W - 140, H - 160], 36, fill=(14, 9, 6, 215))
    d.text((210, 215), title, font=font("xb", 72), fill=AMBER + (255,))
    d.text((210, 315), sub, font=font("m", 42), fill=CREAM + (255,))
    x0, x1, yb = 260, W - 260, 600
    for i in range(x1 - x0):
        t = i / (x1 - x0)
        c = tuple(int(a + (b - a) * min(1, t * 2)) for a, b in zip(RED, GREEN)) if t < .5 else \
            tuple(int(a + (b - a) * (t - .5) * 2) for a, b in zip(GREEN, (120, 70, 30)))
        d.line([x0 + i, yb, x0 + i, yb + 36], fill=c + (255,))
    for x, lab, sub2 in ((x0, "SOUR", "under-extracted"), ((x0 + x1) // 2, "BALANCED", "the sweet spot"), (x1, "BITTER", "over-extracted")):
        f = font("xb", 54); tw = d.textlength(lab, font=f)
        d.text((x - tw / 2, yb + 70), lab, font=f, fill=(255, 255, 255, 255))
        f2 = font("m", 34); tw2 = d.textlength(sub2, font=f2)
        d.text((x - tw2 / 2, yb + 140), sub2, font=f2, fill=CREAM + (255,))
    d.polygon([((x0 + x1) // 2 - 22, yb - 40), ((x0 + x1) // 2 + 22, yb - 40), ((x0 + x1) // 2, yb - 6)], fill=AMBER + (255,))
    img.save(path)

def endscreen(path):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, H], fill=(10, 7, 5, 150))
    t = "THANKS FOR WATCHING"; f = font("xb", 64); d.text(((W - d.textlength(t, font=f)) / 2, 90), t, font=f, fill=AMBER + (255,))
    t = "Coffee Zone · Barista Academy"; f = font("sb", 40); d.text(((W - d.textlength(t, font=f)) / 2, 180), t, font=f, fill=CREAM + (255,))
    # placeholders for YouTube end-screen elements (video 1 + playlist + subscribe), added in YouTube Studio
    for box in ([170, 380, 170 + 760, 380 + 428], [W - 170 - 760, 380, W - 170, 380 + 428]):
        d.rounded_rectangle(box, 20, outline=(255, 255, 255, 120), width=4)
    d.ellipse([W // 2 - 110, 870, W // 2 + 110, 1070], outline=(255, 255, 255, 120), width=4)
    img.save(path)

# ---------- footage helpers ----------
def vchain(label_in, label_out, src, still=False, d=5.0, zoom=(1.0, 1.08)):
    """Return filter text turning input stream into 1920x1080@30, blur-filling vertical sources."""
    w, h = dims(src)
    grade = "eq=contrast=1.04:saturation=1.08"
    if w / h >= 1.6:
        base = f"[{label_in}]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1"
        core = f"{base},{grade}"
    else:
        core = (f"[{label_in}]split[a{label_out}][b{label_out}];"
                f"[a{label_out}]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30:3,eq=brightness=-0.12[bg{label_out}];"
                f"[b{label_out}]scale=-2:{H},{grade}[fg{label_out}];"
                f"[bg{label_out}][fg{label_out}]overlay=(W-w)/2:0,setsar=1")
    if still:
        n = int(round(d * FPS))
        core += (f",scale={W*2}:{H*2},zoompan=z='{zoom[0]}+({zoom[1]-zoom[0]})*on/{n}':"
                 f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS}")
    return core + f",fps={FPS},format=yuv420p[{label_out}]"

def render_segment(idx, clips, overlays, seg_dur, bgblur=False):
    """clips: list of (key, start, length); overlays: list of (png, t0, t1). Lengths are scaled to fill seg_dur."""
    out = f"{WORK}/seg{idx:02d}.mp4"
    total = sum(c[2] for c in clips); k = seg_dur / total
    args, fl, labels = ["ffmpeg", "-y", "-v", "error"], [], []
    for j, (key, ss, ln) in enumerate(clips):
        ln2 = ln * k; src = SRC[key]
        if src.endswith(".jpg"):
            args += ["-loop", "1", "-framerate", str(FPS), "-t", f"{ln2:.3f}", "-i", src]
            fl.append(vchain(f"{j}:v", f"v{j}", src, still=True, d=ln2))
        else:
            avail = dur(src) - ss
            if avail < ln2:  # slow down slightly to fill
                f = ln2 / avail
                args += ["-ss", f"{ss}", "-i", src]
                fl.append(vchain(f"{j}:v", f"r{j}", src) + f";[r{j}]setpts={f:.4f}*PTS,fps={FPS},trim=duration={ln2:.3f}[v{j}]")
            else:
                args += ["-ss", f"{ss}", "-t", f"{ln2:.3f}", "-i", src]
                fl.append(vchain(f"{j}:v", f"r{j}", src) + f";[r{j}]trim=duration={ln2:.3f},setpts=PTS-STARTPTS[v{j}]")
        labels.append(f"[v{j}]")
    fl.append("".join(labels) + f"concat=n={len(labels)}:v=1:a=0[base]")
    cur = "base"
    if bgblur:
        fl.append(f"[{cur}]boxblur=18:2,eq=brightness=-0.1[bb]"); cur = "bb"
    n0 = len(clips)
    for m, (png, t0, t1) in enumerate(overlays):
        t1 = min(t1, seg_dur)
        args += ["-loop", "1", "-framerate", str(FPS), "-t", f"{seg_dur:.3f}", "-i", png]
        fo = min(0.25, (t1 - t0) / 4)
        fl.append(f"[{n0+m}:v]format=rgba,fade=in:st={t0:.2f}:d=0.25:alpha=1,fade=out:st={t1-fo:.2f}:d={fo:.2f}:alpha=1[o{m}]")
        fl.append(f"[{cur}][o{m}]overlay=0:0:enable='between(t,{t0:.2f},{t1:.2f})'[c{m}]"); cur = f"c{m}"
    args += ["-filter_complex", ";".join(fl), "-map", f"[{cur}]", "-t", f"{seg_dur:.3f}", "-r", str(FPS),
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out]
    run(args)
    return out

# ---------- edit decision list ----------
LINES = sorted(f for f in os.listdir(VO) if f.endswith(".mp3"))
assert len(LINES) == 29, LINES
LD = [dur(f"{VO}/{f}") for f in LINES]
SECTION_END = {3, 7, 10, 12, 22, 23}
GAP, SGAP, LEAD = 0.30, 0.90, 0.25

def P(name): return f"{WORK}/{name}.png"

# overlays
lower_third(P("t_hook"), "SAME BEANS. SAME MACHINE.", "Two very different shots")
badge(P("b_sour"), "SOUR", RED); badge(P("b_good"), "CARAMEL & CHOCOLATE", GREEN)
lower_third(P("t_adjust"), "ONE SMALL ADJUSTMENT", "made by baristas every morning")
lower_third(P("t_dialin"), "DIALLING IN", "pull · taste · adjust · repeat")
lower_third(P("t_name"), "SUNIL", "Professional Barista · Coffee Zone")
lower_third(P("t_ep"), "BARISTA ACADEMY · EP. 1", "How to dial in espresso", pos="top")
lower_third(P("t_mistake"), "STAY TO THE END", "the #1 beginner mistake")
graphic_frame(P("g1a"), "THINK OF TEA", [("TOO SHORT", "weak and sharp", RED), ("TOO LONG", "bitter and harsh", (150, 85, 30))], 2)
slider(P("g1b"), "EXTRACTION", "How much flavour the water pulls out of the coffee")
lower_third(P("t_under"), "TOO LITTLE = SOUR", "thin · sharp · under-extracted", RED)
lower_third(P("t_over"), "TOO MUCH = BITTER", "dry · harsh · over-extracted", (150, 85, 30))
lower_third(P("t_moves"), "THE SWEET SPOT MOVES", "new beans · bean age · weather")
rows4 = [("1  DOSE", "ground coffee in (grams)", AMBER), ("2  YIELD", "espresso out (grams)", AMBER),
         ("3  TIME", "how long the shot runs", AMBER), ("4  GRIND", "your steering wheel", GREEN)]
for r in range(5): graphic_frame(P(f"g2_{r}"), "YOU CONTROL 4 THINGS", rows4, r)
lower_third(P("t_secret"), "FIX DOSE + YIELD", "then change only the grind", GREEN)
lower_third(P("t_s1"), "STEP 1 · DOSE", "about 18 g in a double basket · weigh it")
lower_third(P("t_s2"), "STEP 2 · RATIO 1:2", "18 g in  →  about 36 g out")
lower_third(P("t_weigh"), "WEIGH IT", "crema makes volume lie")
lower_third(P("t_s3"), "STEP 3 · PUCK PREP", "dry · level · tamp level · flush · lock in")
lower_third(P("t_s4"), "STEP 4 · TIME IT", "start guide: about 25–32 seconds")
graphic_frame(P("g_taste"), "TASTE IS THE JUDGE", [("SOUR, SHARP", "under-extracted", RED), ("BITTER, DRY", "over-extracted", (150, 85, 30)), ("SWEET, BALANCED", "you found it", GREEN)], 3)
lower_third(P("t_s5a"), "FAST + SOUR  →  GRIND FINER", "Step 5 · adjust one thing", RED)
lower_third(P("t_s5b"), "SLOW + BITTER  →  GRIND COARSER", "Step 5 · adjust one thing", (150, 85, 30))
lower_third(P("t_purge"), "SMALL STEPS · PURGE", "after every grind change")
badge(P("d1"), "SHOT 1 · 18 s · SOUR", RED, (0.5, 0.16)); badge(P("d2"), "SHOT 2 · 24 s · STILL SHARP", AMBER, (0.5, 0.16))
badge(P("d3"), "SHOT 3 · 29 s · BALANCED", GREEN, (0.5, 0.16))
lower_third(P("t_example"), "EXAMPLE DIAL-IN", "same beans, one grind step at a time")
badge(P("b_dialled"), "DIALLED IN", GREEN)
rows3 = [("1 : 1.8", "heavier, more intense · great in milk drinks", (150, 85, 30)), ("1 : 2", "balanced starting point", GREEN), ("1 : 2.5", "lighter, clearer · suits lighter roasts", AMBER)]
for r in range(4): graphic_frame(P(f"g3_{r}"), "PRO TIP · FINE-TUNE THE RATIO", rows3, r)
lower_third(P("t_mist"), "THE #1 MISTAKE", "changing everything at once", RED); big_x(P("x"))
lower_third(P("t_one"), "ONE CHANGE → TASTE → DECIDE", "that's real barista skill", GREEN)
lower_third(P("t_chal"), "YOUR CHALLENGE", "comment: dose · yield · time + how it tasted")
lower_third(P("t_next"), "NEXT: EVERY ESPRESSO DRINK EXPLAINED", "latte · cappuccino · flat white · cortado · Thursday")
lower_third(P("t_sub"), "SUBSCRIBE TO COFFEE ZONE", "Barista Academy · new episodes every week")
endscreen(P("end"))

# (clips, overlays as (png, t0, t1) in seconds from segment start; None end = segment end)
EDL = {
 0: ([("A", 0, 3.2), ("P2", 0, 2.8)], [("t_hook", 0.4, None)]),
 1: ([("E", 2.0, 2.0)], [("b_sour", 0.1, None)]),
 2: ([("J", 9.3, 3.2)], [("b_good", 0.2, None)]),
 3: ([("s06", 0, 4.5), ("s05", 0.5, 4.6)], [("t_adjust", 1.5, None)]),
 4: ([("s11", 2, 5.5), ("G", 0, 4.8), ("D", 3, 2.5)], []),
 5: ([("M", 10, 7.2)], [("t_dialin", 2.0, None)]),
 6: ([("J", 0, 6.5), ("M", 11.5, 5.0), ("I", 1, 3.5)], [("t_name", 0.5, 6.5), ("t_ep", 7.0, None)]),
 7: ([("s02", 1, 2.4), ("C", 3, 2.6), ("J", 3, 2.4)], [("t_mistake", 1.0, None)]),
 8: ([("L", 0, 13.0)], [("g1a", 0.2, 6.6), ("g1b", 6.6, None)], True),
 9: ([("B", 3, 6.5), ("F", 0, 6.0)], [("t_under", 0.3, 5.4), ("t_over", 5.6, None)]),
 10: ([("I", 0, 5.0), ("D", 2, 4.5)], [("t_moves", 2.5, None)]),
 11: ([("L", 0, 13.0)], [("g2_0", 0.0, 1.7), ("g2_1", 1.7, 5.3), ("g2_2", 5.3, 8.9), ("g2_3", 8.9, 12.0), ("g2_4", 12.0, None)], True),
 12: ([("M", 6, 4.0), ("M", 12, 4.5)], [("t_secret", 1.0, None)]),
 13: ([("s07", 0, 4.5), ("s08", 3, 5.5), ("P3", 0, 3.5)], [("t_s1", 0.8, None)]),
 14: ([("s09", 0, 13.5)], [("t_s2", 0.8, None)]),
 15: ([("Hh", 0, 4.8), ("C", 6, 2.0)], [("t_weigh", 0.6, None)]),
 16: ([("s16", 0, 5.0), ("s01", 1, 6.0), ("s04", 0, 4.0), ("s03", 0, 3.5)], [("t_s3", 0.8, None)]),
 17: ([("C", 0, 6.0), ("s13", 0, 5.8)], [("t_s4", 0.8, None)]),
 18: ([("J", 1.5, 7.5), ("M", 6, 4.0), ("P4", 0, 2.6)], [("g_taste", 4.2, None)]),
 19: ([("s05", 3, 6.0), ("s15", 0, 7.0)], [("t_s5a", 0.5, 6.6), ("t_s5b", 6.8, None)]),
 20: ([("s07", 5, 7.6)], [("t_purge", 0.5, None)]),
 21: ([("s13", 6, 14.4)], [("t_example", 0.2, 2.6), ("d1", 2.6, 6.6), ("d2", 6.6, 10.4), ("d3", 10.4, None)]),
 22: ([("J", 9.3, 3.6), ("A", 3.5, 1.6)], [("b_dialled", 0.3, None)]),
 23: ([("B", 10, 18.0)], [("g3_0", 0.0, 3.6), ("g3_1", 3.6, 8.6), ("g3_2", 8.6, 13.2), ("g3_3", 13.2, None)], True),
 24: ([("s08", 0, 2.8), ("s02", 2, 2.8), ("s05", 1, 2.8), ("s04", 0, 2.8), ("s15", 1, 2.8)], [("t_mist", 0.3, None), ("x", 3.0, None)]),
 25: ([("M", 12, 4.6), ("J", 10, 3.4)], [("t_one", 0.6, None)]),
 26: ([("M", 0, 4.2), ("P4", 0, 4.0), ("E", 5, 4.4)], [("t_chal", 1.0, None)]),
 27: ([("P7", 0, 7.0), ("P1", 0, 5.8)], [("t_next", 0.8, None)]),
 28: ([("M", 13, 5.9), ("J", 12.6, 1.6)], [("t_sub", 1.0, None)]),
}

def main(only=None):
    segs, t, cues = [], 0.0, []
    for i in range(29):
        gap = SGAP if i in SECTION_END else GAP
        lead = LEAD if i == 0 else 0.0
        sd = lead + LD[i] + gap
        cues.append((t + lead, f"{VO}/{LINES[i]}"))
        clips, ovs, *bb = EDL[i]
        ovs2 = [(P(p), a, b if b is not None else sd) for p, a, b in ovs]
        if only is None or i in only:
            print(f"seg {i:02d} {LINES[i]} {sd:.2f}s", flush=True)
            render_segment(i, clips, ovs2, sd, bgblur=bool(bb and bb[0]))
        segs.append(f"{WORK}/seg{i:02d}.mp4"); t += sd
    # end screen 20 s over a slow zoom of the two-shots photo
    END = 20.0
    if only is None or 29 in only:
        render_segment(29, [("P6", 0, END)], [(P("end"), 0.0, END)], END, bgblur=True)
    segs.append(f"{WORK}/seg29.mp4"); total = t + END
    with open(f"{WORK}/concat.txt", "w") as f:
        f.writelines(f"file '{s}'\n" for s in segs)
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", f"{WORK}/concat.txt", "-c", "copy", f"{WORK}/video.mp4"])
    # voice track: each line placed at its cue, then loudness-normalised for YouTube (-14 LUFS)
    args = ["ffmpeg", "-y", "-v", "error"]
    for _, p in cues: args += ["-i", p]
    fl = [f"[{k}:a]aresample=48000,adelay={int(c*1000)}|{int(c*1000)}[a{k}]" for k, (c, _) in enumerate(cues)]
    fl.append("".join(f"[a{k}]" for k in range(len(cues))) + f"amix=inputs={len(cues)}:normalize=0,apad=whole_dur={total:.3f},"
              "highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=10:release=200,loudnorm=I=-14:TP=-1.5:LRA=9[vo]")
    args += ["-filter_complex", ";".join(fl), "-map", "[vo]", "-t", f"{total:.3f}", "-c:a", "pcm_s16le", f"{WORK}/voice.wav"]
    run(args)
    music = f"{ROOT}/music.mp3"
    final = f"{OUT}/CoffeeZone_Day1_Dial_In_Espresso.mp4"
    if os.path.exists(music):
        run(["ffmpeg", "-y", "-v", "error", "-i", f"{WORK}/video.mp4", "-i", f"{WORK}/voice.wav", "-stream_loop", "-1", "-i", music,
             "-filter_complex", f"[2:a]aresample=48000,volume=0.16,afade=t=in:d=2,afade=t=out:st={total-4:.2f}:d=4[m];"
             f"[m][1:a]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[md];[1:a][md]amix=inputs=2:normalize=0[a]",
             "-map", "0:v", "-map", "[a]", "-t", f"{total:.3f}", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", final])
    else:
        run(["ffmpeg", "-y", "-v", "error", "-i", f"{WORK}/video.mp4", "-i", f"{WORK}/voice.wav", "-map", "0:v", "-map", "1:a",
             "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", final])
    # chapters from cue times
    names = {0: "Sour vs perfect espresso", 4: "What baristas do every morning", 8: "What dialling in means", 11: "The 4 espresso variables",
             13: "Step 1: Dose", 14: "Step 2: The 1:2 ratio", 16: "Step 3: Puck prep", 17: "Step 4: Time & taste",
             19: "Step 5: Adjust the grind", 21: "Example dial-in", 23: "Pro tip: fine-tune the ratio", 24: "The #1 beginner mistake",
             26: "Your challenge", 27: "Next episode"}
    with open(f"{OUT}/chapters.txt", "w") as f:
        for k, nm in names.items():
            c = 0 if k == 0 else cues[k][0]
            f.write(f"{int(c//60)}:{int(c%60):02d} {nm}\n")
    print("TOTAL", round(total, 2), "->", final)

if __name__ == "__main__":
    only = set(int(x) for x in sys.argv[1].split(",")) if len(sys.argv) > 1 else None
    main(only)
