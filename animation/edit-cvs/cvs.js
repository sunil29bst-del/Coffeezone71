// Commercial vs Specialty edit. Built on the base engine (edit.html): ctx, C, W, H, LINES, IMG, helpers, scene(14) end card.
let SHOTS = [];
const FR = {};
const RUST = '#C8553A', GREEN = '#5F8A4E';
window.setup2 = (caps, shots) => { LINES = caps; SHOTS = shots; };

const clean = s => s.toLowerCase().replace(/[^a-z0-9']/g, '');
// spoken time of the first word starting with `w` in a caption line ending after `after`
function wt(w, after = 0) {
  for (const L of LINES) {
    if (L.end <= after) continue;
    const ws = L.text.split(' ');
    const j = ws.findIndex(x => clean(x).startsWith(w.toLowerCase()));
    if (j >= 0) return L.ws ? L.ws[j] : L.start + wordTime(L, j);
  }
  return 1e9;
}
function loadFrame(f) {
  if (FR[f]) return Promise.resolve(FR[f]);
  return new Promise(r => { const im = new Image(); im.onload = () => { FR[f] = im; r(im); }; im.onerror = () => r(null); im.src = 'frames/' + String(f).padStart(5, '0') + '.jpg'; });
}
function cover(im, zoom = 1, blur = 0, ox = 0) {
  const s = Math.max(W / im.width, H / im.height) * zoom;
  ctx.save(); if (blur) ctx.filter = `blur(${blur}px) brightness(0.8)`;
  ctx.drawImage(im, W / 2 - im.width * s / 2 + ox, H / 2 - im.height * s / 2, im.width * s, im.height * s); ctx.restore();
}
function shade() {
  const g = ctx.createLinearGradient(0, 1250, 0, H); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.6)');
  ctx.fillStyle = g; ctx.fillRect(0, 1250, W, H - 1250);
  const g2 = ctx.createLinearGradient(0, 0, 0, 520); g2.addColorStop(0, 'rgba(0,0,0,0.45)'); g2.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = g2; ctx.fillRect(0, 0, W, 520);
}

/* ---------- flags ---------- */
function star(o, cx, cy, r, fill = true) {
  o.beginPath(); for (let i = 0; i < 10; i++) { const rr_ = i % 2 ? r * 0.4 : r, a = -Math.PI / 2 + i * Math.PI / 5; o.lineTo(cx + Math.cos(a) * rr_, cy + Math.sin(a) * rr_); } o.closePath(); fill ? o.fill() : o.stroke();
}
function paintFlag(o, c, w, h) {
  const bands = (cols, vert = false) => cols.forEach((col, i) => { o.fillStyle = col; vert ? o.fillRect(i * w / cols.length, 0, w / cols.length + 1, h) : o.fillRect(0, i * h / cols.length, w, h / cols.length + 1); });
  if (c === 'br') { o.fillStyle = '#009B3A'; o.fillRect(0, 0, w, h); o.fillStyle = '#FEDF00'; o.beginPath(); o.moveTo(w * 0.08, h / 2); o.lineTo(w / 2, h * 0.1); o.lineTo(w * 0.92, h / 2); o.lineTo(w / 2, h * 0.9); o.fill();
    o.fillStyle = '#002776'; o.beginPath(); o.arc(w / 2, h / 2, h * 0.25, 0, 7); o.fill(); o.save(); o.beginPath(); o.arc(w / 2, h / 2, h * 0.25, 0, 7); o.clip();
    o.strokeStyle = '#fff'; o.lineWidth = h * 0.045; o.beginPath(); o.arc(w * 0.45, h * 1.05, h * 0.62, 0, 7); o.stroke(); o.restore(); }
  if (c === 'vn') { o.fillStyle = '#DA251D'; o.fillRect(0, 0, w, h); o.fillStyle = '#FFFF00'; star(o, w / 2, h / 2, h * 0.32); }
  if (c === 'id') bands(['#CE1126', '#fff']);
  if (c === 'in') { bands(['#FF9933', '#fff', '#138808']); o.strokeStyle = '#000080'; o.lineWidth = h * 0.025; o.beginPath(); o.arc(w / 2, h / 2, h * 0.13, 0, 7); o.stroke(); }
  if (c === 'et') { bands(['#078930', '#FCDD09', '#DA121A']); o.fillStyle = '#0F47AF'; o.beginPath(); o.arc(w / 2, h / 2, h * 0.27, 0, 7); o.fill(); o.strokeStyle = '#FCDD09'; o.lineWidth = h * 0.025; star(o, w / 2, h / 2, h * 0.2, false); }
  if (c === 'co') { o.fillStyle = '#FCD116'; o.fillRect(0, 0, w, h / 2); o.fillStyle = '#003893'; o.fillRect(0, h / 2, w, h / 4 + 1); o.fillStyle = '#CE1126'; o.fillRect(0, h * 3 / 4, w, h / 4); }
}
function flag(country, x, y, w, t, a = 1, pole = true) {
  if (a <= 0) return; const h = w * 0.64, N = 24;
  ctx.save(); ctx.globalAlpha *= clamp(a); ctx.translate(x, y);
  if (pole) { ctx.fillStyle = '#7A5A3A'; rr(-w / 2 - 18, -h / 2 - 10, 14, h * 1.9, 7); ctx.fill(); ctx.fillStyle = C.gold; ctx.beginPath(); ctx.arc(-w / 2 - 11, -h / 2 - 14, 13, 0, 7); ctx.fill(); }
  ctx.fillStyle = 'rgba(0,0,0,0.18)'; rr(-w / 2 + 8, -h / 2 + 12, w, h, 10); ctx.fill();
  const off = document.createElement('canvas'); off.width = w; off.height = h; paintFlag(off.getContext('2d'), country, w, h);
  for (let i = 0; i < N; i++) {
    const sx = i * w / N, dy = Math.sin(i / N * Math.PI * 2 - t * 6) * h * 0.05 * (i / N);
    const sv = 0.12 * Math.cos(i / N * Math.PI * 2 - t * 6) * (i / N);
    ctx.drawImage(off, sx, 0, w / N + 1, h, -w / 2 + sx, -h / 2 + dy, w / N + 1, h);
    ctx.fillStyle = sv > 0 ? `rgba(255,255,255,${sv})` : `rgba(0,0,0,${-sv})`; ctx.fillRect(-w / 2 + sx, -h / 2 + dy, w / N + 1, h);
  }
  ctx.restore();
}

/* ---------- pop-ups ---------- */
function popPill(s, x, y, size, bg, fg, t, t0, t1) {
  if (t < t0 || t > t1) return; const a = eBack(P(t, t0, 0.35)) * (1 - P(t, t1 - 0.2, 0.2));
  ctx.save(); ctx.translate(x, y); ctx.scale(a, a); pill(s, 0, 0, size, bg, fg); ctx.restore();
}
function popText(s, x, y, size, col, t, t0, t1, rot = 0, stroke = '#fff') {
  if (t < t0 || t > t1) return; const a = eBack(P(t, t0, 0.35)) * (1 - P(t, t1 - 0.2, 0.2));
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(a, a); text(s, 0, 0, size, col, 800, 'center', stroke, 16); ctx.restore();
}
function stamp(s, x, y, size, col, t, t0, rot = -0.12) {
  if (t < t0) return; const k = P(t, t0, 0.25); const sc = 1.8 - 0.8 * eOut(k);
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(sc, sc); ctx.globalAlpha *= clamp(k * 2);
  ctx.font = `800 ${size}px P`; const w = ctx.measureText(s).width + size * 0.9, h = size * 1.45;
  ctx.fillStyle = 'rgba(255,255,255,0.88)'; rr(-w / 2, -h / 2, w, h, 16); ctx.fill();
  ctx.strokeStyle = col; ctx.lineWidth = 9; rr(-w / 2, -h / 2, w, h, 16); ctx.stroke(); text(s, 0, 3, size, col, 800); ctx.restore();
}
function tick(x, y, s, p, col = '#fff') {
  if (p <= 0) return; ctx.save(); ctx.strokeStyle = col; ctx.lineWidth = s * 0.18; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.beginPath();
  const pts = [[-0.4, 0], [-0.1, 0.3], [0.45, -0.35]]; const L1 = 0.42, L2 = 0.78, tot = L1 + L2, d = p * tot;
  ctx.moveTo(x + pts[0][0] * s, y + pts[0][1] * s);
  if (d <= L1) { const u = d / L1; ctx.lineTo(x + lerp(pts[0][0], pts[1][0], u) * s, y + lerp(pts[0][1], pts[1][1], u) * s); }
  else { ctx.lineTo(x + pts[1][0] * s, y + pts[1][1] * s); const u = (d - L1) / L2; ctx.lineTo(x + lerp(pts[1][0], pts[2][0], u) * s, y + lerp(pts[1][1], pts[2][1], u) * s); }
  ctx.stroke(); ctx.restore();
}
function cross(x, y, s, p, col = '#D62E2E') {
  if (p <= 0) return; ctx.save(); ctx.strokeStyle = col; ctx.lineWidth = s * 0.16; ctx.lineCap = 'round';
  const a = clamp(p * 2), b = clamp(p * 2 - 1);
  ctx.beginPath(); ctx.moveTo(x - s / 2, y - s / 2); ctx.lineTo(x - s / 2 + s * a, y - s / 2 + s * a); ctx.stroke();
  if (b > 0) { ctx.beginPath(); ctx.moveTo(x + s / 2, y - s / 2); ctx.lineTo(x + s / 2 - s * b, y - s / 2 + s * b); ctx.stroke(); }
  ctx.restore();
}
function card(x, y, w, h, r = 30, col = '#fff') { ctx.fillStyle = 'rgba(60,35,20,0.13)'; rr(x - w / 2 + 6, y - h / 2 + 10, w, h, r); ctx.fill(); ctx.fillStyle = col; rr(x - w / 2, y - h / 2, w, h, r); ctx.fill(); }

/* ---------- props ---------- */
function mug(x, y, s, mood = 0, coffee = C.coffee) { // mood: 0 none, -1 sad, 1 happy
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  ctx.fillStyle = 'rgba(60,35,20,0.15)'; ctx.beginPath(); ctx.ellipse(0, 175, 230, 30, 0, 0, 7); ctx.fill();
  ctx.strokeStyle = '#fff'; ctx.lineWidth = 34; ctx.beginPath(); ctx.arc(175, 20, 75, -1.2, 1.2); ctx.stroke();
  ctx.strokeStyle = '#E2D6C6'; ctx.lineWidth = 6; ctx.beginPath(); ctx.arc(175, 20, 92, -1.1, 1.1); ctx.stroke();
  ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.moveTo(-190, -120); ctx.lineTo(190, -120); ctx.lineTo(165, 120); ctx.quadraticCurveTo(160, 170, 110, 170); ctx.lineTo(-110, 170); ctx.quadraticCurveTo(-160, 170, -165, 120); ctx.closePath(); ctx.fill();
  ctx.fillStyle = '#EFE6DA'; ctx.fillRect(-190, -120, 380, 14);
  ctx.fillStyle = coffee; ctx.beginPath(); ctx.ellipse(0, -120, 190, 34, 0, 0, 7); ctx.fill();
  ctx.fillStyle = '#fff'; ctx.lineWidth = 10; ctx.strokeStyle = '#fff'; ctx.beginPath(); ctx.ellipse(0, -120, 190, 34, 0, 0, 7); ctx.stroke();
  if (mood) { ctx.fillStyle = C.ink; ctx.beginPath(); ctx.arc(-60, 10, 16, 0, 7); ctx.arc(60, 10, 16, 0, 7); ctx.fill();
    ctx.strokeStyle = C.ink; ctx.lineWidth = 12; ctx.lineCap = 'round'; ctx.beginPath();
    if (mood < 0) { ctx.arc(0, 105, 48, Math.PI * 1.15, Math.PI * 1.85); ctx.stroke(); ctx.beginPath(); ctx.moveTo(-85, -25); ctx.lineTo(-40, -12); ctx.moveTo(85, -25); ctx.lineTo(40, -12); ctx.stroke(); }
    else { ctx.arc(0, 40, 48, 0.15 * Math.PI, 0.85 * Math.PI); ctx.stroke(); ctx.fillStyle = 'rgba(226,115,58,0.35)'; ctx.beginPath(); ctx.arc(-110, 60, 22, 0, 7); ctx.arc(110, 60, 22, 0, 7); ctx.fill(); } }
  ctx.restore();
}
function bigBean(x, y, s, col, rot = 0) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s);
  ctx.fillStyle = 'rgba(60,35,20,0.15)'; ctx.beginPath(); ctx.ellipse(10, 20, 260, 180, 0, 0, 7); ctx.fill();
  ctx.fillStyle = col; ctx.beginPath(); ctx.ellipse(0, 0, 260, 180, 0, 0, 7); ctx.fill();
  const g = ctx.createRadialGradient(-80, -70, 20, 0, 0, 280); g.addColorStop(0, 'rgba(255,255,255,0.25)'); g.addColorStop(1, 'rgba(0,0,0,0.15)'); ctx.fillStyle = g; ctx.beginPath(); ctx.ellipse(0, 0, 260, 180, 0, 0, 7); ctx.fill();
  ctx.strokeStyle = 'rgba(0,0,0,0.35)'; ctx.lineWidth = 16; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(-210, 10); ctx.bezierCurveTo(-80, -70, 80, 80, 210, -10); ctx.stroke();
  ctx.restore();
}
function tin(x, y, s) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  ctx.fillStyle = '#9DA3A8'; rr(-100, -130, 200, 260, 14); ctx.fill(); ctx.fillStyle = RUST; ctx.fillRect(-100, -70, 200, 130);
  ctx.fillStyle = '#C4C9CD'; ctx.beginPath(); ctx.ellipse(0, -130, 100, 24, 0, 0, 7); ctx.fill(); ctx.strokeStyle = '#7C8287'; ctx.lineWidth = 5; ctx.stroke();
  text('COFFEE', 0, -18, 34, '#fff'); text('GROUND', 0, 22, 22, '#FFE7D8', 700); ctx.restore();
}
function jar(x, y, s) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  ctx.fillStyle = C.coffee2; rr(-80, -150, 160, 46, 10); ctx.fill();
  ctx.fillStyle = 'rgba(196,229,236,0.55)'; rr(-100, -110, 200, 250, 34); ctx.fill(); ctx.strokeStyle = C.glassS; ctx.lineWidth = 6; ctx.stroke();
  ctx.fillStyle = '#4A2A1A'; rr(-90, -40, 180, 170, 28); ctx.fill();
  for (let i = 0; i < 40; i++) { ctx.fillStyle = 'rgba(160,100,60,0.6)'; ctx.fillRect(-80 + rnd(i) * 160, -35 + rnd(i + 50) * 160, 6, 6); }
  ctx.fillStyle = '#fff'; rr(-70, 0, 140, 70, 10); ctx.fill(); text('INSTANT', 0, 36, 28, C.ink); ctx.restore();
}
function machine(x, y, s, t) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  ctx.fillStyle = '#3E4348'; rr(-110, -150, 220, 300, 20); ctx.fill(); ctx.fillStyle = '#2A2E32'; rr(-80, -40, 160, 150, 12); ctx.fill();
  ctx.fillStyle = '#7FD1E8'; rr(-70, -125, 140, 55, 8); ctx.fill(); text('1 · 2 · 3', 0, -97, 26, '#1B3A44', 800);
  ctx.fillStyle = '#9DA3A8'; ctx.fillRect(-20, -40, 40, 22);
  ctx.fillStyle = '#fff'; rr(-35, 45, 70, 60, 8); ctx.fill(); ctx.fillStyle = C.coffee; ctx.fillRect(-4, -18, 8, 63 * (0.5 + 0.5 * Math.sin(t * 9)) );
  ctx.restore();
}
function pin(x, y, s) { ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.fillStyle = RUST; ctx.beginPath(); ctx.arc(0, -40, 70, Math.PI * 0.85, Math.PI * 2.15); ctx.lineTo(0, 80); ctx.closePath(); ctx.fill(); ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(0, -40, 28, 0, 7); ctx.fill(); ctx.restore(); }
function person(x, y, s, col = C.coffee) { ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.fillStyle = col; ctx.beginPath(); ctx.arc(0, -55, 48, 0, 7); ctx.fill(); ctx.beginPath(); ctx.moveTo(-85, 95); ctx.quadraticCurveTo(-85, 5, 0, 5); ctx.quadraticCurveTo(85, 5, 85, 95); ctx.closePath(); ctx.fill();
  ctx.fillStyle = '#C8874F'; ctx.beginPath(); ctx.ellipse(0, -92, 90, 18, 0, 0, 7); ctx.fill(); ctx.beginPath(); ctx.ellipse(0, -105, 50, 30, 0, Math.PI, 0); ctx.fill(); ctx.restore(); }
