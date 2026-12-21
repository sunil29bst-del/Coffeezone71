// node render_edit.js out.mp4 audio [--stills t1,t2,...]
const { chromium } = require('playwright'); const { spawn } = require('child_process'); const fs = require('fs'); const path = require('path');
const [out, audio] = process.argv.slice(2).filter(a => !a.startsWith('--')); const si = process.argv.indexOf('--stills');
const D = path.resolve(__dirname, 'edit'); const caps = JSON.parse(fs.readFileSync(D + '/caps.json')); const shots = JSON.parse(fs.readFileSync(D + '/shots.json'));
(async () => {
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] }); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on('pageerror', e => console.log('PAGEERR', e.message));
  await p.goto('file://' + D + '/edit.html'); await p.evaluate(async ([c, s]) => { await window.ready; window.setup2(c, s); }, [caps, shots]);
  const grab = async t => Buffer.from(await p.evaluate(async t => { await window.render(t); return document.getElementById('c').toDataURL('image/jpeg', 0.92).split(',')[1]; }, t), 'base64');
  if (si > 0) { const ts = process.argv[si + 1].split(',').map(Number); fs.mkdirSync(out, { recursive: true });
    for (const t of ts) fs.writeFileSync(`${out}/t${t.toFixed(1).padStart(6, '0')}.jpg`, await grab(t)); await b.close(); return; }
  const total = shots[shots.length - 1].t1, FPS = 30, n = Math.round(total * FPS);
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'mjpeg', '-i', '-', '-i', audio, '-filter_complex', `[1:a]apad=whole_dur=${total},loudnorm=I=-14:TP=-1.5[a]`, '-map', '0:v', '-map', '[a]', '-c:a', 'aac', '-b:a', '192k', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-preset', 'medium', '-crf', '19', '-movflags', '+faststart', '-t', String(total), out], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let f = 0; f < n; f++) { const buf = await grab(f / FPS); if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r)); if (f % 600 === 0) console.log('frame', f, '/', n); }
  ff.stdin.end(); await new Promise(r => ff.on('close', r)); await b.close(); console.log('done');
})();
