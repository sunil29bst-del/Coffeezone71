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

/* ================= Arabica vs Robusta ================= */
const ARA = '#4E8A5B', ROB = '#8B3A1E', ARA_B = '#9A6A3E', ROB_B = '#5E3A22';
const _pf = paintFlag;
paintFlag = function (o, c, w, h) {
  if (c === 'it') { ['#009246', '#fff', '#CE2B37'].forEach((col, i) => { o.fillStyle = col; o.fillRect(i * w / 3, 0, w / 3 + 1, h); }); return; }
  if (c === 'ug') { ['#000', '#FCDC04', '#D90000', '#000', '#FCDC04', '#D90000'].forEach((col, i) => { o.fillStyle = col; o.fillRect(0, i * h / 6, w, h / 6 + 1); });
    o.fillStyle = '#fff'; o.beginPath(); o.arc(w / 2, h / 2, h * 0.22, 0, 7); o.fill();
    o.fillStyle = '#9CA69C'; o.beginPath(); o.ellipse(w / 2 + h * 0.02, h / 2 + h * 0.04, h * 0.08, h * 0.11, 0.3, 0, 7); o.fill(); o.fillStyle = '#000'; o.beginPath(); o.arc(w / 2 - h * 0.04, h / 2 - h * 0.1, h * 0.04, 0, 7); o.fill();
    o.fillStyle = '#D90000'; o.beginPath(); o.arc(w / 2 - h * 0.06, h / 2 - h * 0.15, h * 0.025, 0, 7); o.fill(); return; }
  _pf(o, c, w, h);
};

/* ---------- props ---------- */
function cherry(x, y, r, ripe) { // ripe 0 green .. 1 red
  const g = [120, 170, 70], rd = [200, 30, 40], c = g.map((v, i) => Math.round(lerp(v, rd[i], clamp(ripe))));
  ctx.fillStyle = `rgb(${c})`; ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.fill();
  ctx.fillStyle = 'rgba(255,255,255,0.45)'; ctx.beginPath(); ctx.arc(x - r * 0.35, y - r * 0.35, r * 0.28, 0, 7); ctx.fill();
}
function leaf(x, y, l, a, col = '#3F7A3A', spots = 0) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(a); ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(0, 0); ctx.quadraticCurveTo(l * 0.5, -l * 0.32, l, 0); ctx.quadraticCurveTo(l * 0.5, l * 0.32, 0, 0); ctx.fill();
  ctx.strokeStyle = 'rgba(255,255,255,0.35)'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(4, 0); ctx.lineTo(l * 0.92, 0); ctx.stroke();
  for (let i = 0; i < spots; i++) { ctx.fillStyle = '#D98A1E'; ctx.beginPath(); ctx.arc(l * (0.25 + rnd(i + x) * 0.6), (rnd(i + y) - 0.5) * l * 0.25, 7 + rnd(i) * 6, 0, 7); ctx.fill(); }
  ctx.restore();
}
// coffee branch: n cherry clusters
function branch(x, y, s, ripe = 1, t = 0, o = {}) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(Math.sin(t * 1.3) * 0.03);
  ctx.strokeStyle = '#6B4A2E'; ctx.lineWidth = 14; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(-280, 40); ctx.quadraticCurveTo(0, -30, 280, 20); ctx.stroke();
  const leafCol = o.leaf || '#3F7A3A';
  for (let i = 0; i < 5; i++) { const bx = -220 + i * 110, by = 30 - Math.sin((i + 0.5) / 5 * Math.PI) * 40;
    leaf(bx, by, 150, -1.1 - rnd(i) * 0.3, leafCol, o.spots || 0); leaf(bx + 20, by, 150, 1.0 + rnd(i + 4) * 0.3, leafCol, o.spots || 0);
    if (i < (o.n ?? 5)) for (let k = 0; k < (o.many ? 7 : 4); k++) cherry(bx + 20 + (rnd(i * 9 + k) - 0.5) * 60, by + 22 + (rnd(i * 7 + k) - 0.2) * 40, o.small ? 15 : 22, ripe); }
  ctx.restore();
}
function bean2(x, y, s, type, crease = 1, rot = 0) { // type 'a' oval / 'r' round
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s);
  const rx = type === 'a' ? 250 : 205, ry = type === 'a' ? 165 : 185, col = type === 'a' ? ARA_B : ROB_B;
  ctx.fillStyle = 'rgba(60,35,20,0.18)'; ctx.beginPath(); ctx.ellipse(12, 22, rx, ry, 0, 0, 7); ctx.fill();
  ctx.fillStyle = col; ctx.beginPath(); ctx.ellipse(0, 0, rx, ry, 0, 0, 7); ctx.fill();
  const g = ctx.createRadialGradient(-rx * 0.35, -ry * 0.4, 10, 0, 0, rx * 1.1); g.addColorStop(0, 'rgba(255,255,255,0.28)'); g.addColorStop(1, 'rgba(0,0,0,0.2)'); ctx.fillStyle = g; ctx.beginPath(); ctx.ellipse(0, 0, rx, ry, 0, 0, 7); ctx.fill();
  if (crease > 0) { ctx.strokeStyle = 'rgba(30,15,8,0.75)'; ctx.lineWidth = 18; ctx.lineCap = 'round'; ctx.beginPath();
    const N = 40, n = Math.round(N * clamp(crease));
    for (let i = 0; i <= n; i++) { const u = i / N, px = lerp(-rx * 0.82, rx * 0.82, u);
      const py = type === 'a' ? Math.sin(u * Math.PI * 2) * ry * 0.28 : 0; i ? ctx.lineTo(px, py) : ctx.moveTo(px, py); } ctx.stroke(); }
  ctx.restore();
}
function sun(x, y, r, t) { ctx.save(); ctx.translate(x, y); ctx.rotate(t * 0.3); ctx.fillStyle = '#F6B93B'; for (let i = 0; i < 12; i++) { ctx.rotate(Math.PI / 6); ctx.beginPath(); ctx.moveTo(r * 1.15, -12); ctx.lineTo(r * 1.5, 0); ctx.lineTo(r * 1.15, 12); ctx.fill(); }
  ctx.beginPath(); ctx.arc(0, 0, r, 0, 7); ctx.fill(); ctx.restore(); }
