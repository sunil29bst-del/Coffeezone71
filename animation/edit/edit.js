// Editing layer on top of base.html (anim engine). Globals from base: ctx, C, W, H, LINES, IMG, helpers, scene(), captions(), etc.
let SHOTS = [];
const FR = {};
const BR = '#9A6A2F';
window.setup2 = (caps, shots) => { LINES = caps; SHOTS = shots; };

// time a word is spoken: first caption at/after `after` whose text contains `w`
function wt(w, after = 0) {
  for (const L of LINES) {
    if (L.end <= after) continue;
    const words = L.text.split(' ');
    const j = words.findIndex(x => x.toLowerCase().includes(w.toLowerCase()));
    if (j >= 0) return L.start + wordTime(L, j);
  }
  return 1e9;
}
function loadFrame(f) {
  if (FR[f]) return Promise.resolve(FR[f]);
  return new Promise(r => { const im = new Image(); im.onload = () => { FR[f] = im; r(im); }; im.onerror = () => r(null); im.src = 'frames/' + String(f).padStart(5, '0') + '.jpg'; });
}
function cover(im, zoom = 1, blur = 0) {
  const s = Math.max(W / im.width, H / im.height) * zoom;
  ctx.save(); if (blur) ctx.filter = `blur(${blur}px) brightness(0.8)`;
  ctx.drawImage(im, W / 2 - im.width * s / 2, H / 2 - im.height * s / 2, im.width * s, im.height * s); ctx.restore();
}
function shade() { // bottom gradient for caption legibility
  const g = ctx.createLinearGradient(0, 1300, 0, H); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.55)');
  ctx.fillStyle = g; ctx.fillRect(0, 1300, W, H - 1300);
  const g2 = ctx.createLinearGradient(0, 0, 0, 260); g2.addColorStop(0, 'rgba(0,0,0,0.35)'); g2.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = g2; ctx.fillRect(0, 0, W, 260);
}
function brandPill() {}

/* ---------- flags ---------- */
function flag(country, x, y, w, t, a = 1) {
  if (a <= 0) return; const h = w * 0.62, N = 24;
  ctx.save(); ctx.globalAlpha *= a; ctx.translate(x, y);
  // pole
  ctx.fillStyle = '#7A5A3A'; rr(-w / 2 - 16, -h / 2 - 10, 12, h * 1.9, 6); ctx.fill();
  ctx.fillStyle = C.gold; ctx.beginPath(); ctx.arc(-w / 2 - 10, -h / 2 - 14, 11, 0, 7); ctx.fill();
  // shadow
  ctx.fillStyle = 'rgba(0,0,0,0.2)'; rr(-w / 2 + 8, -h / 2 + 12, w, h, 10); ctx.fill();
  // waving slices
  const off = document.createElement('canvas'); off.width = w; off.height = h; const o = off.getContext('2d');
  if (country === 'de') { ['#000', '#DD0000', '#FFCE00'].forEach((c, i) => { o.fillStyle = c; o.fillRect(0, i * h / 3, w, h / 3 + 1); }); }
  if (country === 'us') {
    for (let i = 0; i < 13; i++) { o.fillStyle = i % 2 ? '#fff' : '#B22234'; o.fillRect(0, i * h / 13, w, h / 13 + 1); }
    const cw = w * 0.4, ch = h * 7 / 13; o.fillStyle = '#3C3B6E'; o.fillRect(0, 0, cw, ch); o.fillStyle = '#fff';
    for (let r = 0; r < 9; r++) for (let c = 0; c < (r % 2 ? 5 : 6); c++) { o.beginPath(); o.arc(cw * (c + (r % 2 ? 1 : 0.5)) / 6.2 + 4, ch * (r + 0.6) / 9.6, Math.max(2, w * 0.009), 0, 7); o.fill(); }
  }
  for (let i = 0; i < N; i++) {
    const sx = i * w / N, dy = Math.sin(i / N * Math.PI * 2 - t * 6) * h * 0.05 * (i / N);
    const shadeV = 0.12 * Math.cos(i / N * Math.PI * 2 - t * 6) * (i / N);
    ctx.drawImage(off, sx, 0, w / N + 1, h, -w / 2 + sx, -h / 2 + dy, w / N + 1, h);
    ctx.fillStyle = shadeV > 0 ? `rgba(255,255,255,${shadeV})` : `rgba(0,0,0,${-shadeV})`; ctx.fillRect(-w / 2 + sx, -h / 2 + dy, w / N + 1, h);
  }
  ctx.restore();
}
function flagSticker(country, label, t, t0, dur = 2.4) {
  const lt = t - t0; if (lt < 0 || lt > dur) return;
  const a = Math.min(eBack(lt / 0.35), 1 - P(lt, dur - 0.3, 0.3));
  ctx.save(); ctx.translate(800, 380); const k = eBack(clamp(lt / 0.4)); ctx.scale(k, k); ctx.rotate(-0.06);
  ctx.globalAlpha = clamp(a);
  ctx.fillStyle = '#fff'; rr(-205, -150, 410, 330, 30); ctx.fill();
  flag(country, 10, -20, 300, t);
  text(label, 0, 135, 34, C.ink, 800);
  ctx.restore();
}

