// usage: node render.js <timeline.json> <out.mp4|stills-dir> [audio.mp3] [--stills]
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const [tlPath, out, audio] = process.argv.slice(2).filter(a => !a.startsWith('--'));
const stills = process.argv.includes('--stills');
const lines = JSON.parse(fs.readFileSync(tlPath, 'utf8'));
const FPS = 30;
(async () => {
  const browser = await chromium.launch({args:['--allow-file-access-from-files']});
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  await page.goto('file://' + path.resolve(__dirname, 'anim.html'));
  await page.evaluate(async l => { await window.ready; window.setup(l); }, lines);
  const total = lines[lines.length - 1].end;
  if (stills) {
    fs.mkdirSync(out, { recursive: true });
    for (let i = 0; i < lines.length; i++) {
      const t = Math.min(lines[i].end - 0.05, lines[i].start + 2.2);
      const b64 = await page.evaluate(t => { window.render(t); return document.getElementById('c').toDataURL('image/jpeg', 0.8).split(',')[1]; }, t);
      fs.writeFileSync(path.join(out, `s${String(i).padStart(2, '0')}.jpg`), Buffer.from(b64, 'base64'));
    }
    await browser.close(); return;
  }
  const args = ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-'];
  if (audio) args.push('-i', audio, '-c:a', 'aac', '-b:a', '192k', '-shortest');
  args.push('-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-preset', 'medium', '-crf', '19', '-movflags', '+faststart', out);
  const ff = spawn('ffmpeg', args, { stdio: ['pipe', 'inherit', 'inherit'] });
  const n = Math.ceil(total * FPS);
  for (let f = 0; f < n; f++) {
    const b64 = await page.evaluate(t => { window.render(t); return document.getElementById('c').toDataURL('image/jpeg', 0.93).split(',')[1]; }, f / FPS);
    if (!ff.stdin.write(Buffer.from(b64, 'base64'))) await new Promise(r => ff.stdin.once('drain', r));
    if (f % 300 === 0) console.log(`frame ${f}/${n}`);
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  await browser.close();
  console.log('done', out);
})();