function cloud(x, y, s, a = 0.9) { ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.fillStyle = `rgba(255,255,255,${a})`; [[0, 0, 60], [55, -20, 50], [100, 5, 45], [-50, 10, 40]].forEach(([cx, cy, r]) => { ctx.beginPath(); ctx.arc(cx, cy, r, 0, 7); ctx.fill(); }); ctx.restore(); }
function mountains(y, h, t, snow = true) {
  const pk = [[60, 0.55], [330, 1], [640, 0.75], [930, 0.9], [1180, 0.6]];
  pk.forEach(([px, k], i) => { const ph = h * k; ctx.fillStyle = i % 2 ? '#6F8F6A' : '#5B7B58'; ctx.beginPath(); ctx.moveTo(px - 330, y); ctx.lineTo(px, y - ph); ctx.lineTo(px + 330, y); ctx.fill();
    if (snow) { ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.moveTo(px - 60, y - ph + 60 * 1.1); ctx.lineTo(px, y - ph); ctx.lineTo(px + 60, y - ph + 66); ctx.lineTo(px + 20, y - ph + 50); ctx.lineTo(px - 10, y - ph + 70); ctx.fill(); } });
  ctx.fillStyle = '#4E6B4B'; ctx.fillRect(0, y, W, 20);
}
function bug(x, y, s, t) { ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(Math.sin(t * 8) * 0.1);
  ctx.strokeStyle = '#2B1B14'; ctx.lineWidth = 7; for (let i = -1; i <= 1; i++) { ctx.beginPath(); ctx.moveTo(-10, i * 22); ctx.lineTo(-55, i * 30 + Math.sin(t * 12 + i) * 6); ctx.moveTo(10, i * 22); ctx.lineTo(55, i * 30 - Math.sin(t * 12 + i) * 6); ctx.stroke(); }
  ctx.fillStyle = '#3A6B2A'; ctx.beginPath(); ctx.ellipse(0, 10, 34, 46, 0, 0, 7); ctx.fill(); ctx.fillStyle = '#2B1B14'; ctx.beginPath(); ctx.arc(0, -42, 20, 0, 7); ctx.fill();
  ctx.beginPath(); ctx.moveTo(-8, -58); ctx.lineTo(-22, -84); ctx.moveTo(8, -58); ctx.lineTo(22, -84); ctx.stroke(); ctx.restore(); }
function shield(x, y, s, col = ROB) { ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.fillStyle = 'rgba(0,0,0,0.15)'; ctx.save(); ctx.translate(8, 10); shp(); ctx.fill(); ctx.restore(); ctx.fillStyle = col; shp(); ctx.fill(); ctx.strokeStyle = '#fff'; ctx.lineWidth = 12; shp(); ctx.stroke(); ctx.restore();
  function shp() { ctx.beginPath(); ctx.moveTo(0, -150); ctx.quadraticCurveTo(80, -110, 130, -120); ctx.quadraticCurveTo(140, 60, 0, 160); ctx.quadraticCurveTo(-140, 60, -130, -120); ctx.quadraticCurveTo(-80, -110, 0, -150); ctx.closePath(); } }
function basket(x, y, s, n, ripe = 1) { ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  for (let i = 0; i < n; i++) { const r = Math.floor(Math.sqrt(i)), cx = (rnd(i + 3) - 0.5) * 220 * Math.min(1, 0.3 + i / 40), cy = -20 - (i / Math.max(1, n)) * 120 * (n / 40); cherry(cx, cy, 20, ripe); }
  ctx.fillStyle = '#B07A45'; ctx.beginPath(); ctx.moveTo(-170, -20); ctx.lineTo(170, -20); ctx.lineTo(130, 110); ctx.lineTo(-130, 110); ctx.closePath(); ctx.fill();
  ctx.strokeStyle = '#8A5A2E'; ctx.lineWidth = 8; for (let i = 0; i < 4; i++) { ctx.beginPath(); ctx.moveTo(-160 + i * 6, 10 + i * 28); ctx.lineTo(160 - i * 6, 10 + i * 28); ctx.stroke(); } ctx.restore(); }
function bars(x, y, items, p) { // items [{label, v (0..1), txt, col}]
  items.forEach((it, i) => { const bx = x + (i - (items.length - 1) / 2) * 300, h = 520 * it.v * eOut(clamp(p * 1.3 - i * 0.3));
    ctx.fillStyle = 'rgba(60,35,20,0.12)'; rr(bx - 100 + 6, y - h + 8, 200, h, 24); ctx.fill(); ctx.fillStyle = it.col; rr(bx - 100, y - h, 200, h, 24); ctx.fill();
    if (h > 60) text(it.txt, bx, y - h - 50, 56, it.col, 800); text(it.label, bx, y + 60, 52, C.ink, 800); });
}
function espresso(x, y, s, t, crema = 1) { ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.ellipse(0, 150, 230, 40, 0, 0, 7); ctx.fill(); ctx.fillStyle = '#E8DFD3'; ctx.beginPath(); ctx.ellipse(0, 150, 150, 22, 0, 0, 7); ctx.fill();
  ctx.strokeStyle = '#fff'; ctx.lineWidth = 26; ctx.beginPath(); ctx.arc(150, 30, 50, -1.3, 1.3); ctx.stroke();
  ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.moveTo(-150, -60); ctx.lineTo(150, -60); ctx.quadraticCurveTo(140, 140, 0, 140); ctx.quadraticCurveTo(-140, 140, -150, -60); ctx.fill();
  ctx.fillStyle = '#3B2116'; ctx.beginPath(); ctx.ellipse(0, -60, 150, 30, 0, 0, 7); ctx.fill();
  if (crema > 0) { const g = ctx.createRadialGradient(0, -60, 10, 0, -60, 150); g.addColorStop(0, '#E2A86A'); g.addColorStop(0.7, '#B8733E'); g.addColorStop(1, '#7A4524'); ctx.globalAlpha *= crema; ctx.fillStyle = g; ctx.beginPath(); ctx.ellipse(0, -60, 142 * crema, 26 * crema, 0, 0, 7); ctx.fill(); ctx.globalAlpha = 1; }
  for (let i = 0; i < 3; i++) { ctx.strokeStyle = 'rgba(255,255,255,0.6)'; ctx.lineWidth = 9; ctx.lineCap = 'round'; ctx.beginPath(); const sx = -50 + i * 50; ctx.moveTo(sx, -110);
    for (let k = 1; k < 10; k++) ctx.lineTo(sx + Math.sin(t * 3 + k * 0.7 + i) * 14, -110 - k * 16); ctx.stroke(); }
  ctx.restore(); }
