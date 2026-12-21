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

/* ---------- more flags ---------- */
const _pf = paintFlag;
function unionJack(o, w, h) {
  o.save(); o.fillStyle = '#012169'; o.fillRect(0, 0, w, h);
  o.beginPath(); o.rect(0, 0, w, h); o.clip();
  o.strokeStyle = '#fff'; o.lineWidth = h * 0.2; o.beginPath(); o.moveTo(0, 0); o.lineTo(w, h); o.moveTo(w, 0); o.lineTo(0, h); o.stroke();
  o.strokeStyle = '#C8102E'; o.lineWidth = h * 0.067; o.beginPath(); o.moveTo(0, 0); o.lineTo(w, h); o.moveTo(w, 0); o.lineTo(0, h); o.stroke();
  o.strokeStyle = '#fff'; o.lineWidth = h * 0.333; o.beginPath(); o.moveTo(w / 2, 0); o.lineTo(w / 2, h); o.moveTo(0, h / 2); o.lineTo(w, h / 2); o.stroke();
  o.strokeStyle = '#C8102E'; o.lineWidth = h * 0.2; o.beginPath(); o.moveTo(w / 2, 0); o.lineTo(w / 2, h); o.moveTo(0, h / 2); o.lineTo(w, h / 2); o.stroke(); o.restore();
}
function starN(o, cx, cy, r, n, inner = 0.45) { o.beginPath(); for (let i = 0; i < n * 2; i++) { const rr_ = i % 2 ? r * inner : r, a = -Math.PI / 2 + i * Math.PI / n; o.lineTo(cx + Math.cos(a) * rr_, cy + Math.sin(a) * rr_); } o.closePath(); }
paintFlag = function (o, c, w, h) {
  const vb = cols => cols.forEach((col, i) => { o.fillStyle = col; o.fillRect(i * w / cols.length, 0, w / cols.length + 1, h); });
  if (c === 'fr') return vb(['#0055A4', '#fff', '#EF4135']);
  if (c === 'it') return vb(['#009246', '#fff', '#CE2B37']);
  if (c === 'gb') return unionJack(o, w, h);
  if (c === 'au' || c === 'nz') {
    o.fillStyle = '#012169'; o.fillRect(0, 0, w, h); o.save(); o.scale(0.5, 0.5); unionJack(o, w, h); o.restore();
    if (c === 'au') { o.fillStyle = '#fff'; starN(o, w * 0.25, h * 0.75, h * 0.15, 7); o.fill();
      [[0.75, 0.84, 0.07], [0.62, 0.42, 0.07], [0.75, 0.16, 0.07], [0.87, 0.37, 0.07], [0.81, 0.55, 0.04]].forEach(([x, y, r]) => { starN(o, w * x, h * y, h * r, 7); o.fill(); }); }
    else [[0.75, 0.8], [0.63, 0.43], [0.75, 0.2], [0.87, 0.37]].forEach(([x, y]) => { o.fillStyle = '#fff'; starN(o, w * x, h * y, h * 0.085, 5, 0.42); o.fill(); o.fillStyle = '#C8102E'; starN(o, w * x, h * y, h * 0.06, 5, 0.42); o.fill(); });
    return;
  }
  _pf(o, c, w, h);
};