function calendar(x, y, s, label) { ctx.save(); ctx.translate(x, y); ctx.scale(s, s); card(0, 0, 300, 300, 26); ctx.fillStyle = RUST; rr(-150, -150, 300, 90, { valueOf: () => 26 } && 26); ctx.fill(); ctx.fillRect(-150, -100, 300, 40);
  ctx.fillStyle = C.ink; rr(-80, -175, 22, 60, 11); ctx.fill(); rr(58, -175, 22, 60, 11); ctx.fill(); text(label, 0, 50, 92, C.ink); ctx.restore(); }

/* ---------- image shots ---------- */
function imgShot(name, lt, d, t) {
  const im = IMG[name]; if (!im) return;
  const ar = im.width / im.height;
  if (ar <= 0.82) { cover(im, 1.04 + 0.07 * lt / d); shade(); return true; }
  cover(im, 1.3, 40);
  ctx.fillStyle = 'rgba(30,18,10,0.25)'; ctx.fillRect(0, 0, W, H);
  const w = ar >= 1.2 ? 960 : 820, h = w / ar;
  const k = eBack(P(lt, 0, 0.5)); ctx.save(); ctx.translate(540, 840); ctx.rotate(-0.02); ctx.scale(k, k);
  photo(im, 0, 0, w, h, 1 + 0.06 * lt / d, 1); ctx.restore(); return true;
}
function pan(side, lt, d) {
  const im = IMG.gradient; const s = H / im.height * 1.05, iw = im.width * s;
  const x0 = side === 'dark' ? W - iw + 60 : -60, x1 = side === 'dark' ? W - iw : 0;
  ctx.drawImage(im, lerp(x0, x1, eIO(lt / d)), (H - im.height * s) / 2, iw, im.height * s); shade();
}