function africa(x, y, s, hl) { // rough outline + highlight band (central/west)
  const pts = [[-0.62, -0.62], [-0.3, -0.78], [0.05, -0.72], [0.22, -0.55], [0.42, -0.5], [0.62, -0.18], [0.8, -0.12], [0.55, 0.12], [0.45, 0.42], [0.25, 0.7], [0.08, 0.92], [-0.08, 0.86], [-0.18, 0.5], [-0.2, 0.2], [-0.3, 0.02], [-0.55, -0.02], [-0.78, -0.2], [-0.8, -0.42]];
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  const path = () => { ctx.beginPath(); pts.forEach(([px, py], i) => i ? ctx.lineTo(px * 400, py * 400) : ctx.moveTo(px * 400, py * 400)); ctx.closePath(); };
  ctx.fillStyle = 'rgba(60,35,20,0.15)'; ctx.save(); ctx.translate(10, 14); path(); ctx.fill(); ctx.restore();
  ctx.fillStyle = '#E3C9A4'; path(); ctx.fill();
  if (hl > 0) { ctx.save(); path(); ctx.clip(); ctx.globalAlpha = clamp(hl); ctx.fillStyle = ROB; ctx.beginPath(); ctx.ellipse(-80, 0, 300, 120, 0.15, 0, 7); ctx.fill(); ctx.restore(); }
  ctx.strokeStyle = '#B79A72'; ctx.lineWidth = 8; path(); ctx.stroke(); ctx.restore();
}
function altMeter(x, y0, y1, lo, hi, p, col) { // vertical altitude band
  ctx.save(); ctx.fillStyle = 'rgba(255,255,255,0.9)'; rr(x - 22, y1 - 10, 44, y0 - y1 + 20, 22); ctx.fill();
  ctx.fillStyle = col; const yy = lerp(y0, y1, eOut(clamp(p))); rr(x - 14, yy, 28, y0 - yy, 14); ctx.fill();
  ctx.restore(); text(hi, x - 40, y1, 46, C.ink, 800, 'right', '#fff', 10); text(lo, x - 40, y0, 46, C.ink, 800, 'right', '#fff', 10);
}
function teamCard(x, y, s, name, col, beanType, t, on) { ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  ctx.fillStyle = 'rgba(60,35,20,0.15)'; rr(-210 + 8, -300 + 12, 420, 600, 40); ctx.fill(); ctx.fillStyle = col; rr(-210, -300, 420, 600, 40); ctx.fill();
  ctx.strokeStyle = 'rgba(255,255,255,0.7)'; ctx.lineWidth = 10; rr(-190, -280, 380, 560, 30); ctx.stroke();
  text('TEAM', 0, -200, 52, 'rgba(255,255,255,0.85)', 800); text(name, 0, -130, 70, '#fff', 800);
  bean2(0, 70, 0.62, beanType, 1, -0.3 + Math.sin(t * 2) * 0.05); ctx.restore(); }

