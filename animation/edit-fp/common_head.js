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
  if (ar <= 0.82 && name !== 'labeled') { cover(im, 1.04 + 0.07 * lt / d); shade(); return true; }
  cover(im, 1.3, 40);
  ctx.fillStyle = 'rgba(30,18,10,0.25)'; ctx.fillRect(0, 0, W, H);
  const w = ar >= 1.2 ? 960 : ar < 0.82 ? 640 : 820, h = w / ar;
  const k = eBack(P(lt, 0, 0.5)); ctx.save(); ctx.translate(540, 840); ctx.rotate(-0.02); ctx.scale(k, k);
  photo(im, 0, 0, w, h, 1 + 0.06 * lt / d, 1); ctx.restore(); return true;
}
function pan(side, lt, d) {
  const im = IMG.gradient; const s = H / im.height * 1.05, iw = im.width * s;
  const x0 = side === 'dark' ? W - iw + 60 : -60, x1 = side === 'dark' ? W - iw : 0;
  ctx.drawImage(im, lerp(x0, x1, eIO(lt / d)), (H - im.height * s) / 2, iw, im.height * s); shade();
}