/* ---------- pop-up labels ---------- */
function popPill(s, x, y, size, bg, fg, t, t0, t1) {
  if (t < t0 || t > t1) return; const a = eBack(P(t, t0, 0.35)) * (1 - P(t, t1 - 0.25, 0.25));
  ctx.save(); ctx.translate(x, y); ctx.scale(a, a); pill(s, 0, 0, size, bg, fg); ctx.restore();
}
function popText(s, x, y, size, col, t, t0, t1, rot = 0) {
  if (t < t0 || t > t1) return; const a = eBack(P(t, t0, 0.35)) * (1 - P(t, t1 - 0.25, 0.25));
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(a, a); text(s, 0, 0, size, col, 800, 'center', '#fff', 16); ctx.restore();
}

/* ---------- photo shots ---------- */
function photoShot(name, lt, d, t) {
  const im = IMG[name]; if (!im) return;
  cover(im, 1.3, 40);
  const ar = im.width / im.height, w = ar >= 1 ? 820 : 700, h = w / ar;
  const k = eBack(P(lt, 0, 0.5)); ctx.save(); ctx.translate(540, 820); ctx.rotate(-0.025); ctx.scale(k, k);
  photo(im, 0, 0, w, h, 1 + 0.05 * lt / d, 1); ctx.restore();
}

