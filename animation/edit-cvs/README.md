# Commercial vs Specialty: 2-min edit

Sources for `posting/commercial-vs-specialty/commercial-vs-specialty.mp4` (not committed, see .gitignore).

1. `../edit/caps.py <voiceover.mp4>` OCRs the CapCut captions into `caps.json`.
2. `timing.py` times each word to the voice's syllable peaks (`ws`, `speakEnd`).
3. `shots.py` holds the shot list and extracts the footage frames into `edit/frames/`.
4. `audio.py` synthesises the music bed and whooshes; mixed with ffmpeg (sidechain ducking under the voice).
5. `node render.js out.mp4 mix.wav` renders `edit.html` + `cvs.js` (scenes, flags, pop-ups, captions, watermark, end card).
6. `node thumb.js` renders the thumbnail (`thumbcvs.js`).

The engine helpers and the branded end card (scene 14) live in `edit.html`, copied from the Chemex edit.
