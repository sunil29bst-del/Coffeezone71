const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
(async () => { const b = await chromium.launch({ args: ['--allow-file-access-from-files'] }); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on('pageerror', e => console.log('ERR', e.message));
  await p.goto('file://' + path.resolve('edit/thumb.html')); const d = await p.evaluate(async () => { await window.ready; drawThumb(); return document.getElementById('c').toDataURL('image/png').split(',')[1]; });
  fs.writeFileSync('thumb.png', Buffer.from(d, 'base64')); await b.close(); })();