/* ---------- custom scenes ---------- */
function custom(kind, lt, d, t, sh) {
  const T0 = sh.t0, T1 = sh.t1;
  switch (kind) {
    case 'hook': {
      const tf = wt('flavour'), tc = wt('cheap');
      const hi = t < tf ? 0 : t < tc ? 1 : 2; // 1 = specialty, 2 = commercial
      popText('NOT ALL COFFEE', 540, 300, 92, C.ink, t, 0.05, 99);
      popText('IS THE SAME', 540, 410, 92, C.orange, t, 0.45, 99);
      const items = [['commbag', 285, 2, 'JUST CHEAP', RUST, 0.1], ['specbag', 795, 1, 'FLAVOUR', C.teal, 0.25]];
      for (const [n, x, id, lab, col, st] of items) {
        const a = eBack(P(lt, st, 0.5)); const on = hi === id, off = hi && !on;
        const k = a * (on ? 1 + 0.12 * eBack(P(t, id === 1 ? tf : tc, 0.35)) : 1);
        ctx.save(); ctx.translate(x, 860); ctx.rotate(x < 540 ? -0.04 : 0.04); ctx.scale(k, k); ctx.globalAlpha = off ? 0.45 : 1;
        photo(IMG[n], 0, 0, 440, 550, 1.55, 1); ctx.restore();
        if (on) popPill(lab, x, 1185, 48, col, '#fff', t, id === 1 ? tf - 0.05 : tc - 0.05, 99);
      }
      const v = eBack(P(lt, 0.5, 0.4)); ctx.save(); ctx.translate(540, 860); ctx.scale(v, v); ctx.fillStyle = C.ink; ctx.beginPath(); ctx.arc(0, 0, 78, 0, 7); ctx.fill(); ctx.strokeStyle = C.gold; ctx.lineWidth = 8; ctx.stroke(); text('VS', 0, 4, 64, C.gold); ctx.restore();
      break; }
    case 'vs': {
      popText('COMMERCIAL', 540, 330, 112, RUST, t, wt('commercial', 5) - 0.1, 99);
      popText('vs', 540, 440, 70, C.ink, t, wt('versus') - 0.1, 99);
      popText('SPECIALTY', 540, 550, 112, C.teal, t, wt('specialty', 5) - 0.1, 99);
      const k = eBack(P(lt, 0.2, 0.5)); ctx.save(); ctx.translate(540, 1000); ctx.rotate(-0.02); ctx.scale(k, k); photo(IMG.split, 0, 0, 640, 640, 1 + 0.06 * lt / d, 1); ctx.restore();
      break; }
    case 'where': {
      popPill('SUPERMARKET SHELVES', 540, 380, 50, RUST, '#fff', t, wt('supermarket') - 0.15, 99);
      const it = [['tins', 200, 'TINS'], ['instant', 540, 'INSTANT JARS'], ['office', 880, 'OFFICE MACHINES']];
      it.forEach(([w, x, lab], i) => { const t0 = wt(w, 14) - 0.15; if (t < t0) return; const k = eBack(P(t, t0, 0.45)); const bob = Math.sin(t * 3 + i) * 6;
        ctx.save(); ctx.translate(x, 900 + bob); ctx.scale(k * 1.45, k * 1.45);
        if (i === 0) tin(0, 0, 1); if (i === 1) jar(0, 0, 1); if (i === 2) machine(0, 0, 1, t); ctx.restore();
        ctx.save(); ctx.globalAlpha = clamp(k); text(lab, x, 1180, i === 2 ? 36 : 42, C.ink, 800); ctx.restore(); });
      break; }
    case 'market': {
      const ts = wt('stock') - 0.2, tq = wt('quality', 24) - 0.15;
      const dim = 1 - 0.7 * P(t, tq, 0.3);
      ctx.save(); ctx.globalAlpha = dim; const k = eOut(P(lt, 0, 0.4)); ctx.translate(540, 800); ctx.scale(k, k); ctx.translate(-540, -800);
      card(540, 800, 900, 640, 34); text('COFFEE PRICE', 150, 540, 40, C.ink, 800, 'left');
      ctx.strokeStyle = '#EADFD0'; ctx.lineWidth = 3; for (let y = 620; y <= 1060; y += 88) { ctx.beginPath(); ctx.moveTo(140, y); ctx.lineTo(940, y); ctx.stroke(); }
      const prog = P(lt, 0.2, 2.2), N = 60; let v = 0.5, px, py; ctx.lineWidth = 9; ctx.lineJoin = 'round';
      ctx.beginPath(); for (let i = 0; i <= N * prog; i++) { v += (rnd(i * 3.3) - 0.5) * 0.16; v = clamp(v, 0.08, 0.92); px = 150 + i / N * 780; py = 1060 - v * 440; i ? ctx.lineTo(px, py) : ctx.moveTo(px, py); }
      ctx.strokeStyle = C.teal; ctx.stroke(); if (prog > 0) { ctx.fillStyle = C.teal; ctx.beginPath(); ctx.arc(px, py, 14, 0, 7); ctx.fill(); }
      ctx.restore();
      popPill('SET ON THE STOCK MARKET', 540, 380, 48, C.ink, '#fff', t, ts, tq + 0.2);
      if (t > tq) { const a = eBack(P(t, tq, 0.4)); ctx.save(); ctx.translate(540, 760); ctx.scale(a, a); mug(0, 0, 0.9, 0); ctx.restore(); cross(540, 770, 380, P(t, tq + 0.35, 0.5));
        popPill('NOT BY QUALITY', 540, 1150, 56, RUST, '#fff', t, tq + 0.3, 99); }
      break; }
    case 'blend': {
      const tb = wt('cheaper') - 0.2, tf = wt('farms') - 0.2, tc = wt('countries') - 0.2, tm = wt('mixed') - 0.2;
      const shake = t > tm ? Math.sin(t * 40) * 8 * (1 - P(t, tm + 0.6, 0.5)) : 0;
      const k = eBack(P(lt, 0, 0.5)); ctx.save(); ctx.translate(540 + shake, 860); ctx.rotate(shake * 0.004); ctx.scale(k, k); photo(IMG.commbag, 0, 0, 400, 500, 1.55, 1); ctx.restore();
      popPill('A BLEND OF CHEAPER BEANS', 540, 330, 46, RUST, '#fff', t, tb, tf);
      popPill('MANY FARMS', 540, 330, 54, C.coffee, '#fff', t, tf, tc);
      popPill('MANY COUNTRIES', 540, 330, 54, C.ink, '#fff', t, tc, tm);
      popPill('ALL MIXED TOGETHER', 540, 330, 54, RUST, '#fff', t, tm, 99);
      // beans flying into the bag
      if (t > tb) for (let i = 0; i < 26; i++) { const st = tb + (i % 13) * 0.35; const p = P(t, st, 1.1); if (p <= 0 || p >= 1) continue;
        const an = rnd(i) * Math.PI * 2, r0 = 620; const x = 540 + Math.cos(an) * r0 * (1 - eIn(p)), y = 860 + Math.sin(an) * r0 * 0.9 * (1 - eIn(p));
        bean(x, y, 20, an + t * 4, i % 2 ? '#3B2116' : '#6A4128'); }
      const fl = [['br', 190, 600], ['vn', 890, 600], ['id', 190, 1110], ['in', 890, 1110]];
      fl.forEach(([c, x, y], i) => { const st = tc + i * 0.15; if (t < st) return; let a = eBack(P(t, st, 0.4)); let fx = x, fy = y;
        if (t > tm) { const p = eIn(P(t, tm + 0.2 + i * 0.08, 0.6)); fx = lerp(x, 540, p); fy = lerp(y, 860, p); a *= 1 - p; }
        ctx.save(); ctx.translate(fx, fy); ctx.scale(a, a); flag(c, 0, 0, 190, t + i, 1, false); ctx.restore(); });
      break; }
    case 'unknown': {
      const tw = wt('where', 32) - 0.15, th = wt('who', 32) - 0.15;
      [[tw, 290, 'WHERE?', 0], [th, 790, 'WHO?', 1]].forEach(([t0, x, lab, i]) => { if (t < t0) return; const k = eBack(P(t, t0, 0.45)); ctx.save(); ctx.translate(x, 820); ctx.scale(k, k);
        ctx.fillStyle = 'rgba(60,35,20,0.13)'; ctx.beginPath(); ctx.arc(6, 12, 210, 0, 7); ctx.fill(); ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(0, 0, 210, 0, 7); ctx.fill();
        if (i === 0) pin(0, -10, 1.4); else person(0, 20, 1.25);
        const q = 1 + 0.08 * Math.sin(t * 6 + i); ctx.save(); ctx.translate(140, -140); ctx.rotate(0.2); ctx.scale(q, q); text('?', 0, 0, 170, C.orange, 800, 'center', '#fff', 18); ctx.restore();
        ctx.restore(); popText(lab, x, 1110, 74, C.ink, t, t0 + 0.1, 99); });
      popPill('NO IDEA WHERE IT CAME FROM', 540, 380, 44, C.ink, '#fff', t, T0 + 0.2, 99);
      break; }
    case 'defects': {
      const th = wt('hides') - 0.1;
      const k = eBack(P(lt, 0, 0.5)); ctx.save(); ctx.translate(540, 830); ctx.scale(k, k);
      bigBean(0, 0, 1.25, '#B98D62', -0.2);
      const dk = P(t, th, 0.6);
      const spots = [[-150, -60], [90, 70], [160, -80], [-40, 110]];
      spots.forEach(([x, y], i) => { ctx.fillStyle = '#3A2A1E'; ctx.beginPath(); ctx.ellipse(x, y, 26 + 8 * (i % 2), 18, i, 0, 7); ctx.fill(); });
      ctx.save(); ctx.rotate(-0.2); ctx.globalAlpha = 0.97 * dk; ctx.fillStyle = '#24140C'; ctx.beginPath(); ctx.ellipse(0, 0, 330, 228, 0, 0, 7); ctx.fill();
      ctx.strokeStyle = 'rgba(255,255,255,0.15)'; ctx.lineWidth = 18; ctx.beginPath(); ctx.moveTo(-260, 12); ctx.bezierCurveTo(-100, -88, 100, 100, 260, -12); ctx.stroke(); ctx.restore();
      spots.forEach(([x, y], i) => { const a = eBack(P(lt, 0.3 + i * 0.15, 0.35)) * (1 - dk); if (a <= 0) return; ctx.save(); ctx.translate(x, y); ctx.scale(a, a); ctx.strokeStyle = '#D62E2E'; ctx.lineWidth = 9; ctx.beginPath(); ctx.arc(0, 0, 52, 0, 7); ctx.stroke(); ctx.restore(); });
      ctx.restore();
      popPill('DEFECTS', 540, 1150, 52, '#D62E2E', '#fff', t, T0 + 0.5, th + 0.3);
      stamp('HIDDEN', 540, 1150, 70, C.ink, t, th + 0.4);
      popPill('A DARK ROAST HIDES DEFECTS', 540, 360, 46, RUST, '#fff', t, wt('defects', 40) - 0.2, 99);
      break; }
    case 'same': {
      const te = wt('every', 42) - 0.2, tsm = wt('same', 43) - 0.15;
      for (let i = 0; i < 5; i++) { const st = te + i * 0.12; if (t < st) continue; const k = eBack(P(t, st, 0.35)); const x = 130 + i * 200;
        ctx.save(); ctx.translate(x, 880); ctx.scale(k, k); mug(0, 0, 0.47, 0); ctx.restore(); ctx.save(); ctx.globalAlpha = clamp(k); text(`BATCH ${i + 1}`, x, 1010, 30, '#8A7563', 700); ctx.restore(); }
      stamp('ALL THE SAME', 540, 1150, 70, RUST, t, tsm);
      popPill('EVERY BATCH', 540, 380, 54, C.ink, '#fff', t, te, 99);
      break; }
    case 'stale': {
      const tm = wt('months') - 0.15, ta = wt('aromas') - 0.15, tg = wt('gone', 47) - 0.15;
      const ms = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN'];
      const fl = Math.max(0, Math.floor((t - tm) / 0.3)); const lab = t < tm ? 'JAN' : ms[Math.min(ms.length - 1, fl)];
      const k = eBack(P(lt, 0, 0.45)); ctx.save(); ctx.translate(540, 650); ctx.scale(k, k); calendar(0, 0, 1.05, lab); ctx.restore();
      popPill('GROUND MONTHS AGO', 540, 330, 52, RUST, '#fff', t, tm, 99);
      if (t > ta - 0.5) { const a = eBack(P(t, ta - 0.5, 0.4)); ctx.save(); ctx.translate(540, 1130); ctx.scale(a, a); mug(0, 0, 0.55, 0); ctx.restore();
        const fade = 1 - P(t, tg, 0.6);
        for (let j = 0; j < 3; j++) { ctx.save(); ctx.globalAlpha = 0.75 * fade * P(t, ta, 0.4); ctx.strokeStyle = C.orange; ctx.lineWidth = 12; ctx.lineCap = 'round'; ctx.beginPath();
          for (let s = 0; s <= 20; s++) { const y = 1030 - s * 8, x = 470 + j * 70 + Math.sin(s * 0.5 + t * 4 + j) * 16; s ? ctx.lineTo(x, y) : ctx.moveTo(x, y); } ctx.stroke(); ctx.restore(); }
        popText('AROMA', 820, 960, 50, C.orange, t, ta, tg + 0.1); stamp('GONE', 820, 960, 62, '#D62E2E', t, tg); }
      break; }
    case 'sad': {
      const k = eBack(P(lt, 0, 0.5)); const wob = Math.sin(t * 3) * 0.03; ctx.save(); ctx.translate(540, 860); ctx.rotate(wob); ctx.scale(k, k); mug(0, 0, 1.3, -1, '#2A160C'); ctx.restore();
      stamp('FLAT', 260, 400, 70, '#7A7A7A', t, wt('flat') - 0.1, -0.15);
      stamp('BITTER', 800, 500, 70, RUST, t, wt('bitter', 49) - 0.1, 0.1);
      stamp('BURNT', 540, 1170, 76, C.ink, t, wt('burnt') - 0.1, -0.05);
      break; }
    case 'score': {
      const tsc = wt('score', 60) - 0.1, th = wt('100', 60), t80 = wt('80') - 0.15, tdf = wt('defects', 65) - 0.15, tsp = wt('specialty', 66);
      const cx = 540, cy = 930, R = 360;
      popPill('SCORED OUT OF 100', 540, 330, 52, C.ink, '#fff', t, tsc, t80);
      popPill('80+ POINTS = SPECIALTY', 540, 330, 50, C.teal, '#fff', t, t80, 99);
      const k = eOut(P(lt, 0, 0.5)); ctx.save(); ctx.globalAlpha = k;
      card(cx, cy - 120, 940, 620, 40);
      ctx.lineCap = 'butt'; ctx.lineWidth = 70;
      ctx.strokeStyle = '#E4D8C8'; ctx.beginPath(); ctx.arc(cx, cy, R - 50, Math.PI, Math.PI * 1.8); ctx.stroke();
      const glow = P(t, t80, 0.4); ctx.strokeStyle = glow ? C.teal : '#BFD8D5'; ctx.beginPath(); ctx.arc(cx, cy, R - 50, Math.PI * 1.8, Math.PI * 2); ctx.stroke();
      if (glow) { ctx.save(); ctx.globalAlpha = 0.35 * glow * (0.6 + 0.4 * Math.sin(t * 8)); ctx.lineWidth = 110; ctx.beginPath(); ctx.arc(cx, cy, R - 50, Math.PI * 1.8, Math.PI * 2); ctx.stroke(); ctx.restore(); }
      [[0, '0'], [0.5, '50'], [0.8, '80'], [1, '100']].forEach(([f, s]) => { const an = Math.PI * (1 + f); text(s, cx + Math.cos(an) * (R + 40), cy + Math.sin(an) * (R + 40) + (f === 0 || f === 1 ? 0 : -6), 40, f === 0.8 ? C.teal : '#8A7563', 800); });
      // needle
      let v = 0; if (t > tsc) v = 100 * eIO(P(t, tsc, Math.max(0.6, th - tsc + 0.3))); if (t > th + 0.3) v = lerp(100, 88, eOut(P(t, th + 0.3, 0.6)));
      const an = Math.PI * (1 + v / 100); ctx.strokeStyle = C.ink; ctx.lineWidth = 16; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(cx + Math.cos(an) * (R - 110), cy + Math.sin(an) * (R - 110)); ctx.stroke();
      ctx.fillStyle = C.ink; ctx.beginPath(); ctx.arc(cx, cy, 30, 0, 7); ctx.fill();
      text(String(Math.round(v)), cx, cy - 130, 110, v >= 80 && t > t80 ? C.teal : C.ink, 800);
      ctx.restore();
      if (t > tdf) { const a = eBack(P(t, tdf, 0.4)); ctx.save(); ctx.translate(540, 1180); ctx.scale(a, a); card(0, 0, 640, 120, 60); tick(-250, 0, 70, P(t, tdf + 0.2, 0.4), C.teal); text('ALMOST NO DEFECTS', 40, 3, 46, C.ink, 800); ctx.restore(); }
      if (t > tsp) burst(540, 600, P(t, tsp, 0.8));
      break; }
    case 'share': {
      const ts = wt('small') - 0.2; const cx = 540, cy = 820, R = 300;
      const sw = eIO(P(lt, 0.1, 1.0)); ctx.lineWidth = 130; ctx.lineCap = 'butt';
      ctx.strokeStyle = C.coffee; ctx.beginPath(); ctx.arc(cx, cy, R, -Math.PI / 2 + 0.62, -Math.PI / 2 + 0.62 + (Math.PI * 2 - 0.62) * sw); ctx.stroke();
      if (t > ts) { const g = eBack(P(t, ts, 0.5)); ctx.strokeStyle = C.gold; ctx.lineWidth = 130 + 30 * g; ctx.beginPath(); ctx.arc(cx, cy, R + 15 * g, -Math.PI / 2 + 0.03, -Math.PI / 2 + 0.6 * clamp(g)); ctx.stroke(); }
      text('ALL THE COFFEE', cx, cy - 30, 46, C.ink, 800); text('IN THE WORLD', cx, cy + 30, 46, C.ink, 800);
      if (t > ts) { const a = eBack(P(t, ts + 0.2, 0.4)); ctx.save(); ctx.translate(830, 400); ctx.scale(a, a); pill('SPECIALTY', 0, 0, 44, C.gold, C.ink); ctx.restore();
        ctx.save(); ctx.globalAlpha = clamp(a); ctx.strokeStyle = C.ink; ctx.lineWidth = 6; ctx.setLineDash([6, 12]); ctx.beginPath(); ctx.moveTo(790, 450); ctx.lineTo(650, 520); ctx.stroke(); ctx.restore(); }
      popPill('ONLY A SMALL PART', 540, 1220, 54, C.ink, '#fff', t, ts + 0.3, 99);
      break; }
    case 'trace': {
      const k = eBack(P(lt, 0, 0.5)); ctx.save(); ctx.translate(290, 830); ctx.rotate(-0.03); ctx.scale(k, k); photo(IMG.specbag, 0, 0, 420, 525, 1.55, 1); ctx.restore();
      popPill('100% TRACEABLE', 290, 1170, 44, C.teal, '#fff', t, T0 + 0.3, 99);
      const rows = [['country', 'COUNTRY'], ['region', 'REGION'], ['farm', 'FARM'], ["farmer's", "FARMER'S NAME"], ['variety', 'VARIETY'], ['processed', 'PROCESS']];
      let after = T0 - 0.1; rows.forEach(([w, lab], i) => { const t0 = wt(w, after) - 0.15; after = t0 + 0.2; if (t < t0) return; const a = eOut(P(t, t0, 0.35)); const y = 520 + i * 108;
        ctx.save(); ctx.globalAlpha = a; ctx.translate((1 - a) * 200, 0); card(800, y, 430, 88, 44); ctx.fillStyle = C.teal; ctx.beginPath(); ctx.arc(625, y, 30, 0, 7); ctx.fill(); tick(625, y, 36, P(t, t0 + 0.15, 0.3));
        text(lab, 675, y + 2, 34, C.ink, 800, 'left'); ctx.restore(); });
      break; }
    case 'origin': {
      const c = sh.arg; const info = { et: ['ETHIOPIA', 'Ethiopia', 'FRUITY', '#8E2F5A'], br: ['BRAZIL', 'Brazil', 'CHOCOLATEY', '#5B3422'], co: ['COLOMBIA', 'Colombia', 'SWEET & JUICY', '#E2733A'] }[c];
      const tn = wt(info[1]) - 0.15, tfl = Math.max(T0 + 0.05, wt(info[2].split(' ')[0].toLowerCase(), T0 - 0.1) - 0.15);
      const k = eBack(P(lt, 0, 0.5)); const bump = 1 + 0.08 * Math.sin(Math.PI * P(t, tn, 0.4));
      ctx.save(); ctx.translate(560, 640); ctx.scale(k * bump, k * bump); flag(c, 0, 0, 560, t, 1, true); ctx.restore();
      popText(info[0], 540, 960, 104, C.ink, t, tn, 99);
      popPill(info[2], 540, 1110, 58, info[3], '#fff', t, tfl, 99);
      // flavour prop
      if (t > tfl) { const a = eBack(P(t, tfl + 0.1, 0.4)); ctx.save(); ctx.translate(540, 1270); ctx.scale(a, a);
        if (c === 'et') [[-120, 0, '#8E2F5A'], [-60, -20, '#B23A48'], [0, 5, '#6A1F4A'], [60, -15, '#C0392B'], [120, 5, '#8E2F5A']].forEach(([x, y, col]) => { ctx.fillStyle = col; ctx.beginPath(); ctx.arc(x, y, 30, 0, 7); ctx.fill(); ctx.fillStyle = 'rgba(255,255,255,0.4)'; ctx.beginPath(); ctx.arc(x - 9, y - 9, 8, 0, 7); ctx.fill(); });
        if (c === 'br') { ctx.fillStyle = '#4A2A1A'; rr(-150, -45, 300, 90, 10); ctx.fill(); ctx.strokeStyle = '#6A4128'; ctx.lineWidth = 6; for (let i = 1; i < 4; i++) { ctx.beginPath(); ctx.moveTo(-150 + i * 75, -45); ctx.lineTo(-150 + i * 75, 45); ctx.stroke(); } ctx.beginPath(); ctx.moveTo(-150, 0); ctx.lineTo(150, 0); ctx.stroke(); }
        if (c === 'co') { ctx.fillStyle = '#F39C34'; ctx.beginPath(); ctx.arc(0, 30, 70, Math.PI, 0); ctx.fill(); ctx.fillStyle = '#FFD59A'; ctx.beginPath(); ctx.arc(0, 30, 54, Math.PI, 0); ctx.fill(); ctx.strokeStyle = '#F39C34'; ctx.lineWidth = 5; for (let i = 1; i < 6; i++) { const an = Math.PI + i * Math.PI / 6; ctx.beginPath(); ctx.moveTo(0, 30); ctx.lineTo(Math.cos(an) * 54, 30 + Math.sin(an) * 54); ctx.stroke(); }
          [[-120, -10], [120, -20]].forEach(([x, y]) => { ctx.fillStyle = '#7FC6E8'; ctx.beginPath(); ctx.moveTo(x, y - 34); ctx.quadraticCurveTo(x + 26, y + 4, x, y + 16); ctx.quadraticCurveTo(x - 26, y + 4, x, y - 34); ctx.fill(); }); }
        ctx.restore(); }
      break; }
    case 'pay': {
      const tp = wt('pays') - 0.15, tm = wt('market', 99) - 0.15;
      popPill('PAYS FARMERS MUCH BETTER', 540, 340, 48, C.teal, '#fff', t, tp, 99);
      const base = 1130; const k = eOut(P(lt, 0, 0.4)); ctx.save(); ctx.globalAlpha = k; card(540, 830, 860, 720, 36);
      ctx.strokeStyle = '#D9CBB8'; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(170, base); ctx.lineTo(910, base); ctx.stroke(); ctx.restore();
      const hm = 230 * eOut(P(t, Math.min(tm, tp + 0.4), 0.6)), hs = 520 * eBack(P(t, tp + 0.2, 0.9));
      ctx.fillStyle = '#B5A592'; rr(250, base - hm, 200, hm, 16); ctx.fill(); ctx.fillStyle = C.gold; rr(630, base - hs, 200, hs, 16); ctx.fill();
      ctx.save(); ctx.globalAlpha = P(t, tp, 0.3); text('MARKET', 350, base + 48, 36, '#8A7563', 800); text('PRICE', 350, base + 90, 36, '#8A7563', 800); text('SPECIALTY', 730, base + 60, 40, C.ink, 800); ctx.restore();
      if (hs > 300) { for (let i = 0; i < 3; i++) { const a = eBack(P(t, tp + 0.9 + i * 0.15, 0.35)); ctx.save(); ctx.translate(730 + (i - 1) * 55, base - hs - 40 - (i === 1 ? 30 : 0)); ctx.scale(a, a); ctx.fillStyle = C.gold; ctx.beginPath(); ctx.arc(0, 0, 34, 0, 7); ctx.fill(); ctx.strokeStyle = '#C48A1E'; ctx.lineWidth = 6; ctx.stroke(); text('$', 0, 2, 38, '#8A5A0E', 800); ctx.restore(); } }
      break; }
    case 'tip': {
      const k = eBack(P(lt, 0, 0.45)); ctx.save(); ctx.translate(540, 780); ctx.scale(k, k);
      const g = ctx.createRadialGradient(0, -40, 20, 0, -40, 330); g.addColorStop(0, 'rgba(242,179,61,0.55)'); g.addColorStop(1, 'rgba(242,179,61,0)'); ctx.fillStyle = g; ctx.beginPath(); ctx.arc(0, -40, 330, 0, 7); ctx.fill();
      ctx.fillStyle = C.gold; ctx.beginPath(); ctx.arc(0, -60, 150, Math.PI * 0.8, Math.PI * 2.2); ctx.lineTo(55, 130); ctx.lineTo(-55, 130); ctx.closePath(); ctx.fill();
      ctx.fillStyle = '#8A7563'; rr(-62, 135, 124, 34, 10); ctx.fill(); rr(-55, 175, 110, 30, 10); ctx.fill();
      ctx.strokeStyle = '#fff'; ctx.lineWidth = 10; ctx.lineCap = 'round'; ctx.beginPath(); ctx.arc(-40, -90, 70, Math.PI * 1.05, Math.PI * 1.4); ctx.stroke();
      for (let i = 0; i < 8; i++) { const an = i / 8 * Math.PI * 2 + 0.2, pl = 0.6 + 0.4 * Math.sin(t * 8 + i); ctx.strokeStyle = C.gold; ctx.lineWidth = 12; ctx.beginPath(); ctx.moveTo(Math.cos(an) * 200, -60 + Math.sin(an) * 200); ctx.lineTo(Math.cos(an) * (200 + 60 * pl), -60 + Math.sin(an) * (200 + 60 * pl)); ctx.stroke(); }
      ctx.restore(); popText("HERE'S MY TIP", 540, 1150, 96, C.ink, t, T0 + 0.1, 99);
      break; }
    case 'check': {
      popPill('BEFORE YOU BUY, CHECK:', 540, 330, 48, C.ink, '#fff', t, T0, 99);
      const items = [['roast', 'ROAST DATE', 'cal'], ['origin', 'ORIGIN', 'pin'], ['whole', 'WHOLE BEANS', 'bean']];
      items.forEach(([w, lab, ic], i) => { const t0 = wt(w, 119.5) - 0.15; if (t < t0) return; const a = eBack(P(t, t0, 0.4)); const y = 560 + i * 230;
        ctx.save(); ctx.translate(540, y); ctx.scale(a, a); card(0, 0, 900, 190, 40);
        ctx.fillStyle = '#F4EADC'; ctx.beginPath(); ctx.arc(-340, 0, 70, 0, 7); ctx.fill();
        if (ic === 'cal') calendar(-340, 6, 0.34, '');
        if (ic === 'pin') pin(-340, 6, 0.6);
        if (ic === 'bean') bigBean(-340, 0, 0.22, '#5B3422', -0.4);
        text(`${i + 1}`, -215, 2, 60, C.orange, 800); text(lab, -165, 2, 60, C.ink, 800, 'left');
        ctx.fillStyle = GREEN; ctx.beginPath(); ctx.arc(355, 0, 50 * eBack(P(t, t0 + 0.3, 0.3)), 0, 7); ctx.fill(); tick(355, 0, 60, P(t, t0 + 0.4, 0.35));
        ctx.restore(); });
      const tr = wt('right', 123) - 0.1; stamp("YOU'RE ON THE RIGHT TRACK", 540, 1240, 46, GREEN, t, tr, -0.04);
      break; }
  }
}