/* ---------- custom scenes ---------- */
function custom(kind, lt, d, t, sh) {
  switch (kind) {
    case 'peter': {
      const tn = wt('Peter') , tk = wt('Kiel'), ty = wt('1896');
      const ph = eBack(P(lt, 0, 0.6)); ctx.save(); ctx.translate(540, 700); ctx.rotate(-0.03); ctx.scale(ph, ph);
      photo(IMG.peter, 0, 0, 560, 670, 1 + 0.06 * lt / d, 1); ctx.restore();
      // born in Kiel, Germany + 1896
      if (t > tk - 0.1) { const a = eBack(P(t, tk - 0.1, 0.4)); ctx.save(); ctx.translate(300, 1170); ctx.scale(a, a); flag('de', 30, 0, 200, t); ctx.restore();
        ctx.save(); ctx.globalAlpha = clamp(a); text('Kiel, Germany', 700, 1140, 54, C.ink, 800); ctx.restore(); }
      if (t > ty - 0.1) popText('1896', 700, 1225, 80, C.orange, t, ty - 0.1, 99);
      // name banner when spoken
      if (t > tn - 0.15) { const a1 = eBack(P(t, tn - 0.15, 0.35)); ctx.save(); ctx.translate(540, 1390); ctx.scale(a1, a1);
        ctx.fillStyle = 'rgba(0,0,0,0.15)'; rr(-370, -58, 752, 128, 30); ctx.fill(); ctx.fillStyle = C.coffee; rr(-376, -64, 752, 128, 30); ctx.fill();
        text('Peter Schlumbohm', 0, 2, 68, '#fff'); ctx.restore(); }
      break; }
    case 'lab': {
      erlenmeyer(270, 860, 1.0 * eBack(P(lt, 0, 0.5)), 0.5, 'rgba(46,140,134,0.65)', t);
      erlenmeyer(800, 900, 0.85 * eBack(P(lt, 0.2, 0.5)), 0.4, 'rgba(226,115,58,0.65)', t + 1);
      funnel(540, 640, 0.6 * eBack(P(lt, 0.35, 0.5)));
      popPill('DOCTORATE IN CHEMISTRY', 540, 1240, 50, C.teal, '#fff', t, wt('doctorate') - 0.1, 99);
      popText('1930s', 540, 380, 130, C.orange, t, wt('1930s') - 0.1, 99, -0.05);
      break; }
    case 'flight': {
      const fp = eIO(P(lt, 0.15, d * 0.8));
      flag('de', 250, 820, 260, t, eOut(P(lt, 0, 0.4)));
      flag('us', 830, 820, 260, t, eOut(P(lt, 0.25, 0.4)));
      text('GERMANY', 250, 1000, 44, C.ink, 800); ctx.save(); ctx.globalAlpha = P(lt, 0.25, 0.4); text('USA', 830, 1000, 44, C.ink, 800); ctx.restore();
      ctx.strokeStyle = C.orange; ctx.lineWidth = 9; ctx.setLineDash([4, 22]); ctx.lineCap = 'round'; ctx.beginPath();
      let px = 0, py = 0; for (let k = 0; k <= fp * 40; k++) { const u = k / 40; px = lerp(250, 830, u); py = 680 - Math.sin(u * Math.PI) * 260; k ? ctx.lineTo(px, py) : ctx.moveTo(px, py); } ctx.stroke(); ctx.setLineDash([]);
      if (fp > 0 && fp < 1) { ctx.save(); ctx.translate(px, py); ctx.rotate(Math.atan2(-Math.cos(fp * Math.PI) * 260 * Math.PI, 580)); ctx.font = '90px serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('✈️', 0, 0); ctx.restore(); }
      break; }
    case 'patents': {
      const tp = wt('300') - 0.2;
      for (let i = 0; i < 9; i++) { const st = 0.1 + i * 0.25; const a = eOut(P(lt, st, 0.5)); if (a <= 0) continue;
        ctx.save(); ctx.translate(540 + (rnd(i) - 0.5) * 360, lerp(-300, 760 + (rnd(i + 3) - 0.5) * 200, a)); ctx.rotate((rnd(i + 5) - 0.5) * 0.6);
        ctx.fillStyle = 'rgba(0,0,0,0.12)'; rr(-145, -185, 300, 380, 14); ctx.fill(); ctx.fillStyle = '#fff'; rr(-150, -190, 300, 380, 14); ctx.fill();
        text('PATENT', 0, -140, 32, C.ink); ctx.strokeStyle = '#ccc'; ctx.lineWidth = 5; for (let y = -95; y < 120; y += 30) { ctx.beginPath(); ctx.moveTo(-110, y); ctx.lineTo(110, y); ctx.stroke(); }
        ctx.restore(); }
      const n = Math.round(300 * eOut(P(t, tp, 1.2)));
      if (t > tp) { const k = eBack(P(t, tp, 0.4)); ctx.save(); ctx.translate(540, 1240); ctx.scale(k, k);
        ctx.fillStyle = C.orange; rr(-300, -110, 600, 220, 40); ctx.fill(); text(`${n}${n >= 300 ? '' : ''}`, 0, -18, 120, '#fff'); text('INVENTIONS', 0, 70, 44, '#fff'); ctx.restore(); }
      break; }
    case 'p1941': {
      const tA = wt('1941') - 0.1, tB = wt('production') - 0.1;
      const dp = eBack(P(lt, 0, 0.6)); ctx.save(); ctx.translate(540, 780 + (1 - dp) * 600); ctx.rotate(-0.04);
      ctx.fillStyle = 'rgba(0,0,0,0.12)'; rr(-275, -345, 560, 700, 20); ctx.fill(); ctx.fillStyle = '#fff'; rr(-280, -350, 560, 700, 20); ctx.fill();
      text('PATENT', 0, -285, 50, C.ink); text('P. SCHLUMBOHM', 0, -225, 30, '#888', 700);
      ctx.save(); ctx.translate(0, 70); ctx.scale(0.5, 0.5); ctx.strokeStyle = C.ink; ctx.lineWidth = 9; chemexPath(); ctx.stroke(); ctx.restore();
      const st = eBack(P(t, tA, 0.4)); if (t > tA) { ctx.save(); ctx.translate(130, 210); ctx.rotate(-0.3); ctx.scale(2 - st, 2 - st); ctx.globalAlpha = clamp(st);
        ctx.strokeStyle = '#D62E2E'; ctx.lineWidth = 12; rr(-160, -65, 320, 130, 18); ctx.stroke(); text('1941', 0, 4, 90, '#D62E2E'); ctx.restore(); }
      ctx.restore();
      if (t > tB) { const k = eBack(P(t, tB, 0.45)); ctx.save(); ctx.translate(540, 1320); ctx.scale(k, k);
        ctx.fillStyle = C.teal; rr(-330, -80, 660, 160, 40); ctx.fill(); text('IN PRODUCTION', 0, -22, 44, '#fff'); text('1942', 0, 36, 64, C.gold); ctx.restore();
        // gear
        ctx.save(); ctx.translate(880, 1180); ctx.rotate(t * 2); ctx.scale(k, k); ctx.fillStyle = C.coffee; ctx.beginPath();
        for (let i = 0; i < 16; i++) { const r = i % 2 ? 60 : 78, an = i / 16 * Math.PI * 2; ctx.lineTo(Math.cos(an) * r, Math.sin(an) * r); } ctx.fill();
        ctx.fillStyle = C.bg; ctx.beginPath(); ctx.arc(0, 0, 24, 0, 7); ctx.fill(); ctx.restore(); }
      break; }
    case 'museum': {
      // gallery wall
      ctx.fillStyle = '#E9E2D6'; ctx.fillRect(0, 0, W, H); ctx.fillStyle = '#CDBFA9'; ctx.fillRect(0, 1250, W, H - 1250);
      const sp = ctx.createRadialGradient(540, 700, 50, 540, 700, 650); sp.addColorStop(0, 'rgba(255,240,200,0.7)'); sp.addColorStop(1, 'rgba(255,240,200,0)'); ctx.fillStyle = sp; ctx.fillRect(0, 0, W, H);
      const k = eOut(P(lt, 0, 0.6)); ctx.save(); ctx.translate(540, 700); const z = 1 + 0.04 * lt / d; ctx.scale(z * k, z * k);
      ctx.fillStyle = 'rgba(0,0,0,0.25)'; rr(-300, -290, 620, 620, 10); ctx.fill();
      ctx.fillStyle = '#B8902F'; rr(-320, -320, 640, 640, 12); ctx.fill(); ctx.fillStyle = '#8C6A1E'; rr(-300, -300, 600, 600, 8); ctx.fill();
      ctx.fillStyle = '#fff'; ctx.fillRect(-270, -270, 540, 540);
      if (IMG.chemex1) ctx.drawImage(IMG.chemex1, -240, -240, 480, 480); ctx.restore();
      // plaque
      ctx.save(); ctx.globalAlpha = P(lt, 0.6, 0.4); ctx.fillStyle = '#fff'; rr(390, 1080, 300, 110, 8); ctx.fill(); text('CHEMEX', 540, 1115, 30, C.ink, 800); text('Coffeemaker, 1941', 540, 1155, 24, '#666', 500); ctx.restore();
      const t58 = wt('1958') - 0.1;
      if (t > t58) { const a = eBack(P(t, t58, 0.4)); ctx.save(); ctx.translate(820, 360); ctx.rotate(0.12); ctx.scale(a, a);
        ctx.fillStyle = C.orange; ctx.beginPath(); for (let j = 0; j < 24; j++) { const r = j % 2 ? 140 : 160, an = j / 24 * Math.PI * 2; ctx.lineTo(Math.cos(an) * r, Math.sin(an) * r); } ctx.fill();
        text('1958', 0, -12, 80, '#fff'); text('BEST DESIGN', 0, 52, 30, '#fff'); ctx.restore(); }
      break; }
    case 'bond': {
      const tb = wt('Bond') - 0.2, tf = wt('films') - 0.2;
      if (t > tb) { const a = eBack(P(t, tb, 0.45)); ctx.save(); ctx.translate(320, 820); ctx.rotate(-0.12); ctx.scale(a, a);
        ctx.fillStyle = '#1F2A36'; rr(-170, -230, 340, 460, 16); ctx.fill(); ctx.fillStyle = '#E8DCC6'; ctx.fillRect(150, -220, 18, 440);
        text('007', 0, -60, 110, C.gold); text('NOVEL', 0, 60, 40, '#fff'); ctx.restore(); }
      if (t > tf) { const a = eBack(P(t, tf, 0.45)); ctx.save(); ctx.translate(770, 860); ctx.rotate(0.1); ctx.scale(a, a);
        ctx.fillStyle = '#222'; rr(-180, -90, 360, 250, 16); ctx.fill(); ctx.save(); ctx.translate(-180, -90); ctx.rotate(-0.25 + 0.25 * eOut(P(t, tf + 0.4, 0.3)));
        ctx.fillStyle = '#222'; rr(0, -70, 360, 70, 10); ctx.fill(); ctx.fillStyle = '#fff'; for (let i = 0; i < 5; i++) { ctx.beginPath(); ctx.moveTo(30 + i * 70, -70); ctx.lineTo(70 + i * 70, -70); ctx.lineTo(40 + i * 70, 0); ctx.lineTo(0 + i * 70, 0); ctx.fill(); } ctx.restore();
        text('FILMS', 0, 40, 56, '#fff'); ctx.restore(); }
      break; }
  }
}

/* ---------- overlays on footage ---------- */
function overlays(t) {
  const flags = [];
  for (const [w, c, lab] of [['American', 'us', 'AMERICAN?'], ['United', 'us', 'USA'], ['American', 'us', 'USA']]) { }
  // country mentions -> flag stickers (outside scenes that already show the flag)
  const tAm1 = wt('American'), tAm2 = wt('American', tAm1 + 1);
  flagSticker('us', 'Looks American…', t, tAm1 - 0.1, 1.8);
  flagSticker('us', 'US patent system', t, tAm2 - 0.1, 2.6);
  // footage callouts
  popPill('NO SMELLS · NO FLAVOURS', 540, 330, 46, C.teal, '#fff', t, wt('smells') - 0.2, 44.1);
  popPill('WOOD COLLAR', 540, 330, 50, C.orange, '#fff', t, wt('collar') - 0.2, 47.6);
  popPill('+ LEATHER TIE', 540, 430, 50, C.coffee, '#fff', t, wt('leather') - 0.2, 47.6);
  popPill("IT'S A HANDLE", 540, 330, 54, C.orange, '#fff', t, wt('handle') - 0.2, 50.7);
  popPill('THE SPOUT', 540, 330, 54, C.orange, '#fff', t, wt('spout') - 0.2, 65.5);
  popPill('THICKER PAPER', 540, 330, 54, C.teal, '#fff', t, wt('thicker') - 0.2, 80.7);
  popText('CLEAN', 300, 420, 120, C.teal, t, wt('clean', 85) - 0.1, 92.5, -0.08);
  popText('BRIGHT', 760, 560, 120, C.orange, t, wt('bright', 85) - 0.1, 92.5, 0.06);
  popPill('MY RECIPE ☕', 540, 330, 56, C.coffee, '#fff', t, 92.6, 94.1);
  popPill('RINSE THE PAPER FIRST', 540, 330, 50, C.teal, '#fff', t, 94.3, 99.9);
  popPill('…then dump that water', 540, 440, 42, '#fff', C.ink, t, wt('throw') - 0.1, 99.9);
  popText('60 g', 540, 420, 150, C.orange, t, wt('60') - 0.1, 103.1);
  popPill('per 1 litre of water', 540, 560, 46, C.orange, '#fff', t, wt('litre') - 0.2, 103.1);
  popPill('MEDIUM-COARSE', 540, 330, 54, C.coffee, '#fff', t, 103.3, 105.9);
  popPill('like sea salt 🧂', 540, 440, 44, '#fff', C.ink, t, wt('salt') - 0.2, 105.9);
  // bloom timer
  if (t >= 106 && t < 109.2) { const a = eBack(P(t, 106, 0.4)); const p = P(t, 106.2, 2.8); ctx.save(); ctx.translate(540, 420); ctx.scale(a, a);
    ctx.fillStyle = 'rgba(255,255,255,0.92)'; ctx.beginPath(); ctx.arc(0, 0, 150, 0, 7); ctx.fill();
    ctx.strokeStyle = C.orange; ctx.lineWidth = 18; ctx.lineCap = 'round'; ctx.beginPath(); ctx.arc(0, 0, 125, -Math.PI / 2, -Math.PI / 2 + p * Math.PI * 2); ctx.stroke();
    text('0:' + String(Math.round(45 * p)).padStart(2, '0'), 0, -10, 76, C.ink); text('BLOOM', 0, 60, 34, C.orange); ctx.restore(); }
  popPill('SLOW CIRCLES ↻', 540, 330, 54, C.teal, '#fff', t, 109.3, 111.3);
  popText('4–5 MIN', 540, 420, 140, C.orange, t, wt('finish') + 0.3, 113.7);
  popPill('😖 SOUR → GRIND FINER', 540, 330, 48, C.gold, C.ink, t, wt('sour') - 0.1, 118.3);
  popPill('😬 BITTER → GRIND COARSER', 540, 450, 48, C.coffee, '#fff', t, wt('bitter') - 0.1, 118.3);
}

window.render = async t => {
  const sh = SHOTS.find(s => t >= s.t0 && t < s.t1) || SHOTS[SHOTS.length - 1];
  const lt = t - sh.t0, d = sh.t1 - sh.t0;
  if (sh.kind === 'vid') {
    const im = await loadFrame(Math.round(t * 30)) || await loadFrame(Math.round(t * 30) - 1);
    ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H);
    if (im) { const punch = 1 + 0.06 * (1 - eOut(lt / 0.3)); cover(im, (1 + 0.05 * lt / d) * punch); }
    shade(); brandPill();
  } else if (sh.kind === 'img') {
    background(t); photoShot(sh.arg, lt, d, t);
    if (sh.t0 < 10) popText('CHEMEX', 540, 330, 130, C.coffee, t, sh.t0 + 0.15, sh.t1 + 1, -0.04);
    else if (sh.t0 > 100) popText('80 YEARS', 540, 330, 120, C.orange, t, sh.t0 + 0.2, sh.t1 + 1, -0.04);
    brandPill();
  } else {
    background(t);
    const tin = eOut(lt / 0.35); ctx.save(); ctx.globalAlpha = sh.t0 === 0 ? 1 : tin; ctx.translate(0, (1 - tin) * 40);
    if (sh.kind === 'anim') { if (sh.arg === 0 && lt > 2.4) { const z = 1 + 0.25 * eIO(P(lt, 2.4, 2.3)); ctx.translate(540, 900); ctx.scale(z, z); ctx.translate(-540, -900); } scene(sh.arg, lt, d, t); }
    else custom(sh.kind, lt, d, t, sh);
    ctx.restore();
  }
  overlays(t);
  const total = SHOTS[SHOTS.length - 1].t1;
  if (!(sh.kind === 'anim' && sh.arg === 14)) { ctx.fillStyle = 'rgba(255,255,255,0.25)'; rr(90, 1860, 900, 10, 5); ctx.fill(); ctx.fillStyle = C.orange; rr(90, 1860, 900 * clamp(t / total), 10, 5); ctx.fill(); }
  if (!(sh.kind === 'anim' && sh.arg === 14)) watermark(t, sh.kind === 'vid');
  captions(t);
};

