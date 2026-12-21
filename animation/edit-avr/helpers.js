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

