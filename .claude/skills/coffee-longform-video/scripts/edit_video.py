#!/usr/bin/env python3
"""Coffee Zone long-form editor (ffmpeg + Pillow).

Usage:  python3 edit_video.py project.json            # full render
        python3 edit_video.py project.json --only 0,8  # re-render some segments, then re-assemble
        python3 edit_video.py project.json --plan      # print timeline/cue sheet only (no render)

project.json (paths absolute or relative to the json file):
{
  "out_dir": "out", "work_dir": "work", "name": "CoffeeZone_DayX_Slug",
  "voice_dir": "voiceover/lines",          # NN_CODE.mp3, one file per script line, sorted = order
  "captions": ["spoken text of line 1", ...],   # optional, same order -> SRT
  "section_ends": [3, 7],                   # line indexes followed by a longer pause
  "gap": 0.30, "section_gap": 0.90, "lead": 0.25,
  "music": "music.mp3", "music_volume": 0.16,   # optional; ducked under the voice
  "sources": {"A": "/path/clip.mp4", "P1": "/path/photo.jpg"},
  "overlays": {
     "t_hook": {"type": "lower_third", "title": "SAME BEANS.", "sub": "Two shots", "color": "amber", "pos": "bl"},
     "b_sour": {"type": "badge", "text": "SOUR", "color": "red"},
     "g1":     {"type": "panel", "title": "THINK OF TEA", "rows": [["TOO SHORT","weak","red"]], "revealed": 1},
     "g2":     {"type": "slider", "title": "EXTRACTION", "sub": "How much flavour..."},
     "x":      {"type": "x"}
  },
  "segments": [  # exactly one per voice line
     {"clips": [["A", 0, 3.2], ["P2", 0, 2.8]], "overlays": [["t_hook", 0.4, null]], "blur": false},
     {"split": [["A", 0, "LATTE"], ["B", 1.5, "FLAT WHITE"]]}      # side by side, label under each (label may be "")
  ],
  "end_screen": {"source": "P6", "seconds": 20},
  "chapters": {"0": "Intro", "8": "What dialling in means"}   # segment index -> chapter name
}
Clip lengths are relative: they are scaled to fill the segment (voice line + pause). Vertical sources are
blur-filled to 16:9; photos get a slow zoom. Overlay end `null` = end of segment.

Vertical (9:16) output: add "size": [1080, 1920]. Every clip is then cropped to fill the frame; give a clip a 4th
value, the horizontal focus 0..1 (0 = left edge, 0.5 = centre), to keep the person in frame: ["R", 3, 5, 0.25].
"burn_captions": true draws big centred captions (2–4 words at a time, timed by characters) from "captions";
an empty caption "" (e.g. a silent end card line) gets none.
"""
import json, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1920, 1080, 30
FONT = "/usr/share/fonts/opentype/inter/"
COL = {"amber": (242, 159, 5), "cream": (255, 244, 224), "red": (226, 60, 50), "green": (70, 190, 110), "brown": (150, 85, 30)}

def c(name): return COL.get(name, COL["amber"]) if isinstance(name, str) else tuple(name)

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"FAILED: {' '.join(cmd)[:1500]}\n{r.stderr[-3000:]}")
    return r.stdout