/* ---------- pop-ups on footage / photo shots ---------- */
function overlays(t, sh) {
  const T1 = sh.t1, T0 = sh.t0;
  const at = (a, b) => T0 >= a - 0.01 && T0 < b;
  if (at(9.4, 9.5)) { popPill('ONCE YOU KNOW THE DIFFERENCE…', 540, 330, 44, '#fff', C.ink, t, wt('difference') - 0.3, T1); }
  if (at(12.7, 12.8)) popPill('COMMERCIAL COFFEE', 540, 330, 62, RUST, '#fff', t, T0 + 0.1, T1);
  if (at(19.7, 19.8)) { popPill('TRADED LIKE A COMMODITY', 540, 330, 50, C.ink, '#fff', t, wt('commodity') - 0.2, T1);
    popPill('OIL', 360, 1230, 56, '#2B2B2B', '#fff', t, wt('oil') - 0.15, T1); popPill('WHEAT', 720, 1230, 56, C.gold, C.ink, t, wt('wheat') - 0.15, T1); }
  if (at(36.4, 36.5)) popPill('ROASTED VERY DARK', 540, 330, 58, RUST, '#fff', t, wt('dark', 36) - 0.2, T1);
  if (at(38.4, 38.5)) { const t0 = wt('tastes', 38) - 0.2; popPill('DARK TASTES BETTER?', 540, 360, 58, '#fff', C.ink, t, t0, T1);
    if (t > t0 + 0.5) { const p = P(t, t0 + 0.6, 0.35); ctx.save(); ctx.strokeStyle = '#D62E2E'; ctx.lineWidth = 14; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(170, 375); ctx.lineTo(lerp(170, 910, p), lerp(375, 345, p)); ctx.stroke(); ctx.restore(); }
    stamp('NOPE', 540, 520, 70, '#D62E2E', t, wt('better', 38) + 0.1, -0.1); }
  if (at(52.2, 52.3)) popPill('SPECIALTY COFFEE', 540, 330, 62, C.teal, '#fff', t, T0 + 0.1, T1);
  if (at(54.4, 54.5)) popPill('TO BE CALLED "SPECIALTY"', 540, 330, 50, C.teal, '#fff', t, T0 + 0.1, T1);
  if (at(56.4, 56.5)) popPill('GRADED BY TRAINED TASTERS', 540, 330, 48, C.teal, '#fff', t, wt('graded') - 0.2, T1);
  if (at(58.3, 58.4)) popPill('Q GRADERS', 540, 330, 66, C.gold, C.ink, t, wt('graders') - 0.4, T1);
  if (at(71.7, 71.8)) popPill('TRACEABLE', 540, 330, 66, C.teal, '#fff', t, wt('traceable') - 0.2, T1);
  if (at(81.1, 81.2)) popPill('ROASTED LIGHTER', 540, 330, 60, C.teal, '#fff', t, wt('lighter') - 0.2, T1);
  if (at(82.7, 82.8)) popPill('TASTE THE ORIGIN', 540, 330, 60, C.teal, '#fff', t, T0 + 0.05, T1);
  if (at(91.4, 91.5)) { popPill('ROAST DATE', 540, 330, 62, C.orange, '#fff', t, wt('roast', 91) - 0.2, T1); popPill('= FRESH', 540, 1250, 60, GREEN, '#fff', t, wt('fresh', 92) - 0.15, T1); }
  if (at(94.1, 94.2)) popPill('IT MATTERS FOR FARMERS', 540, 330, 52, C.teal, '#fff', t, wt('matters') - 0.2, T1);
  if (at(101.2, 101.3)) { popPill('BACK INTO THE FARM', 540, 330, 54, GREEN, '#fff', t, wt('back') - 0.2, T1); popPill('+ THE NEXT HARVEST', 540, 440, 50, C.gold, C.ink, t, wt('harvest') - 0.3, T1); }
  if (at(104.8, 104.9)) popPill('SO, WHICH ONE IS BETTER?', 540, 330, 54, C.ink, '#fff', t, T0 + 0.1, T1);
  if (at(107.0, 107.1)) { popPill('CHEAP', 540, 330, 66, RUST, '#fff', t, wt('cheap', 107) - 0.15, T1); popPill('CONVENIENT', 540, 450, 60, '#fff', C.ink, t, wt('convenient') - 0.15, T1); }
  if (at(109.8, 109.9)) popPill('COSTS MORE', 540, 330, 66, C.gold, C.ink, t, wt('costs') - 0.15, T1);
  if (at(111.6, 111.7)) { popPill('FLAVOUR', 540, 330, 62, C.teal, '#fff', t, wt('flavour', 111) - 0.15, T1); popPill('FRESHNESS', 540, 450, 60, GREEN, '#fff', t, wt('freshness') - 0.15, T1); }
  if (at(113.8, 113.9)) popPill('A STORY IN EVERY CUP', 540, 330, 56, C.coffee, '#fff', t, wt('story') - 0.25, T1);
  if (at(116.7, 116.8)) popPill('CHECK 3 THINGS', 540, 330, 64, C.gold, C.ink, t, wt('three', 116) - 0.2, T1);
}

