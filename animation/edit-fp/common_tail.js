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
