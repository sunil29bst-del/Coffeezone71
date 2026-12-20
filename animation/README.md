# Chemex animated Short (code-built, no AI video credits)

- `anim.html` – the whole animation, drawn on a canvas (`render(t)`), 1080x1920.
- `timeline.json` – one entry per script line: text, start, end (seconds).
- `render.js` – renders it with Playwright + ffmpeg.

Fonts: put Poppins Medium/Bold/ExtraBold TTFs in `animation/fonts/` (Google Fonts, OFL).

```
node animation/render.js animation/timeline.json videos/out.mp4 [voiceover.mp3]
node animation/render.js animation/timeline.json stills/ --stills   # one frame per scene
```