window.render = async t => {
  const sh = SHOTS.find(s => t >= s.t0 && t < s.t1) || SHOTS[SHOTS.length - 1];
  const lt = t - sh.t0, d = sh.t1 - sh.t0;
  if (sh.kind === 'vid') {
    const im = await loadFrame(Math.round(t * 30)) || await loadFrame(Math.round(t * 30) - 1);
    ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H);
    if (im) { const punch = 1 + 0.06 * (1 - eOut(lt / 0.3)); cover(im, (1 + 0.05 * lt / d) * punch); }
    shade();
  } else if (sh.kind === 'img') {
    ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H);
    const punch = 1 + 0.05 * (1 - eOut(lt / 0.3)); ctx.save(); ctx.translate(540, 960); ctx.scale(punch, punch); ctx.translate(-540, -960); imgShot(sh.arg, lt, d, t); ctx.restore();
  } else if (sh.kind === 'pan') {
    pan(sh.arg, lt, d);
  } else {
    background(t);
    const tin_ = eOut(lt / 0.35); ctx.save(); ctx.globalAlpha = sh.t0 === 0 ? 1 : tin_; ctx.translate(0, (1 - tin_) * 40);
    if (sh.kind === 'anim') scene(sh.arg, lt, d, t); else custom(sh.kind, lt, d, t, sh);
    ctx.restore();
  }
  overlays(t, sh);
  // quick white flash on cuts
  if (lt < 0.1 && sh.t0 > 0) { ctx.fillStyle = `rgba(255,255,255,${0.35 * (1 - lt / 0.1)})`; ctx.fillRect(0, 0, W, H); }
  const total = SHOTS[SHOTS.length - 1].t1, end = sh.kind === 'anim' && sh.arg === 14;
  if (!end) { ctx.fillStyle = 'rgba(255,255,255,0.25)'; rr(90, 1860, 900, 10, 5); ctx.fill(); ctx.fillStyle = C.orange; rr(90, 1860, 900 * clamp(t / total), 10, 5); ctx.fill(); }
  if (!end) watermark(t, ['vid', 'img', 'pan'].includes(sh.kind));
  captions(t);
};