/* ---------- scenes ---------- */
function custom(kind, lt, d, t, sh) {
  const T0 = sh.t0, T1 = sh.t1;
  switch (kind) {
    case 'hero': {
      const a = eBack(P(lt, 0.05, 0.5)), b = eBack(P(lt, 0.35, 0.5));
      bean2(300, 800, 0.85 * a, 'a', 1, -0.35 + Math.sin(t * 2) * 0.04); bean2(790, 820, 0.85 * b, 'r', 1, 0.3 - Math.sin(t * 2) * 0.04);
      popText('ARABICA', 300, 1110, 92, ARA, t, T0 + 0.05, 999); popText('ROBUSTA', 790, 1110, 92, ROB, t, wt('robusta') - 0.15, 999);
      const v = eBack(P(lt, 0.6, 0.4)); ctx.save(); ctx.translate(545, 800); ctx.scale(v, v); ctx.rotate(Math.sin(t * 5) * 0.05); ctx.fillStyle = C.gold; ctx.beginPath(); for (let j = 0; j < 24; j++) { const r = j % 2 ? 95 : 125, an = j / 24 * Math.PI * 2; ctx.lineTo(Math.cos(an) * r, Math.sin(an) * r); } ctx.fill(); text('VS', 0, 4, 90, C.ink); ctx.restore();
      break; }
    case 'world': {
      const k = eBack(P(lt, 0, 0.45)); ctx.save(); ctx.translate(540, 900); ctx.scale(k, k); mug(0, 0, 1.25, 0); ctx.restore();
      popPill('EVERY CUP OF COFFEE', 540, 330, 56, C.ink, '#fff', t, T0 + 0.05, 999);
      const tp = wt('two') - 0.2; if (t > tp) { const a = eBack(P(t, tp, 0.45));
        ctx.save(); ctx.translate(210, 640); ctx.scale(a * 0.55, a * 0.55); ctx.rotate(-0.4); branch(0, 0, 1, 1, t, { n: 3 }); ctx.restore();
        ctx.save(); ctx.translate(870, 640); ctx.scale(a * 0.55, a * 0.55); ctx.rotate(0.4); branch(0, 0, 1, 0.85, t + 1, { n: 3, many: true, small: true, leaf: '#2F6A34' }); ctx.restore();
        popPill('JUST 2 PLANTS', 540, 1250, 64, C.orange, '#fff', t, tp, 999); }
      break; }
    case 'diff': {
      const sep = eOut(P(lt, 0.1, 0.8)); bean2(540 - 230 * sep, 820, 0.7, 'a', 1, -0.3); bean2(540 + 230 * sep, 820, 0.7, 'r', 1, 0.3);
      const a = eBack(P(lt, 0.6, 0.4)); ctx.save(); ctx.translate(540, 820); ctx.scale(a, a); ctx.fillStyle = C.ink; ctx.beginPath(); ctx.arc(0, 0, 70, 0, 7); ctx.fill(); text('≠', 0, 4, 100, C.gold); ctx.restore();
      popText('MORE DIFFERENT', 540, 1150, 88, C.ink, t, wt('different') - 0.2, 999); popText('THAN YOU THINK', 540, 1260, 64, C.orange, t, wt('think') - 0.2, 999);
      break; }
    case 'meetA': case 'meetR': {
      const A = kind === 'meetA', col = A ? ARA : ROB; const k = eBack(P(lt, 0, 0.5));
      ctx.save(); ctx.translate(540, 760); ctx.scale(k, k); ctx.fillStyle = col; ctx.globalAlpha = 0.12; ctx.beginPath(); ctx.arc(0, 0, 380, 0, 7); ctx.fill(); ctx.globalAlpha = 1;
      branch(0, -40, 1.25, A ? 1 : 0.85, t, A ? {} : { many: true, small: true, leaf: '#2F6A34' }); ctx.restore();
      nameBanner(A ? 'ARABICA' : 'ROBUSTA', t, wt(A ? 'arabica' : 'robusta', T0) - 0.15, 1200, col);
      popPill(A ? "LET'S START WITH" : 'NOW, MEET', 540, 330, 54, C.ink, '#fff', t, T0 + 0.05, 999);
      break; }
    case 'ethiopia': {
      const k = eBack(P(lt, 0, 0.45)); ctx.save(); ctx.translate(560, 780); ctx.scale(k, k); flag('et', 0, 0, 580, t); ctx.restore();
      popPill('BORN IN THE FORESTS OF', 540, 330, 50, ARA, '#fff', t, T0 + 0.05, 999);
      nameBanner('ETHIOPIA', t, wt('ethiopia') - 0.2, 1190, '#078930');
      break; }
    case 'pie60': {
      const p = eOut(P(lt, 0.8, 1.2)), cx = 540, cy = 800, r = 330;
      ctx.fillStyle = 'rgba(60,35,20,0.12)'; ctx.beginPath(); ctx.arc(cx + 8, cy + 12, r, 0, 7); ctx.fill();
      ctx.fillStyle = ROB; ctx.beginPath(); ctx.arc(cx, cy, r, 0, 7); ctx.fill();
      ctx.fillStyle = ARA; ctx.beginPath(); ctx.moveTo(cx, cy); ctx.arc(cx, cy, r, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * 0.6 * p); ctx.closePath(); ctx.fill();
      ctx.strokeStyle = C.bg; ctx.lineWidth = 10; ctx.beginPath(); ctx.arc(cx, cy, r, 0, 7); ctx.stroke();
      ctx.fillStyle = C.bg; ctx.beginPath(); ctx.arc(cx, cy, 150, 0, 7); ctx.fill();
      text(Math.round(60 * p) + '%', cx, cy - 12, 110, ARA, 800); text('ARABICA', cx, cy + 62, 40, C.ink, 800);
      popPill("OF THE WORLD'S COFFEE", 540, 1240, 54, C.ink, '#fff', t, wt('world', T0) - 0.25, 999);
      popPill('ABOUT', 540, 330, 54, ARA, '#fff', t, T0 + 0.05, 999);
      break; }
    case 'mountain': {
      const k = eOut(P(lt, 0, 0.6)); ctx.save(); ctx.translate(0, (1 - k) * 300); mountains(1260, 640, t); ctx.restore();
      cloud(240 + Math.sin(t * 0.5) * 40, 600, 1.2, 0.8); cloud(780 - Math.sin(t * 0.4) * 40, 720, 1, 0.7);
      ctx.save(); ctx.translate(330, 650); const bk = eBack(P(lt, 0.4, 0.5)); ctx.scale(bk * 0.35, bk * 0.35); branch(0, 0, 1, 1, t); ctx.restore();
      const tm = wt('1000') - 0.2; if (t > tm) altMeter(960, 1180, 560, '1,000 m', '2,000 m', P(t, tm, 1.2), ARA);
      popPill('ARABICA LOVES THE MOUNTAINS', 540, 330, 48, ARA, '#fff', t, T0 + 0.05, 999);
      break; }
    case 'slow': {
      cloud(260 + Math.sin(t * 0.6) * 30, 560, 1.4, 0.85); cloud(800 - Math.sin(t * 0.5) * 30, 520, 1.1, 0.75);
      popPill('COOL AIR', 540, 330, 60, '#3A86B8', '#fff', t, wt('cool') - 0.2, 999);
      const rp = P(t, wt('cherries') - 0.2, 2.6); ctx.save(); ctx.translate(540, 880); ctx.scale(0.85, 0.85); branch(0, 0, 1, rp, t); ctx.restore();
      popPill('RIPEN SLOWLY', 540, 1230, 62, '#C8323A', '#fff', t, wt('ripen') - 0.2, 999);
      const ts = wt('slowly') - 0.2; if (t > ts) { const a = eBack(P(t, ts, 0.4)); ctx.save(); ctx.translate(880, 1080); ctx.scale(a, a); timerDial(0, 0, 90, P(t, ts, 3), '🐢'); ctx.restore(); }
      break; }
    case 'sugar': {
      const k = eBack(P(lt, 0, 0.45)); ctx.save(); ctx.translate(540, 800); ctx.scale(k, k); cherry(0, 0, 220, 1); ctx.fillStyle = '#3F7A3A'; leaf(0, -210, 160, -0.9); ctx.restore();
      const ts = wt('sugar') - 0.2; for (let i = 0; i < 6; i++) { const a = eBack(P(t, ts + i * 0.08, 0.4)); if (a <= 0) continue; const an = i / 6 * Math.PI * 2 + t * 0.6;
        ctx.save(); ctx.translate(540 + Math.cos(an) * 330, 800 + Math.sin(an) * 300); ctx.rotate(an); ctx.scale(a, a); ctx.fillStyle = '#fff'; rr(-36, -36, 72, 72, 10); ctx.fill(); ctx.strokeStyle = '#E8DFD3'; ctx.lineWidth = 4; ctx.stroke(); ctx.restore(); }
      popPill('SUGAR', 330, 330, 62, C.orange, '#fff', t, ts, 999); popPill('FLAVOUR', 740, 330, 62, C.teal, '#fff', t, wt('flavour') - 0.2, 999);
      popPill('SLOW RIPENING =', 540, 1230, 56, C.ink, '#fff', t, T0 + 0.05, 999);
      break; }
    case 'notes': {
      popPill('SWEET', 330, 330, 64, C.orange, '#fff', t, wt('sweet') - 0.15, 999); popPill('BRIGHT', 740, 330, 64, C.gold, C.ink, t, wt('bright') - 0.15, 999);
      const items = [['fruit', '🍓', 'FRUIT'], ['flowers', '🌸', 'FLOWERS'], ['chocolate', '🍫', 'CHOCOLATE'], ['caramel', '🍯', 'CARAMEL']];
      items.forEach(([w, e, lab], i) => { const tw = wt(w, 26) - 0.15; if (t < tw) return; const a = eBack(P(t, tw, 0.4)); const x = i % 2 ? 760 : 320, y = i < 2 ? 700 : 1080;
        ctx.save(); ctx.translate(x, y); ctx.scale(a, a); card(0, 0, 360, 320, 36); ctx.font = '150px sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(e, 0, -30 + Math.sin(t * 3 + i) * 6); text(lab, 0, 110, 44, ARA, 800); ctx.restore(); });
      break; }
    case 'fragile': {
      const k = eBack(P(lt, 0, 0.45)); ctx.save(); ctx.translate(540, 720); ctx.scale(k * 0.95, k * 0.95); branch(0, 0, 1, 1, t, { spots: P(t, wt('sick') - 0.2, 0.5) > 0 ? 3 : 0, n: P(t, wt('smaller') - 0.2, 0.1) > 0 ? 2 : 5 }); ctx.restore();
      stamp('FRAGILE', 540, 1130, 80, '#D62E2E', t, wt('fragile') - 0.2, -0.08);
      const th = wt('heat') - 0.2; if (t > th) { const a = eBack(P(t, th, 0.4)); ctx.save(); ctx.translate(150, 760); ctx.scale(a * 0.55, a * 0.55); thermo(0, 0, 1, 0.92); ctx.restore(); }
      popPill('HATES HEAT', 300, 330, 50, '#D62E2E', '#fff', t, th, 999); popPill('GETS SICK', 760, 330, 50, '#D98A1E', '#fff', t, wt('sick') - 0.2, 999);
      popPill('SMALLER HARVEST', 540, 450, 50, C.ink, '#fff', t, wt('smaller') - 0.2, 999);
      break; }
    case 'canephora': {
      const k = eBack(P(lt, 0, 0.45)); ctx.save(); ctx.translate(540, 360); ctx.scale(k, k); card(0, 0, 820, 160, 30); ctx.font = 'italic 600 66px Lora'; ctx.fillStyle = ROB; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('Coffea canephora', 0, 6); ctx.restore();
      popText('REAL NAME', 540, 230, 46, C.ink, t, T0 + 0.05, 999);
      const ta = wt('central') - 0.3; if (t > ta) { const a = eBack(P(t, ta, 0.5)); ctx.save(); ctx.translate(540, 860); ctx.scale(a, a); africa(0, 0, 0.95, P(t, ta + 0.3, 0.6)); ctx.restore();
        popPill('CENTRAL & WEST AFRICA', 540, 1260, 54, ROB, '#fff', t, ta + 0.2, 999); }
      break; }
    case 'robust': {
      const k = eBack(P(lt, 0, 0.5)); ctx.save(); ctx.translate(540, 780); ctx.scale(k, k); ctx.rotate(Math.sin(t * 4) * 0.03); shield(0, 0, 1.6); bean2(0, -20, 0.5, 'r', 1, 0.3); ctx.restore();
      popText('THE NAME SAYS IT ALL', 540, 330, 64, C.ink, t, T0 + 0.05, 999);
      stamp('ROBUST', 540, 1180, 110, ROB, t, wt('robust', 45) - 0.15, -0.08);
      break; }
    case 'lowland': {
      sun(830, 540, 100, t); ctx.fillStyle = 'rgba(246,185,59,0.12)'; ctx.fillRect(0, 0, W, H);
      ctx.fillStyle = '#7D9B5A'; ctx.beginPath(); ctx.moveTo(0, 1200); ctx.quadraticCurveTo(270, 1080, 540, 1170); ctx.quadraticCurveTo(810, 1250, 1080, 1130); ctx.lineTo(1080, 1300); ctx.lineTo(0, 1300); ctx.fill();
      ctx.fillStyle = '#5DA0C9'; ctx.fillRect(0, 1260, W, 40);
      ctx.save(); ctx.translate(380, 930); const bk = eBack(P(lt, 0.3, 0.5)); ctx.scale(bk * 0.5, bk * 0.5); branch(0, 0, 1, 0.85, t, { many: true, small: true, leaf: '#2F6A34' }); ctx.restore();
      popPill('HOT', 260, 330, 64, '#D62E2E', '#fff', t, wt('hot') - 0.15, 999); popPill('LOW', 520, 330, 64, ROB, '#fff', t, wt('low') - 0.15, 999);
      const ts = wt('sea') - 0.2; if (t > ts) altMeter(960, 1240, 720, 'SEA LEVEL', '800 m', P(t, ts, 1.4), ROB);
      break; }
    case 'strong': {
      const k = eBack(P(lt, 0, 0.45)); ctx.save(); ctx.translate(320, 760); ctx.scale(k * 0.85, k * 0.85); shield(0, 0, 1.2); ctx.restore(); tick(320, 760, 130, P(t, wt('fights') + 0.2, 0.4));
      for (let i = 0; i < 3; i++) { const fl = P(t, wt('disease') - 0.1, 0.8); bug(320 + Math.cos(i * 2.1 + t) * (250 + fl * 300), 760 + Math.sin(i * 2.1 + t) * (220 + fl * 300), 0.7, t + i); }
      const th = wt('bigger') - 0.2; if (t > th) { const a = eBack(P(t, th, 0.45)); ctx.save(); ctx.translate(780, 1000); ctx.scale(a, a); basket(0, 0, 0.9, 40, 0.9); ctx.restore(); }
      popPill('FIGHTS DISEASE', 540, 330, 56, ROB, '#fff', t, wt('fights') - 0.15, 999); popPill('BIGGER HARVEST', 540, 450, 56, C.orange, '#fff', t, th, 999);
      break; }
    case 'vietnam': {
      const k = eBack(P(lt, 0, 0.45)); ctx.save(); ctx.translate(560, 760); ctx.scale(k, k); flag('vn', 0, 0, 580, t); ctx.restore();
      nameBanner('VIETNAM', t, wt('vietnam') - 0.2, 1130, '#DA251D');
      popPill('#1 ROBUSTA PRODUCER', 540, 330, 56, C.ink, '#fff', t, wt('biggest') - 0.2, 999);
      break; }
    case 'producers': {
      [['br', 'brazil', 'BRAZIL', 760], ['id', 'indonesia', 'INDONESIA', 990], ['ug', 'uganda', 'UGANDA', 1220]].forEach(([c, w, lab, y], i) => {
        const tw = wt(w, 57) - 0.25; if (t < tw) return; const a = eBack(P(t, tw, 0.4)); const x = [280, 800, 280][i] ; const yy = [620, 860, 1100][i];
        ctx.save(); ctx.translate(i === 1 ? 760 : 330, yy); ctx.scale(a, a); flag(c, 0, 0, 330, t + i, 1, false); ctx.restore();
        popText(lab, i === 1 ? 380 : 760, yy, 72, C.ink, t, tw, 999); });
      popPill('FOLLOWED BY', 540, 330, 56, ROB, '#fff', t, T0 + 0.05, 999);
      break; }
    case 'weapon': {
      const k = eBack(P(lt, 0, 0.45)); ctx.save(); ctx.translate(540, 800); ctx.scale(k, k); ctx.rotate(Math.sin(t * 6) * 0.04);
      ctx.fillStyle = C.gold; ctx.beginPath(); for (let j = 0; j < 28; j++) { const r = j % 2 ? 260 : 320, an = j / 28 * Math.PI * 2 + t * 0.3; ctx.lineTo(Math.cos(an) * r, Math.sin(an) * r); } ctx.fill();
      ctx.fillStyle = ROB; ctx.beginPath(); ctx.moveTo(30, -200); ctx.lineTo(-110, 30); ctx.lineTo(0, 30); ctx.lineTo(-40, 210); ctx.lineTo(120, -40); ctx.lineTo(10, -40); ctx.closePath(); ctx.fill(); ctx.restore();
      popText('SECRET WEAPON', 540, 1200, 96, ROB, t, wt('secret') - 0.2, 999);
      break; }
    case 'caffeine': {
      const p = P(lt, 0.2, 1.4); bars(540, 1180, [{ label: 'ARABICA', v: 0.5, txt: '1.2–1.5%', col: ARA }, { label: 'ROBUSTA', v: 0.95, txt: '2.2–2.7%', col: ROB }], p);
      popPill('CAFFEINE', 540, 330, 64, C.ink, '#fff', t, T0 + 0.05, 999);
      stamp('2×', 860, 500, 110, '#D62E2E', t, wt('double') - 0.15, 0.12);
      break; }
    case 'pesticide': {
      const k = eBack(P(lt, 0, 0.45)); ctx.save(); ctx.translate(540, 820); ctx.scale(k * 0.9, k * 0.9); branch(0, 0, 1, 0.85, t, { many: true, small: true, leaf: '#2F6A34' }); ctx.restore();
      popPill('BITTER', 540, 330, 64, ROB, '#fff', t, wt('bitter', 66) - 0.15, 999);
      const tp = wt('natural') - 0.2; popPill('NATURAL PESTICIDE', 540, 450, 56, '#3F7A3A', '#fff', t, tp, 999);
      const ti = wt('insects') - 0.2;
      for (let i = 0; i < 3; i++) { const fl = P(t, ti, 1.2); const x = 540 + Math.cos(i * 2 + 0.5) * (200 + fl * 520), y = 820 + Math.sin(i * 2 + 0.5) * (180 + fl * 520); bug(x, y, 0.75, t + i); }
      if (t > ti) stamp('BUGS STAY AWAY', 540, 1200, 56, '#D62E2E', t, ti + 0.3, -0.05);
      break; }
    case 'bitter': {
      const k = eBack(P(lt, 0, 0.45)); ctx.save(); ctx.translate(540, 900); ctx.scale(k, k); mug(0, 0, 1.15, 0, '#2A160D'); ctx.restore();
      popPill('STRONGER', 300, 330, 60, ROB, '#fff', t, wt('stronger') - 0.15, 999); popPill('MORE BITTER', 750, 330, 60, C.ink, '#fff', t, wt('bitter', 71) - 0.15, 999);
      [['earthy', 'EARTHY', 250, 560, C.coffee2], ['woody', 'WOODY', 830, 600, '#8A6A3A'], ['nutty', 'NUTTY', 540, 1220, C.orange]].forEach(([w, lab, x, y, col]) => popPill(lab, x, y, 56, col, '#fff', t, wt(w, 73) - 0.15, 999));
      break; }
    case 'beans': {
      const a = eBack(P(lt, 0.05, 0.45)), b = eBack(P(lt, 0.25, 0.45));
      bean2(300, 820, 0.75 * a, 'a', 1, -0.2); bean2(790, 820, 0.75 * b, 'r', 1, 0.2);
      // magnifier
      const mx = 540 + Math.sin(t * 1.5) * 240, my = 820; ctx.strokeStyle = C.ink; ctx.lineWidth = 22; ctx.beginPath(); ctx.arc(mx, my, 140, 0, 7); ctx.stroke(); ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(mx + 100, my + 100); ctx.lineTo(mx + 210, my + 210); ctx.stroke();
      popPill('SEE THE DIFFERENCE', 540, 330, 56, C.ink, '#fff', t, T0 + 0.05, 999);
      break; }
    case 'beanA': case 'beanR': {
      const A = kind === 'beanA'; const k = eBack(P(lt, 0, 0.45));
      bean2(540, 800, 1.45 * k, A ? 'a' : 'r', P(t, wt(A ? 'curvy' : 'straight', T0) - 0.15, 0.9), A ? -0.1 : 0.05);
      nameBanner(A ? 'ARABICA' : 'ROBUSTA', t, T0 + 0.05, 330, A ? ARA : ROB);
      popPill(A ? 'OVAL' : 'SMALLER & ROUNDER', A ? 540 : 540, 1150, 60, '#fff', C.ink, t, wt(A ? 'oval' : 'smaller', T0) - 0.15, 999);
      popPill(A ? 'CURVY LINE' : 'STRAIGHT LINE', 540, 1260, 60, A ? ARA : ROB, '#fff', t, wt(A ? 'curvy' : 'straight', T0) - 0.15, 999);
      break; }
    case 'fun': {
      const k = eBack(P(lt, 0, 0.35)); ctx.save(); ctx.translate(540, 820); ctx.rotate(Math.sin(t * 10) * 0.04); ctx.scale(k, k);
      ctx.fillStyle = C.gold; ctx.beginPath(); for (let j = 0; j < 28; j++) { const r = j % 2 ? 250 : 300, an = j / 28 * Math.PI * 2 + t * 0.4; ctx.lineTo(Math.cos(an) * r, Math.sin(an) * r); } ctx.fill();
      text('FUN', 0, -45, 110, C.ink); text('FACT', 0, 65, 110, C.orange); ctx.restore();
      break; }
    case 'family': {
      // tree: Robusta + wild plant -> Arabica
      const tr = T0 + 0.1, tw = wt('another') - 0.2, ta = wt('born', 93) - 0.25;
      const node = (x, y, lab, sub, col, bt, t0) => { if (t < t0) return; const a = eBack(P(t, t0, 0.45)); ctx.save(); ctx.translate(x, y); ctx.scale(a, a); card(0, 0, 400, 330, 36);
        if (bt) bean2(0, -40, 0.42, bt, 1, 0.2); else { ctx.save(); ctx.scale(0.3, 0.3); branch(0, -130, 1, 0.6, t, { leaf: '#6A8F3A' }); ctx.restore(); }
        text(lab, 0, 95, 46, col, 800); if (sub) { ctx.font = 'italic 600 30px Lora'; ctx.fillStyle = '#8A7660'; ctx.textAlign = 'center'; ctx.fillText(sub, 0, 140); } ctx.restore(); };
      node(290, 620, 'ROBUSTA', 'C. canephora', ROB, 'r', tr);
      node(790, 620, 'WILD COFFEE', 'C. eugenioides', '#6A8F3A', null, tw);
      if (t > tw + 0.3) { const p = eOut(P(t, tw + 0.3, 0.6)); ctx.strokeStyle = C.ink; ctx.lineWidth = 12; ctx.lineCap = 'round';
        ctx.beginPath(); ctx.moveTo(290, 790); ctx.lineTo(290, 790 + 90 * p); ctx.lineTo(lerp(290, 540, p), 880); ctx.moveTo(790, 790); ctx.lineTo(790, 790 + 90 * p); ctx.lineTo(lerp(790, 540, p), 880); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(540, 880); ctx.lineTo(540, 880 + 60 * p); ctx.stroke();
        const ht = eBack(P(t, tw + 0.5, 0.4)); ctx.save(); ctx.translate(540, 770); ctx.scale(ht, ht); ctx.fillStyle = '#D62E2E'; ctx.beginPath(); ctx.moveTo(0, 30); ctx.bezierCurveTo(-60, -10, -40, -60, 0, -30); ctx.bezierCurveTo(40, -60, 60, -10, 0, 30); ctx.fill(); ctx.restore(); }
      node(540, 1120, 'ARABICA', 'C. arabica', ARA, 'a', ta);
      if (t > ta) for (let i = 0; i < 6; i++) sparkle(540 + Math.cos(i + t) * 260, 1120 + Math.sin(i * 1.7 + t) * 180, 14 + 8 * Math.sin(t * 6 + i), P(t, ta, 0.3));
      popPill('ARABICA = CHILD OF ROBUSTA', 540, 330, 48, C.ink, '#fff', t, wt('child') - 0.2, 999);
      break; }
    case 'where': {
      const k = eBack(P(lt, 0, 0.45)); ctx.save(); ctx.translate(540, 820); ctx.scale(k, k); mug(0, 0, 1.1, 0); ctx.restore();
      text('?', 540 + Math.sin(t * 3) * 10, 560, 220, C.orange, 800, 'center', '#fff', 18);
      popText('WHERE DO YOU', 540, 1150, 80, C.ink, t, T0 + 0.05, 999); popText('DRINK ROBUSTA?', 540, 1260, 80, ROB, t, wt('robusta', T0) - 0.2, 999);
      break; }
    case 'instant': {
      const k = eBack(P(lt, 0, 0.45)); ctx.save(); ctx.translate(300, 820); ctx.scale(k * 1.35, k * 1.35); jar(0, 0, 1); ctx.restore();
      popPill('INSTANT COFFEE', 300, 1130, 50, C.ink, '#fff', t, wt('instant') - 0.15, 999);
      const ti = wt('italian') - 0.2; if (t > ti) { const a = eBack(P(t, ti, 0.4)); ctx.save(); ctx.translate(790, 600); ctx.scale(a, a); flag('it', 0, 0, 340, t, 1, false); ctx.restore();
        const b = eBack(P(t, wt('espresso') - 0.2, 0.4)); ctx.save(); ctx.translate(790, 960); ctx.scale(b * 0.85, b * 0.85); espresso(0, 0, 1, t); ctx.restore(); }
      popPill('ITALIAN ESPRESSO BLENDS', 540, 330, 50, '#009246', '#fff', t, ti, 999);
      break; }
    case 'crema': {
      const k = eBack(P(lt, 0, 0.45)); ctx.save(); ctx.translate(540, 820); ctx.scale(k * 1.6, k * 1.6); espresso(0, 0, 1, t, P(t, wt('crema') - 0.4, 0.8)); ctx.restore();
      popPill('A LITTLE ROBUSTA', 540, 330, 56, ROB, '#fff', t, T0 + 0.05, 999);
      popPill('THICK CREMA', 540, 1180, 60, '#B8733E', '#fff', t, wt('thick') - 0.15, 999);
      stamp('STRONG KICK!', 540, 1290, 56, '#D62E2E', t, wt('kick') - 0.2, -0.05);
      break; }
    case 'better': {
      // balance scale
      const tilt = Math.sin(t * 2.2) * 0.12 * (1 - P(lt, 1.6, 0.6)); ctx.save(); ctx.translate(540, 760);
      ctx.fillStyle = C.ink; rr(-16, 0, 32, 420, 12); ctx.fill(); rr(-120, 400, 240, 30, 12); ctx.fill();
      ctx.rotate(tilt); ctx.fillStyle = C.coffee2; rr(-400, -14, 800, 28, 14); ctx.fill();
      [[-360, 'a'], [360, 'r']].forEach(([x, bt]) => { ctx.save(); ctx.translate(x, 0); ctx.rotate(-tilt); ctx.strokeStyle = C.ink; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(-80, 160); ctx.lineTo(0, 0); ctx.lineTo(80, 160); ctx.stroke();
        ctx.fillStyle = '#B9BEC2'; ctx.beginPath(); ctx.ellipse(0, 165, 130, 30, 0, 0, Math.PI); ctx.fill(); bean2(0, 110, 0.32, bt, 1, 0); ctx.restore(); });
      ctx.restore(); ctx.fillStyle = C.gold; ctx.beginPath(); ctx.arc(540, 760, 30, 0, 7); ctx.fill();
      popText('WHICH ONE', 540, 330, 84, C.ink, t, T0 + 0.05, 999); popText('IS BETTER?', 540, 440, 84, C.orange, t, wt('better') - 0.2, 999);
      break; }
    case 'compare': {
      const ta = T0 + 0.05, tr = wt('robusta', T0) - 0.2;
      const col = (x, lab, c, bt, items, t0) => { if (t < t0) return; const a = eBack(P(t, t0, 0.45)); ctx.save(); ctx.translate(x, 820); ctx.scale(a, a); ctx.fillStyle = 'rgba(60,35,20,0.12)'; rr(-215 + 8, -380 + 12, 430, 760, 40); ctx.fill(); ctx.fillStyle = c; rr(-215, -380, 430, 760, 40); ctx.fill();
        text(lab, 0, -310, 60, '#fff', 800); bean2(0, -140, 0.45, bt, 1, 0.2); ctx.restore();
        items.forEach(([w, s], i) => { const tw = wt(w, T0) - 0.15; if (t < tw) return; const b = eBack(P(t, tw, 0.4)); ctx.save(); ctx.translate(x, 900 + i * 150); ctx.scale(b, b); pill(s, 0, 0, 48, '#fff', c); ctx.restore(); }); };
      col(300, 'ARABICA', ARA, 'a', [['sweetness', 'SWEETNESS'], ['complexity', 'COMPLEXITY']], ta);
      col(780, 'ROBUSTA', ROB, 'r', [['strength', 'STRENGTH'], ['body', 'BODY']], tr);
      break; }
    case 'fine': {
      const k = eBack(P(lt, 0, 0.45)); ctx.save(); ctx.translate(540, 780); ctx.scale(k, k); ctx.rotate(t * 0.2);
      ctx.fillStyle = C.gold; ctx.beginPath(); for (let j = 0; j < 32; j++) { const r = j % 2 ? 300 : 340, an = j / 32 * Math.PI * 2; ctx.lineTo(Math.cos(an) * r, Math.sin(an) * r); } ctx.fill(); ctx.rotate(-t * 0.2);
      ctx.fillStyle = ROB; ctx.beginPath(); ctx.arc(0, 0, 260, 0, 7); ctx.fill(); bean2(0, -20, 0.55, 'r', 1, 0.3); text('FINE', 0, 175, 64, '#fff', 800); ctx.restore();
      popPill('SOME FARMERS GROW', 540, 330, 56, C.ink, '#fff', t, wt('farmers') - 0.2, 999);
      stamp('FINE ROBUSTA', 540, 1220, 76, ROB, t, wt('fine', T0) - 0.15, -0.06);
      if (t > wt('tastes', T0)) for (let i = 0; i < 6; i++) sparkle(540 + Math.cos(i * 1.1) * 400, 780 + Math.sin(i * 1.3) * 380, 16 + 8 * Math.sin(t * 6 + i), P(t, wt('tastes', T0), 0.3));
      break; }
    case 'team': {
      const tq = wt('which', 117) - 0.2, tc = 123.9;
      teamCard(285, 820, eBack(P(t, T0 + 0.05, 0.45)) * (1 + 0.04 * Math.sin(t * 4)), 'ARABICA', ARA, 'a', t);
      teamCard(795, 820, eBack(P(t, wt('robusta', T0) - 0.15, 0.45)) * (1 + 0.04 * Math.sin(t * 4 + Math.PI)), 'ROBUSTA', ROB, 'r', t + 1);
      const v = eBack(P(t, T0 + 0.6, 0.4)); ctx.save(); ctx.translate(540, 820); ctx.scale(v, v); ctx.fillStyle = C.gold; ctx.beginPath(); for (let j = 0; j < 24; j++) { const r = j % 2 ? 70 : 95, an = j / 24 * Math.PI * 2; ctx.lineTo(Math.cos(an) * r, Math.sin(an) * r); } ctx.fill(); text('VS', 0, 4, 70, C.ink); ctx.restore();
      popText('WHICH TEAM ARE YOU?', 540, 330, 76, C.ink, t, tq, 999);
      if (t > tc) { popPill('TELL ME IN THE COMMENTS 👇', 540, 1250, 50, C.orange, '#fff', t, tc, 999); }
      else popPill('☕ COMMENT BELOW', 540, 1250, 50, C.orange, '#fff', t, tq + 1.2, 999);
      break; }
  }
}
function overlays(t, sh) {
  const T1 = sh.t1, T0 = sh.t0; const at = a => Math.abs(T0 - a) < 0.02;
  if (at(1.75)) { popPill('EVERY CUP OF COFFEE', 540, 330, 56, C.ink, '#fff', t, T0 + 0.05, T1); popPill('COMES FROM JUST 2 PLANTS', 540, 1200, 54, C.orange, '#fff', t, wt('two') - 0.25, T1); }
  if (at(8.0)) { popPill("LET'S START WITH", 540, 330, 54, C.ink, '#fff', t, T0 + 0.05, T1); nameBanner('ARABICA', t, wt('arabica', 8) - 0.15, 1230, ARA); }
  if (at(37.5)) { popPill('NOW, MEET', 540, 330, 54, C.ink, '#fff', t, T0 + 0.05, T1); nameBanner('ROBUSTA', t, wt('robusta', 37.5) - 0.15, 1230, ROB); }
  if (at(20.5)) { popPill('COOL AIR', 540, 330, 62, '#3A86B8', '#fff', t, wt('cool') - 0.2, T1); popPill('CHERRIES RIPEN SLOWLY', 540, 1230, 56, '#C8323A', '#fff', t, wt('cherries') - 0.2, T1); }
  if (at(71.36)) { popPill('STRONGER', 540, 330, 66, ROB, '#fff', t, wt('stronger') - 0.15, T1); popPill('MORE BITTER', 540, 450, 60, C.ink, '#fff', t, wt('bitter', 71) - 0.15, T1); }
  if (at(76.75)) popPill('SEE THE DIFFERENCE?', 540, 330, 60, C.ink, '#fff', t, T0 + 0.05, T1);
  if (at(101.94)) { popPill('A LITTLE ROBUSTA', 540, 330, 56, ROB, '#fff', t, T0 + 0.05, T1); popPill('THICK CREMA', 540, 1150, 64, '#B8733E', '#fff', t, wt('thick') - 0.15, T1); stamp('STRONG KICK!', 540, 1280, 60, '#D62E2E', t, wt('kick') - 0.2, -0.05); }
  if (at(104.75)) { popText('WHICH ONE', 540, 330, 90, '#fff', t, T0 + 0.05, T1, 0, C.ink); popText('IS BETTER?', 540, 450, 90, C.gold, t, wt('better') - 0.2, T1, 0, C.ink); }
  if (at(111.22)) { popPill('SOME FARMERS GROW', 540, 330, 56, C.ink, '#fff', t, wt('farmers') - 0.2, T1); stamp('FINE ROBUSTA', 540, 1180, 80, ROB, t, wt('fine', 111) - 0.15, -0.06); popPill('TASTES REALLY GOOD', 540, 1300, 50, GREEN, '#fff', t, wt('tastes', 111) - 0.15, T1); }
}
function thermo(x, y, s, v) { // v 0..1
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s); card(0, 0, 130, 560, 65);
  ctx.fillStyle = '#EDE3D6'; rr(-22, -240, 44, 420, 22); ctx.fill(); ctx.beginPath(); ctx.arc(0, 200, 48, 0, 7); ctx.fill();
  ctx.fillStyle = '#D62E2E'; ctx.beginPath(); ctx.arc(0, 200, 36, 0, 7); ctx.fill(); const hgt = 380 * v; rr(-12, 190 - hgt, 24, hgt + 10, 12); ctx.fill();
  ctx.strokeStyle = '#B5A592'; ctx.lineWidth = 4; for (let i = 0; i < 9; i++) { ctx.beginPath(); ctx.moveTo(28, -220 + i * 46); ctx.lineTo(44, -220 + i * 46); ctx.stroke(); }
  ctx.restore();
}
function timerDial(x, y, r, p, label, col = C.orange) { ctx.save(); ctx.translate(x, y); ctx.fillStyle = 'rgba(255,255,255,0.94)'; ctx.beginPath(); ctx.arc(0, 0, r, 0, 7); ctx.fill();
  ctx.strokeStyle = '#EADFD0'; ctx.lineWidth = r * 0.12; ctx.beginPath(); ctx.arc(0, 0, r * 0.82, 0, 7); ctx.stroke();
  ctx.strokeStyle = col; ctx.lineCap = 'round'; ctx.beginPath(); ctx.arc(0, 0, r * 0.82, -Math.PI / 2, -Math.PI / 2 + clamp(p) * Math.PI * 2); ctx.stroke(); text(label, 0, 4, r * 0.46, C.ink, 800); ctx.restore(); }
function nameBanner(s, t, t0, y = 1240, col = C.coffee) { if (t < t0) return; const a = eBack(P(t, t0, 0.35)); ctx.save(); ctx.translate(540, y); ctx.scale(a, a);
  ctx.font = '800 64px P'; const w = ctx.measureText(s).width + 110; ctx.fillStyle = 'rgba(0,0,0,0.15)'; rr(-w / 2 + 6, -58, w, 128, 30); ctx.fill(); ctx.fillStyle = col; rr(-w / 2, -64, w, 128, 30); ctx.fill(); text(s, 0, 2, 64, '#fff'); ctx.restore(); }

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
