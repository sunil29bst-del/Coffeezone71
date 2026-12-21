# Arabica vs Robusta: edit sources

These are the canvas-engine sources for the Arabica vs Robusta Short (1080×1920, 135.5 s). It uses the same pipeline as `animation/edit-fp/`.

| File | What it does |
|---|---|
| `avr.js` | Concatenation of `../edit-fp/common_head.js`, `avr_mid.js`, `helpers.js` and `../edit-fp/common_tail.js` |
| `avr_mid.js` | Scenes: beans (oval vs round), coffee branch, mountains and lowlands, flags (ET/VN/BR/ID/UG/IT), caffeine bars, family tree, team cards |
| `timing.py` | Caption lines, anchored to the CapCut captions (read by OCR) and snapped to silences |
| `shots.py` | The shot list. Extracts footage frames; landscape clips go over a blurred fill. |
| `audio.py` | Background music bed and whooshes. The mix keeps the music audible (-10 dB) with light ducking. |