def dur(p): return float(json.loads(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", p]))["format"]["duration"])

def dims(p):
    """display size: swaps width/height for phone clips stored with a 90° rotation"""
    s = json.loads(run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:stream_side_data=rotation:stream_tags=rotate", "-of", "json", p]))["streams"][0]
    rot = s.get("tags", {}).get("rotate") or next((x.get("rotation") for x in s.get("side_data_list", []) if "rotation" in x), 0)
    w, h = s["width"], s["height"]
    return (h, w) if abs(int(float(rot))) % 180 == 90 else (w, h)

def font(w, size): return ImageFont.truetype(FONT + {"xb": "Inter-ExtraBold.otf", "sb": "Inter-SemiBold.otf", "m": "Inter-Medium.otf"}[w], size)

# ---------------- overlay drawing ----------------
def draw_overlay(spec, path):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img); t = spec["type"]
    if t == "lower_third":
        ft, fs = font("xb", 66), font("sb", 40); sub = spec.get("sub")
        bw = int(max(d.textlength(spec["title"], font=ft), d.textlength(sub, font=fs) if sub else 0) + 90)
        bh = 120 + (62 if sub else 0); pos = spec.get("pos", "bl")
        x = 80 if pos == "bl" else (W - bw) // 2; y = 80 if pos == "top" else H - bh - 90
        d.rounded_rectangle([x, y, x + bw, y + bh], 18, fill=(15, 10, 6, 205))
        d.rectangle([x, y, x + 12, y + bh], fill=c(spec.get("color", "amber")) + (255,))
        d.text((x + 45, y + 22), spec["title"], font=ft, fill="white")
        if sub: d.text((x + 45, y + 110), sub, font=fs, fill=COL["cream"])
    elif t == "badge":
        f = font("xb", 76); bw = int(d.textlength(spec["text"], font=f) + 80); bh = 120
        px, py = spec.get("at", [0.5, 0.17]); x, y = int(W * px - bw / 2), int(H * py - bh / 2)
        d.rounded_rectangle([x, y, x + bw, y + bh], 60, fill=c(spec.get("color", "green")) + (235,))
        d.text((x + 40, y + 14), spec["text"], font=f, fill="white")
    elif t == "panel":
        rows = spec.get("rows", []); rev = spec.get("revealed", len(rows))
        d.rounded_rectangle([140, 110, W - 140, H - 110], 36, fill=(14, 9, 6, 215))
        d.text((210, 165), spec["title"], font=font("xb", 72), fill=COL["amber"])
        rh = (H - 500) / max(len(rows), 1)
        if spec.get("compact") or len(rows) > 4:   # one line per row: label, then description to its right
            rh = min(110, (H - 420) / max(len(rows), 1)); fl, fd = font("xb", 52), font("m", 40)
            lw = max(d.textlength(r[0], font=fl) for r in rows) + 60
            for i, (lab, desc, col) in enumerate(rows[:rev]):
                yy = int(290 + i * rh)
                d.rounded_rectangle([210, yy + 8, 234, yy + rh - 18], 8, fill=c(col))
                d.text((270, yy + 8), lab, font=fl, fill="white")
                d.text((270 + lw, yy + 18), desc, font=fd, fill=COL["cream"])
            rows = []
        for i, (lab, desc, col) in enumerate(rows[:rev]):
            yy = int(300 + i * rh)
            d.rounded_rectangle([210, yy + 10, 240, yy + rh - 25], 10, fill=c(col))
            d.text((280, yy + 2), lab, font=font("xb", 64), fill="white")
            d.text((280, yy + 82), desc, font=font("m", 40), fill=COL["cream"])
    elif t == "slider":
        d.rounded_rectangle([140, 160, W - 140, H - 160], 36, fill=(14, 9, 6, 215))
        d.text((210, 215), spec["title"], font=font("xb", 72), fill=COL["amber"])
        d.text((210, 315), spec.get("sub", ""), font=font("m", 42), fill=COL["cream"])
        x0, x1, yb = 260, W - 260, 600; R, G, B = COL["red"], COL["green"], COL["brown"]
        for i in range(x1 - x0):
            k = i / (x1 - x0); a, b, f = (R, G, k * 2) if k < .5 else (G, B, (k - .5) * 2)
            d.line([x0 + i, yb, x0 + i, yb + 36], fill=tuple(int(p + (q - p) * f) for p, q in zip(a, b)))
        labels = spec.get("labels", [["SOUR", "under-extracted"], ["BALANCED", "the sweet spot"], ["BITTER", "over-extracted"]])
        for x, (lab, s2) in zip((x0, (x0 + x1) // 2, x1), labels):
            f1, f2 = font("xb", 54), font("m", 34)
            d.text((x - d.textlength(lab, font=f1) / 2, yb + 70), lab, font=f1, fill="white")
            d.text((x - d.textlength(s2, font=f2) / 2, yb + 140), s2, font=f2, fill=COL["cream"])
        m = (x0 + x1) // 2; d.polygon([(m - 22, yb - 40), (m + 22, yb - 40), (m, yb - 6)], fill=COL["amber"])
    elif t == "caption":   # big centred caption for vertical videos; words in *stars* are amber
        f = font("xb", spec.get("size", 84)); words = spec["text"].split(); y = int(H * spec.get("y", 0.70))
        parts = [(w.strip("*"), COL["amber"] if w.startswith("*") else (255, 255, 255)) for w in words]
        tw = sum(d.textlength(w + " ", font=f) for w, _ in parts) - d.textlength(" ", font=f); x = (W - tw) / 2
        for w, col in parts:
            d.text((x, y), w, font=f, fill=col, anchor="lm", stroke_width=10, stroke_fill=(0, 0, 0))
            x += d.textlength(w + " ", font=f)
    elif t == "x":
        cx, cy, r = W - 260, 230, 120
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=COL["red"] + (235,))
        for a, b in (((-55, -55), (55, 55)), ((-55, 55), (55, -55))):
            d.line([cx + a[0], cy + a[1], cx + b[0], cy + b[1]], fill="white", width=26)
    elif t == "endscreen":
        d.rectangle([0, 0, W, H], fill=(10, 7, 5, 150))
        for txt, f, y, col in (("THANKS FOR WATCHING", font("xb", 64), 90, COL["amber"]), (spec.get("sub", "Coffee Zone"), font("sb", 40), 180, COL["cream"])):
            d.text(((W - d.textlength(txt, font=f)) / 2, y), txt, font=f, fill=col)
        for box in ([170, 380, 930, 808], [W - 930, 380, W - 170, 808]):   # video + playlist elements
            d.rounded_rectangle(box, 20, outline=(255, 255, 255, 120), width=4)
        d.ellipse([W // 2 - 110, 870, W // 2 + 110, 1070], outline=(255, 255, 255, 120), width=4)   # subscribe
    else:
        sys.exit(f"unknown overlay type {t}")
    img.save(path)

# ---------------- video ----------------
def vchain(lin, lout, src, still=False, d=5.0, fx=0.5):
    w, h = dims(src); grade = "eq=contrast=1.04:saturation=1.08"
    if w / h >= 1.6 or H > W:
        core = f"[{lin}]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}:(iw-ow)*{fx}:(ih-oh)/2,setsar=1,{grade}"
    else:
        core = (f"[{lin}]split[a{lout}][b{lout}];[a{lout}]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30:3,eq=brightness=-0.12[bg{lout}];"
                f"[b{lout}]scale=-2:{H},{grade}[fg{lout}];[bg{lout}][fg{lout}]overlay=(W-w)/2:0,setsar=1")
    if still:
        n = int(round(d * FPS))
        core += f",scale={W*2}:{H*2},zoompan=z='1+0.08*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS}"
    return core + f",fps={FPS},format=yuv420p[{lout}]"

def render_segment(out, clips, ovs, seg_dur, sources, blur):
    total = sum(x[2] for x in clips); k = seg_dur / total
    args, fl, labels = ["ffmpeg", "-y", "-v", "error"], [], []
    for j, (key, ss, ln, *rest) in enumerate(clips):
        ln2, src = ln * k, sources[key]; fx = rest[0] if rest else 0.5
        if src.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
            args += ["-loop", "1", "-framerate", str(FPS), "-t", f"{ln2:.3f}", "-i", src]; fl.append(vchain(f"{j}:v", f"v{j}", src, True, ln2, fx))
        else:
            avail = dur(src) - ss
            if avail < ln2:
                args += ["-ss", str(ss), "-i", src]
                fl.append(vchain(f"{j}:v", f"r{j}", src, fx=fx) + f";[r{j}]setpts={ln2/avail:.4f}*PTS,fps={FPS},trim=duration={ln2:.3f}[v{j}]")
            else:
                args += ["-ss", str(ss), "-t", f"{ln2:.3f}", "-i", src]
                fl.append(vchain(f"{j}:v", f"r{j}", src, fx=fx) + f";[r{j}]trim=duration={ln2:.3f},setpts=PTS-STARTPTS[v{j}]")
        labels.append(f"[v{j}]")
    fl.append("".join(labels) + f"concat=n={len(labels)}:v=1:a=0[base]"); cur = "base"
    if blur: fl.append(f"[{cur}]boxblur=18:2,eq=brightness=-0.1[bb]"); cur = "bb"
    for m, (png, t0, t1) in enumerate(ovs):
        t1 = min(t1, seg_dur); fo = min(0.25, (t1 - t0) / 4)
        args += ["-loop", "1", "-framerate", str(FPS), "-t", f"{seg_dur:.3f}", "-i", png]
        fl.append(f"[{len(clips)+m}:v]format=rgba,fade=in:st={t0:.2f}:d={fo:.2f}:alpha=1,fade=out:st={t1-fo:.2f}:d={fo:.2f}:alpha=1[o{m}]")
        fl.append(f"[{cur}][o{m}]overlay=0:0:enable='between(t,{t0:.2f},{t1:.2f})'[c{m}]"); cur = f"c{m}"
    run(args + ["-filter_complex", ";".join(fl), "-map", f"[{cur}]", "-t", f"{seg_dur:.3f}", "-r", str(FPS),
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out])

def render_split(out, sides, ovs, seg_dur, sources, gap=16):
    """two shots side by side (each cropped to fill half the frame), a white pill label under each"""
    hw = (W - gap) // 2; args, fl = ["ffmpeg", "-y", "-v", "error"], []
    lab = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lab); f = font("xb", 54)
    for j, (key, ss, text) in enumerate(sides):
        src = sources[key]
        if src.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
            args += ["-loop", "1", "-framerate", str(FPS), "-t", f"{seg_dur:.3f}", "-i", src]; sp = ""
        else:
            avail = dur(src) - ss; args += ["-ss", str(ss), "-i", src]
            sp = f"setpts={max(1.0, seg_dur / avail):.4f}*PTS," if avail < seg_dur else ""
        z = f"zoompan=z='1+0.06*on/{int(seg_dur*FPS)}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={hw}x{H}:fps={FPS}," if sp == "" and src.lower().endswith((".jpg", ".jpeg", ".png", ".webp")) else ""
        fl.append(f"[{j}:v]{sp}scale={hw}:{H}:force_original_aspect_ratio=increase,crop={hw}:{H},setsar=1,{z}eq=contrast=1.04:saturation=1.08,fps={FPS},trim=duration={seg_dur:.3f},setpts=PTS-STARTPTS[s{j}]")
        if text:
            tw = d.textlength(text, font=f) + 70; cx = hw // 2 + j * (hw + gap)
            d.rounded_rectangle([cx - tw / 2, H - 170, cx + tw / 2, H - 70], 50, fill=(15, 10, 6, 215), outline=COL["amber"], width=4)
            d.text((cx, H - 120), text, font=f, fill="white", anchor="mm")
    lp = out.replace(".mp4", "_labels.png"); lab.save(lp)
    fl.append(f"color=c=0x0e0906:s={W}x{H}:r={FPS}:d={seg_dur:.3f}[bg];[bg][s0]overlay=0:0[t0];[t0][s1]overlay={hw + gap}:0[base]")
    ovs = [(lp, 0.3, seg_dur)] + list(ovs); cur = "base"; n0 = len(sides)
    for m, (png, t0, t1) in enumerate(ovs):
        t1 = min(t1, seg_dur); fo = min(0.25, (t1 - t0) / 4)
        args += ["-loop", "1", "-framerate", str(FPS), "-t", f"{seg_dur:.3f}", "-i", png]
        fl.append(f"[{n0+m}:v]format=rgba,fade=in:st={t0:.2f}:d=0.25:alpha=1,fade=out:st={t1-fo:.2f}:d={fo:.2f}:alpha=1[o{m}]")
        fl.append(f"[{cur}][o{m}]overlay=0:0:enable='between(t,{t0:.2f},{t1:.2f})'[c{m}]"); cur = f"c{m}"
    run(args + ["-filter_complex", ";".join(fl), "-map", f"[{cur}]", "-t", f"{seg_dur:.3f}", "-r", str(FPS),
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out])

def fmt_srt(x): return f"{int(x//3600):02d}:{int(x%3600//60):02d}:{int(x%60):02d},{int(round((x-int(x))*1000))%1000:03d}"

def write_srt(path, cues, texts):
    def chunks(s, maxc=84):
        out = []
        for p in re.split(r'(?<=[.?!:])\s+', s):
            cur = ""
            for w in p.split():
                if len(cur) + len(w) + 1 > maxc and cur: out.append(cur); cur = w
                else: cur = (cur + " " + w).strip()
            if cur: out.append(cur)
        return out
    n, rows = 1, []
    for (st, d), tx in zip(cues, texts):
        cs = chunks(tx); tot = sum(map(len, cs)); cur = st
        for ch in cs:
            dd = d * len(ch) / tot; w = ch.split()
            two = ch if len(ch) <= 42 else " ".join(w[:len(w)//2]) + "\n" + " ".join(w[len(w)//2:])
            rows.append(f"{n}\n{fmt_srt(cur)} --> {fmt_srt(cur+dd-0.04)}\n{two}\n"); n += 1; cur += dd
    open(path, "w").write("\n".join(rows))

def main():
    global W, H
    pj = sys.argv[1]; base = os.path.dirname(os.path.abspath(pj)); P = json.load(open(pj))
    if P.get("size"): W, H = P["size"]
    rp = lambda p: p if os.path.isabs(p) else os.path.join(base, p)
    only = None; plan = "--plan" in sys.argv
    if "--only" in sys.argv: only = {int(x) for x in sys.argv[sys.argv.index("--only") + 1].split(",")}
    out_dir, work = rp(P.get("out_dir", "out")), rp(P.get("work_dir", "work")); os.makedirs(out_dir, exist_ok=True); os.makedirs(work, exist_ok=True)
    sources = {k: rp(v) for k, v in P["sources"].items()}
    vdir = rp(P["voice_dir"]); lines = sorted(f for f in os.listdir(vdir) if f.endswith(".mp3"))
    segs_spec = P["segments"]
    assert len(lines) == len(segs_spec), f"{len(lines)} voice lines but {len(segs_spec)} segments"
    for k, v in sources.items(): assert os.path.exists(v), f"missing source {k}: {v}"
    SE = set(P.get("section_ends", [])); gap, sgap, lead = P.get("gap", .3), P.get("section_gap", .9), P.get("lead", .25)
    t, cues, plan_rows = 0.0, [], []
    for i, f in enumerate(lines):
        d = dur(f"{vdir}/{f}"); ld = lead if i == 0 else 0; sd = ld + d + (sgap if i in SE else gap)
        cues.append((t + ld, d)); plan_rows.append((i, f, t + ld, d, sd)); t += sd
    END = P.get("end_screen", {}).get("seconds", 0); total = t + END
    print("| # | line | starts | voice | segment |\n|---|---|---|---|---|")
    for i, f, st, d, sd in plan_rows: print(f"| {i} | {f} | {int(st//60)}:{st%60:04.1f} | {d:.1f}s | {sd:.1f}s |")
    print(f"TOTAL {total:.1f}s ({int(total//60)}:{int(total%60):02d})")
    if plan: return
    pngs = {}
    for name, spec in P.get("overlays", {}).items():
        pngs[name] = f"{work}/ov_{name}.png"; draw_overlay(spec, pngs[name])
    if P.get("burn_captions"):
        for i, tx in enumerate(P["captions"]):
            if not tx.strip(): continue
            st, d = cues[i][0] - plan_rows[i][2] + (lead if i == 0 else 0), cues[i][1]
            ws, chunks, cur = tx.replace('"', "").split(), [], []
            for w in ws:
                cur.append(w)
                if len(" ".join(cur)) >= 14 or w[-1] in ".?!,:": chunks.append(" ".join(cur)); cur = []
            if cur: chunks.append(" ".join(cur))
            tot, t0 = sum(len(c) + 1 for c in chunks), st
            for k, ch in enumerate(chunks):
                dd = d * (len(ch) + 1) / tot; nm = f"cap{i:02d}_{k:02d}"; pngs[nm] = f"{work}/ov_{nm}.png"
                draw_overlay({"type": "caption", "text": ch}, pngs[nm])
                segs_spec[i].setdefault("overlays", []).append([nm, round(t0, 2), round(t0 + dd, 2)]); t0 += dd
    files = []
    for i, s in enumerate(segs_spec):
        out = f"{work}/seg{i:02d}.mp4"; files.append(out)
        if only is None or i in only:
            print(f"render seg {i:02d}", flush=True)
            ovs = [(pngs[n], a, b if b is not None else plan_rows[i][4]) for n, a, b in s.get("overlays", [])]
            if s.get("split"): render_split(out, s["split"], ovs, plan_rows[i][4], sources)
            else: render_segment(out, s["clips"], ovs, plan_rows[i][4], sources, s.get("blur", False))
    if END:
        out = f"{work}/seg_end.mp4"; files.append(out)
        if only is None or len(segs_spec) in only:
            draw_overlay({"type": "endscreen", "sub": P.get("end_screen", {}).get("sub", "Coffee Zone")}, f"{work}/ov_end.png")
            render_segment(out, [[P["end_screen"]["source"], 0, END]], [(f"{work}/ov_end.png", 0, END)], END, sources, True)
    open(f"{work}/concat.txt", "w").writelines(f"file '{x}'\n" for x in files)
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", f"{work}/concat.txt", "-c", "copy", f"{work}/video.mp4"])
    a = ["ffmpeg", "-y", "-v", "error"]
    for f in lines: a += ["-i", f"{vdir}/{f}"]
    fl = [f"[{k}:a]aresample=48000,adelay={int(c0*1000)}|{int(c0*1000)}[a{k}]" for k, (c0, _) in enumerate(cues)]
    fl.append("".join(f"[a{k}]" for k in range(len(cues))) + f"amix=inputs={len(cues)}:normalize=0,apad=whole_dur={total:.3f},"
              "highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=10:release=200,loudnorm=I=-14:TP=-1.5:LRA=9[vo]")
    run(a + ["-filter_complex", ";".join(fl), "-map", "[vo]", "-t", f"{total:.3f}", "-c:a", "pcm_s16le", f"{work}/voice.wav"])
    final = f"{out_dir}/{P.get('name', 'video')}.mp4"; music = P.get("music")
    if music and os.path.exists(rp(music)):
        mv = P.get("music_volume", 0.16)
        run(["ffmpeg", "-y", "-v", "error", "-i", f"{work}/video.mp4", "-i", f"{work}/voice.wav", "-stream_loop", "-1", "-i", rp(music),
             "-filter_complex", f"[2:a]aresample=48000,volume={mv},afade=t=in:d=2,afade=t=out:st={total-4:.2f}:d=4[m];"
             "[m][1:a]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[md];[1:a][md]amix=inputs=2:normalize=0[a]",
             "-map", "0:v", "-map", "[a]", "-t", f"{total:.3f}", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", final])
    else:
        run(["ffmpeg", "-y", "-v", "error", "-i", f"{work}/video.mp4", "-i", f"{work}/voice.wav", "-map", "0:v", "-map", "1:a",
             "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", final])
    if P.get("chapters"):
      with open(f"{out_dir}/chapters.txt", "w") as f:
        for k, nm in sorted(((int(k), v) for k, v in P.get("chapters", {}).items())):
            c0 = 0 if k == 0 else cues[k][0]; f.write(f"{int(c0//60)}:{int(c0%60):02d} {nm}\n")
    if P.get("captions"):
        assert len(P["captions"]) == len(cues), "captions must have one entry per voice line"
        write_srt(f"{out_dir}/{P.get('name', 'video')}_subtitles_EN.srt", cues, P["captions"])
    print("DONE", final, f"{total:.1f}s")

if __name__ == "__main__":
    main()