/* ---------- watermark (social handles, like the carousel) ---------- */
function wmIcon(k, x, y, s, col) {
  ctx.save(); ctx.translate(x, y); ctx.fillStyle = col; ctx.strokeStyle = col; const r = s / 2;
  if (k === 'yt') { rr(-r, -r * 0.72, s, s * 0.72 * 2 * 0.7, s * 0.22); ctx.lineWidth = s * 0.1; rr(-r, -r * 0.7, s, s * 1.0, s * 0.25); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(-r * 0.25, -r * 0.35); ctx.lineTo(r * 0.38, -r * 0.0); ctx.lineTo(-r * 0.25, r * 0.35); ctx.fill(); }
  if (k === 'fb') { ctx.font = `700 ${s * 1.1}px Inter`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('f', 0, s * 0.05); }
  if (k === 'ig') { ctx.lineWidth = s * 0.1; rr(-r, -r, s, s, s * 0.3); ctx.stroke(); ctx.beginPath(); ctx.arc(0, 0, r * 0.45, 0, 7); ctx.stroke(); ctx.beginPath(); ctx.arc(r * 0.55, -r * 0.55, s * 0.06, 0, 7); ctx.fill(); }
  if (k === 'tt') { rr(-r, -r, s, s, s * 0.25); ctx.fill(); ctx.strokeStyle = '#fff'; ctx.lineWidth = s * 0.11; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(r * 0.1, -r * 0.55); ctx.lineTo(r * 0.1, r * 0.25); ctx.stroke(); ctx.beginPath(); ctx.arc(-r * 0.12, r * 0.27, r * 0.22, 0, 7); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(r * 0.1, -r * 0.55); ctx.quadraticCurveTo(r * 0.2, -r * 0.2, r * 0.5, -r * 0.2); ctx.stroke(); }
  ctx.restore();
}
function watermark(t, onFootage) {
  const items = [['yt', 'Coffeezone71'], ['fb', 'Coffeezone'], ['ig', 'barista.sunil'], ['tt', 'barista.sunil']];
  const col = onFootage ? 'rgba(255,255,255,0.42)' : 'rgba(110,90,70,0.3)';
  ctx.save(); ctx.font = '700 30px Inter';
  const ws = items.map(([k, s]) => 40 + 12 + ctx.measureText(s).width); const gap = 34; const tot = ws.reduce((a, b) => a + b, 0) + gap * 3;
  let x = 540 - tot / 2; const y = 1440;
  items.forEach(([k, s], i) => { wmIcon(k, x + 18, y, 34, col); ctx.fillStyle = col; ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; ctx.fillText(s, x + 46, y + 1); x += ws[i] + gap; });
  ctx.restore();
}