/* ---------- watermark (social handles) ---------- */
function wmIcon(k, x, y, s, col) {
  ctx.save(); ctx.translate(x, y); ctx.fillStyle = col; ctx.strokeStyle = col; const r = s / 2;
  if (k === 'yt') { ctx.lineWidth = s * 0.1; rr(-r, -r * 0.7, s, s * 1.0, s * 0.25); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(-r * 0.25, -r * 0.35); ctx.lineTo(r * 0.38, 0); ctx.lineTo(-r * 0.25, r * 0.35); ctx.fill(); }
  if (k === 'fb') { ctx.font = `700 ${s * 1.1}px Inter`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('f', 0, s * 0.05); }
  if (k === 'ig') { ctx.lineWidth = s * 0.1; rr(-r, -r, s, s, s * 0.3); ctx.stroke(); ctx.beginPath(); ctx.arc(0, 0, r * 0.45, 0, 7); ctx.stroke(); ctx.beginPath(); ctx.arc(r * 0.55, -r * 0.55, s * 0.06, 0, 7); ctx.fill(); }
  if (k === 'tt') { ctx.lineWidth = s * 0.11; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(r * 0.1, -r * 0.7); ctx.lineTo(r * 0.1, r * 0.35); ctx.stroke(); ctx.beginPath(); ctx.arc(-r * 0.2, r * 0.38, r * 0.3, 0, 7); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(r * 0.1, -r * 0.7); ctx.quadraticCurveTo(r * 0.25, -r * 0.25, r * 0.65, -r * 0.25); ctx.stroke(); }
  ctx.restore();
}
function watermark(t, onFootage) {
  const items = [['yt', 'Coffeezone71'], ['fb', 'Coffeezone'], ['ig', 'barista.sunil'], ['tt', 'barista.sunil']];
  const col = onFootage ? 'rgba(255,255,255,0.45)' : 'rgba(110,90,70,0.32)';
  ctx.save(); ctx.font = '700 30px Inter';
  const ws = items.map(([k, s]) => 40 + 12 + ctx.measureText(s).width); const gap = 34; const tot = ws.reduce((a, b) => a + b, 0) + gap * 3;
  let x = 540 - tot / 2; const y = 1440;
  items.forEach(([k, s], i) => { wmIcon(k, x + 18, y, 34, col); ctx.fillStyle = col; ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; ctx.fillText(s, x + 46, y + 1); x += ws[i] + gap; });
  ctx.restore();
}

