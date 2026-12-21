#!/usr/bin/env python3
"""Cut Sunil's CapCut voice exports (black video + burned-in captions, one caption per pasted paragraph) into one mp3 per line.

Usage: python3 align_capcut.py <lines.json> <out_dir> <part1.mp4>:<n1>[:t2,t3,...] <part2.mp4>:<n2> ...
  Optional :t2,t3,... = start times (s) of lines 2..n read off the burned-in captions (use when CapCut split
  paragraphs into several captions: make a caption contact sheet, read where each paragraph starts).
  lines.json  the script lines in order (all parts together); n1, n2 … = how many lines each part holds.
How: caption changes (frame diff of the bottom caption band at 10 fps) give the line boundaries; each is snapped to the
middle of the nearest pause (silencedetect). If a part shows a different number of changes than expected, the boundaries
fall back to character share snapped to pauses, and the script says so. Each line is trimmed at both ends and
loudness-normalised (I=-16). Writes <out_dir>/lines/NN_VNN.mp3, durs.json and align.json.
"""
import json, os, re, subprocess, sys
import numpy as np

def sh(cmd): return subprocess.run(cmd, capture_output=True, text=True)
def dur(f): return float(sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]).stdout)

def silences(wav):
    err = sh(["ffmpeg", "-i", wav, "-af", "silencedetect=n=-35dB:d=0.2", "-f", "null", "-"]).stderr
    ends = [(float(a), float(b)) for a, b in re.findall(r"silence_end: ([\d.]+) \| silence_duration: ([\d.]+)", err)]
    return [(e - d, e) for e, d in ends]

def caption_changes(mp4):
    w, h = 320, 180
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", mp4, "-vf", f"fps=10,scale={w}:{h},format=gray", "-f", "rawvideo", "-"],
                         capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, h, w)[:, int(h * 0.6):, :].astype(np.int16)
    diff = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2))
    on = (fr > 128).mean(axis=(1, 2))
    out, last = [], -9
    for i, dv in enumerate(diff):
        if dv > 2.0 and (i - last) > 8 and on[i + 1] > 0.002:   # a new caption appeared (not a fade to empty)
            out.append((i + 1) / 10); last = i
    return out

def snap(t, sil):
    best = min(sil, key=lambda s: abs((s[0] + s[1]) / 2 - t)) if sil else None
    if best and abs((best[0] + best[1]) / 2 - t) < 1.2: return (best[0] + best[1]) / 2
    return t

def main():
    L = json.load(open(sys.argv[1])); out = sys.argv[2]; parts = sys.argv[3:]
    os.makedirs(f"{out}/lines", exist_ok=True); os.makedirs(f"{out}/raw", exist_ok=True)
    k, align, durs = 0, [], []
    for pi, spec in enumerate(parts, 1):
        man = None
        if spec.count(":") >= 2:   # part.mp4:n:t2,t3,...  = start times of lines 2..n read off the captions
            mp4, n, man = spec.rsplit(":", 2); man = [float(x) for x in man.split(",")]
        else: mp4, n = spec.rsplit(":", 1)
        n = int(n); lines = L[k:k + n]
        wav = f"{out}/raw/part{pi}.wav"; sh(["ffmpeg", "-v", "error", "-y", "-i", mp4, "-ac", "1", "-ar", "44100", wav])
        D = dur(wav); sil = silences(wav)
        st = sil[0][1] if sil and sil[0][0] < 0.05 else 0.0
        en = sil[-1][0] if sil and sil[-1][1] > D - 0.05 else D
        ch = [c for c in caption_changes(mp4) if st + 0.5 < c < en - 0.3]
        if man:
            assert len(man) == n - 1, f"part{pi}: {len(man)} manual times for {n - 1} breaks"
            bounds = [snap(c - 0.15, sil) for c in man]; how = "manual caption times"
        elif len(ch) == n - 1:
            bounds = [snap(c - 0.15, sil) for c in ch]; how = "captions"
        elif len(ch) > n - 1:
            # CapCut split paragraphs into several captions: the paragraph breaks are a subset of the caption
            # changes. Pick the ordered subset closest to the character-share estimates (DP).
            cs = np.cumsum([len(x) for x in lines])[:-1] / sum(len(x) for x in lines); est = st + cs * (en - st)
            m, q = len(ch), n - 1; INF = 1e18; C = np.full((q + 1, m + 1), INF); C[0, :] = 0; B = {}
            for i in range(1, q + 1):
                for j in range(i, m + 1):
                    skip, take = C[i, j - 1], C[i - 1, j - 1] + (ch[j - 1] - est[i - 1]) ** 2
                    C[i, j], B[i, j] = (take, True) if take <= skip else (skip, False)
            pick, i, j = [], q, m
            while i > 0:
                if B[i, j]: pick.append(ch[j - 1]); i -= 1
                j -= 1
            bounds = [snap(c - 0.15, sil) for c in reversed(pick)]
            how = f"caption changes nearest the character share ({len(ch)} changes for {n - 1} breaks)"
        else:
            cs = np.cumsum([len(x) for x in lines])[:-1] / sum(len(x) for x in lines)
            bounds = [snap(st + c * (en - st), sil) for c in cs]
            how = f"char share (found {len(ch)} caption changes, expected {n - 1})"
        print(f"part{pi}: {n} lines, boundaries from {how}")
        edges = [st] + bounds + [en]
        for j in range(n):
            a, b = edges[j], edges[j + 1]; k += 1
            f = f"{out}/lines/{k:02d}_V{k:02d}.mp3"
            sh(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0, a - 0.05):.3f}", "-to", f"{b:.3f}", "-i", wav, "-af",
                "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "44100", "-c:a", "libmp3lame", "-q:a", "2", f])
            d = dur(f); durs.append(round(d, 2)); align.append({"part": pi, "start": round(a, 2), "end": round(b, 2), "text": lines[j]})
            rate = len(lines[j]) / max(d, 0.1)
            flag = "  <-- check" if rate < 9 or rate > 23 else ""
            print(f"  V{k:02d} {a:6.2f}-{b:6.2f}  {d:5.2f}s  {rate:4.1f} ch/s  {lines[j][:50]}{flag}")
    json.dump(durs, open(f"{out}/durs.json", "w")); json.dump(align, open(f"{out}/align.json", "w"), indent=1, ensure_ascii=False)
    print("total", round(sum(durs), 1), "s")

if __name__ == "__main__":
    main()