/* ---------- captions: Barista Truth style ---------- */
const CAP = { font: 58, lh: 78, maxW: 860, card: 'rgba(239,228,211,0.94)', border: '#C9B89D', ink: '#3A2619', green: '#5F8A4E', cream: '#F7EFE3' };
function captions(t) {
  const i = LINES.findIndex(l => t >= l.start && t < l.end); if (i < 0) return; const L = LINES[i];
  if (i === LINES.length - 1 && t > L.speakEnd + 0.4) return;
  const words = L.text.split(' '); const tot = words.reduce((s, w) => s + w.length + 2, 0); const speak = (L.speakEnd ?? L.end) - L.start;
  let acc = 0; const wStart = words.map(w => { const s = acc; acc += w.length + 2; return L.start + speak * s / tot; });
  ctx.save(); ctx.font = `600 ${CAP.font}px Lora`; const SP = ctx.measureText(' ').width + 6;
  const rows = []; let row = [], rw = 0;
  words.forEach((w, j) => { const ww = ctx.measureText(w).width; if (row.length && rw + SP + ww > CAP.maxW) { rows.push({ row, rw }); row = []; rw = 0; } rw += (row.length ? SP : 0) + ww; row.push({ w, j, ww }); });
  rows.push({ row, rw });
  const bw = Math.max(...rows.map(r => r.rw)) + 90, bh = rows.length * CAP.lh + 56; const cy = 1650; const top = cy - bh / 2;
  const ap = eOut((t - L.start) / 0.22); ctx.globalAlpha = ap; ctx.translate(0, (1 - ap) * 24);
  // card
  ctx.fillStyle = 'rgba(40,25,15,0.18)'; rr(540 - bw / 2 + 4, top + 8, bw, bh, 30); ctx.fill();
  ctx.fillStyle = CAP.card; rr(540 - bw / 2, top, bw, bh, 30); ctx.fill(); ctx.strokeStyle = CAP.border; ctx.lineWidth = 3; ctx.stroke();
  ctx.textBaseline = 'middle'; ctx.textAlign = 'left';
  rows.forEach((r, ri) => {
    let x = 540 - r.rw / 2; const y = top + 28 + CAP.lh * (ri + 0.5);
    r.row.forEach(o => {
      const active = t >= wStart[o.j]; const cur = active && (o.j === words.length - 1 || t < wStart[o.j + 1]);
      if (cur) { ctx.fillStyle = CAP.green; rr(x - 12, y - CAP.lh / 2 + 6, o.ww + 24, CAP.lh - 10, 16); ctx.fill(); }
      ctx.font = `${cur ? 'italic ' : ''}600 ${CAP.font}px Lora`;
      ctx.fillStyle = cur ? CAP.cream : (active ? CAP.ink : 'rgba(58,38,25,0.55)');
      ctx.fillText(o.w, x, y + 3); x += o.ww + SP;
    });
  });
  ctx.restore();
}