/* ---------- captions: Barista Truth style, word timing from syllable peaks ---------- */
const CAP = { font: 58, lh: 78, maxW: 860, card: 'rgba(239,228,211,0.94)', border: '#C9B89D', ink: '#3A2619', green: '#5F8A4E', cream: '#F7EFE3' };
function captions(t) {
  const i = LINES.findIndex(l => t >= l.start && t < l.end); if (i < 0) return; const L = LINES[i];
  if (i === LINES.length - 1 && t > L.speakEnd + 0.4) return;
  const words = L.text.split(' ');
  const wStart = L.ws || words.map((w, j) => L.start + wordTime(L, j));
  ctx.save(); ctx.font = `600 ${CAP.font}px Lora`; const SP = ctx.measureText(' ').width + 6;
  const rows = []; let row = [], rw = 0;
  words.forEach((w, j) => { const ww = ctx.measureText(w).width; if (row.length && rw + SP + ww > CAP.maxW) { rows.push({ row, rw }); row = []; rw = 0; } rw += (row.length ? SP : 0) + ww; row.push({ w, j, ww }); });
  rows.push({ row, rw });
  const bw = Math.max(...rows.map(r => r.rw)) + 90, bh = rows.length * CAP.lh + 56; const cy = 1650; const top = cy - bh / 2;
  const ap = eOut((t - L.start) / 0.22); ctx.globalAlpha = ap; ctx.translate(0, (1 - ap) * 24);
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
