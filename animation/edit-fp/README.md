# French press: edit sources

These are the canvas-engine sources for the French press Short (1080×1920, 117.5 s).

| File | What it does |
|---|---|
| `fp.js` | Concatenation of `common_head.js`, `fp_mid.js` and `common_tail.js`. This is the file `edit.html` loads. |
| `fp_mid.js` | French-press scenes: press, spoon, thermometer, scale, flags (FR/IT/GB/AU/NZ), recipe steps and the 3 mistakes |
| `timing.py` | Turns the script into caption lines, timed to the CapCut voiceover (silence-gap snapping + syllable peaks). Writes `caps.json`. |
| `shots.py` | The shot list. Extracts the footage frames, cropped to 9:16 to hide the "mimo'style" watermark. |
| `audio.py` | Makes the lo-fi music bed and the whooshes. Then the ffmpeg mix sidechain-ducks the music under the voice. |
| `render.js` / `thumb.js` | Playwright frame renderer → ffmpeg; the thumbnail renderer |

This uses the same pipeline as `animation/edit-cvs/`.