/* ---------- drawn French press ---------- */
// o: {plunger 0 (top) .. 1 (bottom), fill 0..1, mode:'susp'|'crust'|'sink', tint, t, lid, rod}
function fpress(x, y, s, o = {}) {
  const t = o.t || 0, Wd = 300, Ht = 460, top = -Ht / 2, bot = Ht / 2, fill = o.fill ?? 1;
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  ctx.fillStyle = 'rgba(60,35,20,0.15)'; ctx.beginPath(); ctx.ellipse(10, bot + 28, 190, 26, 0, 0, 7); ctx.fill();
  // handle
  ctx.strokeStyle = '#2B2B2B'; ctx.lineWidth = 34; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(Wd / 2 + 8, top + 90); ctx.quadraticCurveTo(Wd / 2 + 120, top + 110, Wd / 2 + 105, top + 230); ctx.quadraticCurveTo(Wd / 2 + 95, top + 330, Wd / 2 + 8, top + 340); ctx.stroke();
  // glass
  ctx.fillStyle = 'rgba(205,232,238,0.55)'; rr(-Wd / 2, top, Wd, Ht, 24); ctx.fill();
  const wl = bot - (Ht - 40) * fill; // water line
  ctx.save(); rr(-Wd / 2 + 6, top + 6, Wd - 12, Ht - 12, 20); ctx.clip();
  ctx.fillStyle = o.tint || 'rgba(110,60,30,0.92)'; ctx.fillRect(-Wd / 2, wl, Wd, bot - wl);
  // grounds
  const fy = lerp(wl - 10, bot - 46, clamp(o.plunger || 0));
  for (let i = 0; i < 90; i++) {
    let gx = -Wd / 2 + 18 + rnd(i) * (Wd - 36), gy;
    const base = lerp(wl + 14, bot - 14, rnd(i + 30));
    if (o.mode === 'crust') gy = wl + 6 + rnd(i + 30) * 50;
    else if (o.mode === 'sink') gy = lerp(base, bot - 10 - rnd(i + 30) * 60, clamp(o.sink ?? 1));
    else { gy = base + Math.sin(t * 2 + i) * 14; gx += Math.cos(t * 1.6 + i * 2) * 14; }
    if (o.plunger) { const below = bot - fy; gy = Math.max(gy, fy + 12 + (gy - wl) / (bot - wl) * Math.max(0, below - 24)); }
    ctx.fillStyle = i % 3 ? '#3B2116' : '#5A3520'; ctx.beginPath(); ctx.arc(gx, Math.min(gy, bot - 8), 6 + rnd(i + 7) * 5, 0, 7); ctx.fill();
  }
  if (o.mode === 'crust' && o.foam !== 0) { ctx.fillStyle = `rgba(214,170,120,${o.foam ?? 0.9})`; for (let i = 0; i < 18; i++) { ctx.beginPath(); ctx.arc(-Wd / 2 + 16 + i * 16, wl + 2, 12, 0, 7); ctx.fill(); } }
  ctx.restore();
  ctx.strokeStyle = 'rgba(255,255,255,0.6)'; ctx.lineWidth = 10; ctx.beginPath(); ctx.moveTo(-Wd / 2 + 26, top + 40); ctx.lineTo(-Wd / 2 + 26, bot - 60); ctx.stroke();
  // metal frame
  ctx.fillStyle = '#B9BEC2'; rr(-Wd / 2 - 8, top + 70, Wd + 16, 28, 8); ctx.fill(); rr(-Wd / 2 - 10, bot - 30, Wd + 20, 30, 10); ctx.fill();
  ctx.fillRect(-Wd / 2 - 8, top + 70, 22, Ht - 70); ctx.fillRect(Wd / 2 - 14, top + 70, 22, Ht - 70);
  // filter + rod + lid
  if (o.lid !== false) {
    const lidY = top - 12;
    ctx.fillStyle = '#8E959A'; rr(-50 - 120, fy - 7, 340, 14, 7); ctx.fill(); ctx.fillStyle = '#C9CED2'; for (let i = 0; i < 16; i++) ctx.fillRect(-160 + i * 21, fy - 6, 6, 12);
    ctx.fillStyle = '#A9AFB4'; ctx.fillRect(-6, Math.min(fy, lidY) - (o.rod ?? 0), 12, Math.abs(fy - lidY) + 200 * (1 - (o.plunger || 0)) * 0 + (o.rod ?? 0));
    const rodTop = lidY - 160 * (1 - clamp(o.plunger || 0));
    ctx.fillRect(-6, rodTop, 12, fy - rodTop);
    ctx.fillStyle = '#C9CED2'; ctx.beginPath(); ctx.ellipse(0, lidY, Wd / 2 + 12, 30, 0, Math.PI, 0); ctx.fill(); rr(-Wd / 2 - 12, lidY - 4, Wd + 24, 22, 8); ctx.fill();
    ctx.fillStyle = '#2B2B2B'; ctx.beginPath(); ctx.arc(0, rodTop - 22, 30, 0, 7); ctx.fill();
  }
  ctx.restore();
}
function spoon(x, y, s, a) { ctx.save(); ctx.translate(x, y); ctx.rotate(a); ctx.scale(s, s); ctx.fillStyle = '#B9BEC2'; rr(-8, -260, 16, 240, 8); ctx.fill(); ctx.beginPath(); ctx.ellipse(0, 0, 34, 48, 0, 0, 7); ctx.fill(); ctx.restore(); }
function thermo(x, y, s, v) { // v 0..1
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s); card(0, 0, 130, 560, 65);
  ctx.fillStyle = '#EDE3D6'; rr(-22, -240, 44, 420, 22); ctx.fill(); ctx.beginPath(); ctx.arc(0, 200, 48, 0, 7); ctx.fill();
  ctx.fillStyle = '#D62E2E'; ctx.beginPath(); ctx.arc(0, 200, 36, 0, 7); ctx.fill(); const hgt = 380 * v; rr(-12, 190 - hgt, 24, hgt + 10, 12); ctx.fill();
  ctx.strokeStyle = '#B5A592'; ctx.lineWidth = 4; for (let i = 0; i < 9; i++) { ctx.beginPath(); ctx.moveTo(28, -220 + i * 46); ctx.lineTo(44, -220 + i * 46); ctx.stroke(); }
  ctx.restore();
}
function scaleProp(x, y, s, label) { ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  ctx.fillStyle = 'rgba(60,35,20,0.15)'; rr(-215, 20, 440, 60, 30); ctx.fill(); ctx.fillStyle = '#2B2B2B'; rr(-220, -40, 440, 110, 26); ctx.fill();
  ctx.fillStyle = '#3E4348'; rr(-200, -70, 400, 40, 14); ctx.fill(); ctx.fillStyle = '#10161A'; rr(-110, -20, 220, 70, 12); ctx.fill(); text(label, 0, 16, 50, '#7FE3A0', 800); ctx.restore(); }
