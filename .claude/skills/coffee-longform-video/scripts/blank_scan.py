"""Find stretches where the finished video shows (almost) only the plain animation background or a black frame.
Usage: python3 blank_scan.py <video.mp4>. Prints start - end (length) for every run of >= 0.6 s with < 3 % of pixels
clearly different from cup_anims.make_bg(). Dim "waiting" layouts can still be flagged, and so can the 0.5 s fade-in after
a section gap: look at a frame from each flag before changing anything."""
import sys, subprocess, numpy as np
sys.path.insert(0, "/home/user/Coffeezone71/.claude/skills/coffee-longform-video/scripts")
import cup_anims as ca
from PIL import Image
F = sys.argv[1]; fps = 5; W, H = 192, 108
bg = np.asarray(ca.make_bg().convert("RGB").resize((W, H)), np.float32)
p = subprocess.run(["ffmpeg", "-v", "error", "-i", F, "-vf", f"fps={fps},scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
fr = np.frombuffer(p.stdout, np.uint8).reshape(-1, H, W, 3).astype(np.float32)
# share of pixels that differ clearly from the plain background
c = (np.abs(fr - bg).max(-1) > 40).mean((1, 2))
dark = fr.mean((1, 2, 3)) < 12
blank = (c < 0.03) | dark
runs, s = [], None
for i, b in enumerate(list(blank) + [False]):
    if b and s is None: s = i
    if not b and s is not None:
        if (i - s) / fps >= 0.6: runs.append((s / fps, i / fps))
        s = None
for a, b in runs: print(f"{int(a//60)}:{a%60:05.2f} – {int(b//60)}:{b%60:05.2f}  ({b-a:.1f}s)")