function jugProp(x, y, s, fill, label) { ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  ctx.fillStyle = 'rgba(205,232,238,0.6)'; ctx.beginPath(); ctx.moveTo(-120, -150); ctx.lineTo(120, -150); ctx.lineTo(140, 150); ctx.lineTo(-140, 150); ctx.closePath(); ctx.fill();
  ctx.save(); ctx.clip(); ctx.fillStyle = 'rgba(120,190,230,0.7)'; ctx.fillRect(-150, 150 - 290 * fill, 300, 300); ctx.restore();
  ctx.strokeStyle = C.glassS; ctx.lineWidth = 6; ctx.stroke(); text(label, 0, 60, 46, C.ink, 800); ctx.restore(); }
function timerDial(x, y, r, p, label, col = C.orange) { ctx.save(); ctx.translate(x, y); ctx.fillStyle = 'rgba(255,255,255,0.94)'; ctx.beginPath(); ctx.arc(0, 0, r, 0, 7); ctx.fill();
  ctx.strokeStyle = '#EADFD0'; ctx.lineWidth = r * 0.12; ctx.beginPath(); ctx.arc(0, 0, r * 0.82, 0, 7); ctx.stroke();
  ctx.strokeStyle = col; ctx.lineCap = 'round'; ctx.beginPath(); ctx.arc(0, 0, r * 0.82, -Math.PI / 2, -Math.PI / 2 + clamp(p) * Math.PI * 2); ctx.stroke(); text(label, 0, 4, r * 0.46, C.ink, 800); ctx.restore(); }
function nameBanner(s, t, t0, y = 1240, col = C.coffee) { if (t < t0) return; const a = eBack(P(t, t0, 0.35)); ctx.save(); ctx.translate(540, y); ctx.scale(a, a);
  ctx.font = '800 64px P'; const w = ctx.measureText(s).width + 110; ctx.fillStyle = 'rgba(0,0,0,0.15)'; rr(-w / 2 + 6, -58, w, 128, 30); ctx.fill(); ctx.fillStyle = col; rr(-w / 2, -64, w, 128, 30); ctx.fill(); text(s, 0, 2, 64, '#fff'); ctx.restore(); }

/* ---------- custom scenes ---------- */
function custom(kind, lt, d, t, sh) {
  const T0 = sh.t0, T1 = sh.t1;
  switch (kind) {
    case 'hero': {
      const k = eBack(P(lt, 0, 0.5)); ctx.save(); ctx.translate(540, 860); ctx.rotate(-0.02); ctx.scale(k, k); photo(IMG.chrome, 0, 0, 640, 800, 1 + 0.05 * lt / d, 1); ctx.restore();
      popPill('SIMPLE GLASS JUG', 540, 330, 52, C.ink, '#fff', t, wt('simple') - 0.1, 99);
      const tr = wt('richest') - 0.15; if (t > tr) { stamp('THE RICHEST CUP', 540, 1240, 56, C.orange, t, tr, -0.05); for (let i = 0; i < 5; i++) sparkle(250 + rnd(i) * 580, 520 + rnd(i + 2) * 600, 16 + 10 * Math.sin(t * 6 + i), 0.9 * P(t, tr, 0.3)); }
      break; }
    case 'twist': {
      const k = eBack(P(lt, 0, 0.4)); ctx.save(); ctx.translate(540, 820); ctx.rotate(Math.sin(t * 10) * 0.04); ctx.scale(k, k);
      ctx.fillStyle = C.gold; ctx.beginPath(); for (let j = 0; j < 28; j++) { const r = j % 2 ? 250 : 300, an = j / 28 * Math.PI * 2 + t * 0.4; ctx.lineTo(Math.cos(an) * r, Math.sin(an) * r); } ctx.fill();
      text('FUNNY', 0, -45, 100, C.ink); text('FACT', 0, 60, 100, C.orange); ctx.restore();
      break; }
    case 'french?': {
      const k = eBack(P(lt, 0, 0.45)); ctx.save(); ctx.translate(560, 760); ctx.scale(k, k); flag('fr', 0, 0, 560, t); ctx.restore();
      popText('100% FRENCH?', 540, 1110, 96, C.ink, t, wt('fully') - 0.2, 99);
      cross(560, 760, 330, P(t, wt('fully') + 0.3, 0.45));
      break; }
    case 'p1852': {
      const dp = eBack(P(lt, 0, 0.55)); ctx.save(); ctx.translate(500, 800 + (1 - dp) * 600); ctx.rotate(-0.04);
      card(0, 0, 560, 700, 20); text('PATENT', 0, -285, 52, C.ink); text('FRANCE', 0, -225, 32, '#888', 700);
      ctx.strokeStyle = '#ddd'; ctx.lineWidth = 6; for (let y = -170; y < 300; y += 34) { ctx.beginPath(); ctx.moveTo(-210, y); ctx.lineTo(rnd(y) > 0.3 ? 210 : 60, y); ctx.stroke(); }
      ctx.restore();
      const tf = wt('france') - 0.2; if (t > tf) { const a = eBack(P(t, tf, 0.4)); ctx.save(); ctx.translate(820, 470); ctx.rotate(0.08); ctx.scale(a, a); card(0, 0, 300, 220, 24); flag('fr', 0, 0, 230, t, 1, false); ctx.restore(); }
      const ty = wt('1852') - 0.1; stamp('1852', 560, 1000, 120, '#D62E2E', t, ty, -0.18);
      popPill('THE FIRST PATENT', 540, 330, 54, C.ink, '#fff', t, wt('first') - 0.15, 99);
      break; }
    case 'p1929': {
      const k = eBack(P(lt, 0, 0.5)); ctx.save(); ctx.translate(540, 830); ctx.rotate(0.02); ctx.scale(k, k); photo(IMG.patent, 0, 0, 600, 754, 1 + 0.05 * lt / d, 1); ctx.restore();
      popPill('THE DESIGN WE USE TODAY', 540, 330, 50, C.teal, '#fff', t, T0 + 0.1, 99);
      stamp('1929', 760, 1130, 110, '#D62E2E', t, wt('1929') - 0.1, -0.15);
      break; }
    case 'italy': {
      const k = eBack(P(lt, 0, 0.45)); ctx.save(); ctx.translate(560, 720); ctx.scale(k, k); flag('it', 0, 0, 560, t); ctx.restore();
      popText('ITALIAN DESIGNER', 540, 1060, 80, C.ink, t, wt('italian') - 0.15, 99);
      nameBanner('Attilio Calimani', t, wt('attilio') - 0.15, 1220, '#009246');
      break; }
    case 'half': {
      const tf = wt('french', 20.4) - 0.15, ti = wt('italian', 22) - 0.15;
      if (t > tf) { const a = eBack(P(t, tf, 0.4)); ctx.save(); ctx.translate(290, 760); ctx.rotate(-0.05); ctx.scale(a, a); flag('fr', 0, 0, 380, t, 1, false); ctx.restore(); popText('A LITTLE FRENCH', 290, 1010, 48, '#0055A4', t, tf, 99); }
      if (t > ti) { const a = eBack(P(t, ti, 0.4)); ctx.save(); ctx.translate(790, 760); ctx.rotate(0.05); ctx.scale(a, a); flag('it', 0, 0, 380, t + 1, 1, false); ctx.restore(); popText('A LITTLE ITALIAN', 790, 1010, 48, '#009246', t, ti, 99); }
      if (t > ti) { const a = eBack(P(t, ti + 0.2, 0.4)); ctx.save(); ctx.translate(540, 760); ctx.scale(a, a); ctx.fillStyle = C.ink; ctx.beginPath(); ctx.arc(0, 0, 58, 0, 7); ctx.fill(); text('+', 0, 2, 80, C.gold); ctx.restore(); }
      break; }
    case 'names': {
      popText('MANY NAMES', 540, 340, 110, C.ink, t, T0 + 0.05, 99);
      const n = 4, a0 = lt; for (let i = 0; i < n; i++) { const an = i / n * Math.PI * 2 + t * 0.5, r = 330; const a = eBack(P(lt, 0.2 + i * 0.12, 0.4));
        ctx.save(); ctx.translate(540 + Math.cos(an) * r, 860 + Math.sin(an) * r * 0.55); ctx.scale(a, a); fpress(0, 0, 0.45, { t, fill: 0.8 }); ctx.restore(); }
      text('?', 540, 870, 200, C.orange, 800, 'center', '#fff', 18);
      break; }
    case 'name': {
      const [fl, nm, place, kw] = { uk: [['gb'], 'CAFETIÈRE', 'UK', 'cafeti'], aunz: [['au', 'nz'], 'COFFEE PLUNGER', 'AUSTRALIA & NEW ZEALAND', 'plunger'], pot: [[], 'PRESS POT', 'SOME PEOPLE', 'press'] }[sh.arg];
      if (fl.length === 1) { const k = eBack(P(lt, 0, 0.45)); ctx.save(); ctx.translate(560, 700); ctx.scale(k, k); flag(fl[0], 0, 0, 540, t); ctx.restore(); }
      if (fl.length === 2) { const ta = wt('australia') - 0.15, tn = wt('zealand') - 0.3;
        if (t > ta) { const k = eBack(P(t, ta, 0.4)); ctx.save(); ctx.translate(300, 700); ctx.rotate(-0.04); ctx.scale(k, k); flag('au', 0, 0, 400, t); ctx.restore(); }
        if (t > tn) { const k = eBack(P(t, tn, 0.4)); ctx.save(); ctx.translate(800, 700); ctx.rotate(0.04); ctx.scale(k, k); flag('nz', 0, 0, 400, t + 1); ctx.restore(); } }
      if (!fl.length) { const k = eBack(P(lt, 0, 0.45)); ctx.save(); ctx.translate(540, 760); ctx.scale(k, k); fpress(0, 0, 0.9, { t, fill: 0.85, plunger: 0.2 }); ctx.restore(); }
      text(place, 540, fl.length ? 1060 : 330, 44, '#8A7563', 800);
      const tk = wt(kw, T0 - 0.1) - 0.15; popPill(nm, 540, fl.length ? 1180 : 1250, 70, C.orange, '#fff', t, Math.min(tk, T1 - 0.6), 99);
      break; }
    case 'immersion': {
      const tf = wt('full') - 0.15, ta = wt('all', 35) - 0.1, te = wt('evenly') - 0.2;
      const k = eBack(P(lt, 0, 0.45)); ctx.save(); ctx.translate(540, 860); ctx.scale(k, k); fpress(0, 0, 1.05, { t, fill: 1, plunger: 0, lid: false }); ctx.restore();
      popPill('FULL IMMERSION', 540, 330, 62, C.teal, '#fff', t, tf, 99);
      if (t > ta) { const p = P(t, ta, 0.5); ctx.save(); ctx.globalAlpha = p; for (let i = 0; i < 3; i++) { ctx.strokeStyle = 'rgba(255,255,255,0.7)'; ctx.lineWidth = 8; ctx.beginPath(); ctx.arc(540, 900, 60 + i * 45, t * 2 + i, t * 2 + i + 1.6); ctx.stroke(); } ctx.restore(); }
      popPill('EXTRACTS EVENLY', 540, 1250, 54, GREEN, '#fff', t, te, 99);
      break; }
    case 'plunge': {
      const tp = wt('pushes') - 0.3; const pl = eIO(P(t, tp, 1.4));
      const k = eBack(P(lt, 0, 0.4)); ctx.save(); ctx.translate(540, 900); ctx.scale(k, k); fpress(0, 0, 1.05, { t, fill: 1, plunger: pl }); ctx.restore();
      popPill('METAL MESH FILTER', 540, 330, 58, '#6E767C', '#fff', t, wt('metal', 39) - 0.15, 99);
      if (t > tp) { const a = P(t, tp, 0.3); ctx.save(); ctx.globalAlpha = a; ctx.fillStyle = C.orange; const ay = 700 + pl * 200; ctx.beginPath(); ctx.moveTo(870, ay - 70); ctx.lineTo(870, ay + 50); ctx.lineTo(830, ay + 10); ctx.moveTo(870, ay + 50); ctx.lineTo(910, ay + 10); ctx.strokeStyle = C.orange; ctx.lineWidth = 16; ctx.lineCap = 'round'; ctx.stroke(); ctx.restore(); }
      popPill('GROUNDS → BOTTOM', 540, 1260, 50, C.coffee, '#fff', t, wt('bottom') - 0.3, 99);
      break; }
    case 'filters': {
      const tp = wt('paper', 44) - 0.15, tm = wt('metal', 46.8) - 0.15;
      const panel = (x, lab, col, t0, pass) => { if (t < t0) return; const a = eBack(P(t, t0, 0.4)); ctx.save(); ctx.translate(x, 820); ctx.scale(a, a); card(0, 0, 420, 640, 34);
        text(lab, 0, -260, 44, col, 800);
        if (!pass) { ctx.fillStyle = '#F4ECDF'; ctx.beginPath(); ctx.moveTo(-150, -120); ctx.lineTo(150, -120); ctx.lineTo(0, 120); ctx.closePath(); ctx.fill(); ctx.strokeStyle = '#D9CBB8'; ctx.lineWidth = 6; ctx.stroke(); }
        else { ctx.strokeStyle = '#8E959A'; ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(-160, 0); ctx.lineTo(160, 0); ctx.stroke(); for (let i = -150; i <= 150; i += 20) { ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(i, -8); ctx.lineTo(i, 8); ctx.stroke(); } }
        for (let i = 0; i < 7; i++) { const ph = ((t - t0) * 0.7 + i / 7) % 1; let yy = -200 + ph * 420; const xx = -120 + (i * 40) % 240;
          if (!pass) yy = Math.min(yy, -100 + (i % 3) * 30 - Math.abs(xx) * 0.0); ctx.fillStyle = '#E7B23A'; ctx.globalAlpha = 0.95; ctx.beginPath(); ctx.ellipse(pass ? xx : xx * 0.6, yy, 14, 18, 0, 0, 7); ctx.fill(); }
        ctx.globalAlpha = 1; text('OILS', 0, 250, 38, '#B98A1E', 800);
        if (pass) tick(150, -250, 60, P(t, t0 + 0.4, 0.35), GREEN); else cross(160, -250, 50, P(t, t0 + 0.4, 0.4));
        ctx.restore(); };
      panel(290, 'PAPER', '#8A7563', tp, false); panel(790, 'METAL', '#4E565C', tm, true);
      popPill('TRAPS THE OILS', 290, 1210, 40, '#D62E2E', '#fff', t, wt('traps') - 0.15, 99);
      popPill('LETS THEM THROUGH', 790, 1210, 40, GREEN, '#fff', t, wt('through') - 0.15, 99);
      break; }
    case 'recipe': {
      const k = eBack(P(lt, 0, 0.5)); ctx.save(); ctx.translate(540, 820); ctx.rotate(-0.03); ctx.scale(k, k); card(0, 0, 700, 760, 40);
      ctx.fillStyle = C.orange; rr(-350, -380, 700, 140, 40); ctx.fill(); ctx.fillRect(-350, -300, 700, 60); text('MY RECIPE', 0, -308, 76, '#fff');
      fpress(0, 90, 0.75, { t, fill: 0.85, plunger: 0.1 }); ctx.restore();
      break; }
    case 'dose': {
      const tc = wt('30') - 0.15, tw = wt('500') - 0.15;
      const g = Math.round(30 * eOut(P(t, tc, 0.9)));
      const a = eBack(P(lt, 0, 0.45)); ctx.save(); ctx.translate(300, 900); ctx.scale(a, a);
      for (let i = 0; i < 26 * P(t, tc, 0.9); i++) bean(-80 + rnd(i) * 160, -110 + rnd(i + 3) * 60 - (i % 5) * 12, 26, rnd(i) * 6, '#4A2A1A');
      scaleProp(0, 0, 0.9, `${g} g`); ctx.restore();
      if (t > tw) { const b = eBack(P(t, tw, 0.45)); ctx.save(); ctx.translate(790, 860); ctx.scale(b, b); jugProp(0, 0, 1.05, eOut(P(t, tw + 0.2, 0.8)), '500 ml'); ctx.restore(); }
      popPill('30 g COFFEE', 300, 1130, 46, C.coffee, '#fff', t, tc + 0.2, 99); popPill('500 ml WATER', 790, 1130, 46, '#3A86B8', '#fff', t, tw + 0.2, 99);
      popText(':', 545, 880, 120, C.ink, t, tw, 99);
      break; }
    case 'temp': {
      const tb = wt('boil') - 0.2, tn = wt('93') - 0.15;
      const v = lerp(0.2, 0.93, eOut(P(t, T0 + 0.2, 1.6)));
      const a = eBack(P(lt, 0, 0.45)); ctx.save(); ctx.translate(330, 860); ctx.scale(a, a); thermo(0, 0, 1, v); ctx.restore();
      ctx.save(); ctx.globalAlpha = P(lt, 0.2, 0.4); kettle(740, 860, 1.0, -0.1); ctx.restore();
      for (let i = 0; i < 3; i++) { ctx.save(); ctx.globalAlpha = 0.5 * P(t, tb, 0.4); ctx.strokeStyle = '#fff'; ctx.lineWidth = 12; ctx.lineCap = 'round'; ctx.beginPath(); for (let s = 0; s <= 16; s++) { const y = 580 - s * 9, x = 660 + i * 55 + Math.sin(s * 0.5 + t * 4 + i) * 14; s ? ctx.lineTo(x, y) : ctx.moveTo(x, y); } ctx.stroke(); ctx.restore(); }
      popPill('JUST OFF THE BOIL', 540, 330, 54, '#D62E2E', '#fff', t, tb, 99);
      popPill('93–96 °C', 720, 1160, 72, C.orange, '#fff', t, tn, 99);
      break; }
    case 'crust': {
      const ts = wt('stir', 69) - 0.15, tsc = wt('scoop') - 0.15;
      timerDial(860, 420, 110, 1, '4:00', GREEN);
      const foam = 0.9 * (1 - P(t, tsc + 0.3, 0.8));
      const k = eBack(P(lt, 0, 0.4)); ctx.save(); ctx.translate(500, 920); ctx.scale(k, k); fpress(0, 0, 1, { t, fill: 0.92, mode: 'crust', foam, lid: false }); ctx.restore();
      if (t > ts && t < tsc + 1.2) { const sw = Math.sin((t - ts) * 9) * 0.25; spoon(500 + Math.sin((t - ts) * 9) * 60, 720, 0.9, sw); }
      popPill('BREAK THE CRUST', 400, 330, 52, C.coffee, '#fff', t, ts, 99);
      popPill('SCOOP THE FOAM', 540, 1260, 52, C.orange, '#fff', t, tsc, 99);
      break; }
    case 'sink': {
      const tf = wt('fine', 74) - 0.2;
      const k = eBack(P(lt, 0, 0.4)); ctx.save(); ctx.translate(480, 920); ctx.scale(k, k); fpress(0, 0, 1, { t, fill: 0.92, mode: 'sink', sink: eIO(P(t, T0 + 0.3, 2.8)), lid: false }); ctx.restore();
      timerDial(860, 600, 120, P(t, T0, d), '+ 5 MIN', C.teal);
      popPill('WAIT A FEW MORE MINUTES', 540, 330, 48, C.teal, '#fff', t, T0 + 0.1, 99);
      popPill('FINES SINK', 860, 800, 44, C.coffee, '#fff', t, tf, 99);
      break; }
    case 'mistakes': {
      const k = eBack(P(lt, 0, 0.45)); ctx.save(); ctx.translate(540, 800); ctx.rotate(Math.sin(t * 8) * 0.03); ctx.scale(k, k);
      ctx.fillStyle = '#D62E2E'; ctx.beginPath(); ctx.moveTo(0, -260); ctx.lineTo(260, 200); ctx.lineTo(-260, 200); ctx.closePath(); ctx.lineJoin = 'round'; ctx.lineWidth = 40; ctx.strokeStyle = '#D62E2E'; ctx.stroke(); ctx.fill();
      text('!', 0, 30, 260, '#fff'); ctx.restore(); popText('3 COMMON MISTAKES', 540, 1180, 82, C.ink, t, T0 + 0.1, 99);
      break; }
    case 'm1': {
      const tm = wt('muddy') - 0.15, tb = wt('bitter', 86) - 0.15, th = wt('hard') - 0.15;
      text('1', 140, 340, 120, C.orange); popPill('TOO FINE', 540, 340, 64, '#D62E2E', '#fff', t, wt('grinding') - 0.1, 99);
      const a = eBack(P(lt, 0, 0.4)); ctx.save(); ctx.translate(280, 760); ctx.scale(a, a); ctx.fillStyle = '#4A2A1A'; ctx.beginPath(); ctx.ellipse(0, 40, 170, 60, 0, Math.PI, 0); ctx.fill();
      for (let i = 0; i < 200; i++) { ctx.fillStyle = 'rgba(40,22,12,0.8)'; ctx.fillRect(-150 + rnd(i) * 300, -10 + rnd(i + 9) * 50 - Math.max(0, 40 - Math.abs(-150 + rnd(i) * 300) * 0.3), 3, 3); }
      text('POWDER', 0, 110, 36, '#8A7563', 800); ctx.restore();
      const shake = t > th ? Math.sin(t * 50) * 4 : 0; const k = eBack(P(lt, 0.2, 0.4)); ctx.save(); ctx.translate(760 + shake, 900); ctx.scale(k, k); fpress(0, 0, 0.85, { t, fill: 1, plunger: t > th ? 0.12 + 0.04 * Math.sin(t * 20) : 0, tint: 'rgba(70,40,22,0.97)' }); ctx.restore();
      stamp('MUDDY', 300, 1060, 60, C.coffee, t, tm, -0.1); stamp('BITTER', 300, 1200, 60, '#D62E2E', t, tb, 0.06); popPill('HARD TO PUSH', 760, 1260, 46, C.ink, '#fff', t, th, 99);
      break; }
    case 'm2': {
      const tf = wt('fast') - 0.1, ts = wt('sludge') - 0.3;
      text('2', 140, 340, 120, C.orange); popPill('PRESSING TOO FAST', 560, 340, 54, '#D62E2E', '#fff', t, wt('pressing', 90) - 0.1, 99);
      const pl = eIn(P(t, tf, 0.35)); const k = eBack(P(lt, 0, 0.4)); ctx.save(); ctx.translate(540, 880); ctx.scale(k, k); fpress(0, 0, 1.05, { t, fill: 1, plunger: pl }); ctx.restore();
      if (pl >= 1) { const p = P(t, tf + 0.35, 1.2); for (let i = 0; i < 40; i++) { const an = rnd(i) * Math.PI * 2, r = 40 + p * 160 * rnd(i + 4); ctx.fillStyle = `rgba(60,35,20,${0.8 * (1 - p * 0.5)})`; ctx.beginPath(); ctx.arc(540 + Math.cos(an + t * 3) * r, 820 + Math.sin(an + t * 3) * r * 0.9, 8, 0, 7); ctx.fill(); }
        ctx.save(); ctx.strokeStyle = C.orange; ctx.lineWidth = 10; ctx.lineCap = 'round'; for (let j = 0; j < 3; j++) { ctx.beginPath(); ctx.moveTo(320 + j * 220, 500); ctx.lineTo(300 + j * 220 + 20, 440); ctx.stroke(); } ctx.restore(); }
      popPill('STIRS UP THE SLUDGE', 540, 1260, 50, C.coffee, '#fff', t, ts, 99);
      break; }
    case 'm3': {
      const tk = wt('keeps') - 0.15, tb = wt('bitter', 96) - 0.15;
      text('3', 140, 340, 120, C.orange); popPill('LEFT IN THE PRESS', 560, 340, 54, '#D62E2E', '#fff', t, wt('leaving') - 0.1, 99);
      const dark = P(t, tk, 1.6); const tint = `rgba(${Math.round(lerp(110, 35, dark))},${Math.round(lerp(60, 18, dark))},${Math.round(lerp(30, 8, dark))},0.95)`;
      const k = eBack(P(lt, 0, 0.4)); ctx.save(); ctx.translate(420, 900); ctx.scale(k, k); fpress(0, 0, 1, { t, fill: 0.95, plunger: 1, tint }); ctx.restore();
      if (t > tk) timerDial(840, 700, 120, ((t - tk) * 0.8) % 1, 'STILL', '#D62E2E'), text('BREWING', 840, 860, 40, '#D62E2E', 800);
      if (t > tb) { const a = eBack(P(t, tb, 0.4)); ctx.save(); ctx.translate(840, 1080); ctx.scale(a, a); mug(0, 0, 0.42, -1, '#1A0C06'); ctx.restore(); }
      stamp('BITTER', 420, 1250, 64, '#D62E2E', t, tb + 0.1, -0.06);
      break; }
  }
}

/* ---------- pop-ups on footage / photo shots ---------- */
function overlays(t, sh) {
  const T1 = sh.t1, T0 = sh.t0;
  const at = a => Math.abs(T0 - a) < 0.02;
  if (at(4.0)) { popText('FRENCH PRESS', 540, 360, 120, '#fff', t, wt('french') - 0.2, T1, -0.03, C.ink); }
  if (at(32.1)) popPill('HOW DOES IT WORK?', 540, 330, 60, C.ink, '#fff', t, T0 + 0.1, T1);
  if (at(42.8)) popPill('THE SECRET: METAL FILTER', 540, 330, 52, C.gold, C.ink, t, wt('secret') - 0.3, T1);
  if (at(48.64)) { popPill('HEAVY', 300, 330, 54, C.coffee, '#fff', t, wt('heavy') - 0.1, T1); popPill('RICH', 560, 330, 54, C.orange, '#fff', t, wt('rich', 50) - 0.1, T1); popPill('FULL-BODIED', 540, 450, 54, C.ink, '#fff', t, wt('full-bodied') - 0.1, T1);
    popPill('SILKY TEXTURE', 540, 570, 54, C.gold, C.ink, t, wt('silky') - 0.1, T1); }
  if (at(59.8)) { popPill('GRIND COARSE', 540, 330, 62, C.coffee, '#fff', t, T0 + 0.1, T1); popPill('like sea salt', 540, 1250, 50, '#fff', C.ink, t, wt('sea') - 0.15, T1); }
  if (at(66.2)) { popPill('POUR ALL THE WATER', 540, 330, 54, '#3A86B8', '#fff', t, T0 + 0.05, T1);
    const ts = wt('start', 66) - 0.15; if (t > ts) { const a = eBack(P(t, ts, 0.4)); ctx.save(); ctx.translate(540, 600); ctx.scale(a, a); const p = P(t, ts + 0.3, 1.6); const sec = Math.round(240 * (1 - p)); timerDial(0, 0, 140, 1 - p, `${Math.floor(sec / 60)}:${String(sec % 60).padStart(2, '0')}`, GREEN); ctx.restore(); } }
  if (at(76.7)) { popPill('PRESS SLOWLY', 540, 330, 62, C.teal, '#fff', t, T0 + 0.05, T1); popPill('JUST TO THE TOP', 540, 450, 50, '#fff', C.ink, t, wt('top', 77) - 0.2, T1); stamp("DON'T FORCE IT", 540, 1230, 54, '#D62E2E', t, wt('force') - 0.25, -0.05); }
  if (at(80.9)) popPill('POUR IT ALL OUT', 540, 330, 62, C.orange, '#fff', t, T0 + 0.05, T1);
  if (at(98.77)) { popPill('POUR IT INTO A CUP', 540, 330, 54, GREEN, '#fff', t, T0 + 0.05, T1); popPill('OR A CARAFE', 540, 450, 50, '#fff', C.ink, t, wt('carafe') - 0.3, T1); }
  if (at(100.7)) { popPill('CHEAP', 300, 330, 60, C.orange, '#fff', t, wt('cheap') - 0.1, T1); popPill('SIMPLE', 760, 330, 60, C.teal, '#fff', t, wt('simple', 100) - 0.1, T1); popPill('NO PAPER FILTERS', 540, 460, 54, C.ink, '#fff', t, wt('paper', 100) - 0.15, T1); }
  if (at(104.73)) { popPill('ONE SMALL JUG', 540, 330, 58, C.coffee, '#fff', t, T0 + 0.05, T1); popPill('BIG, BOLD CUP', 540, 450, 62, C.orange, '#fff', t, wt('bold') - 0.3, T1); }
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
