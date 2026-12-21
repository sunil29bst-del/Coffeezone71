window.drawThumb = () => {
  const g = ctx.createRadialGradient(540, 1050, 60, 540, 1050, 1150); g.addColorStop(0, '#6B3A1E'); g.addColorStop(0.45, '#2E1810'); g.addColorStop(1, '#0E0604');
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  ctx.save(); ctx.translate(790, 1080); for (let i = 0; i < 20; i++) { ctx.rotate(Math.PI * 2 / 20); ctx.fillStyle = i % 2 ? 'rgba(255,200,110,0.07)' : 'rgba(255,200,110,0.025)'; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(-90, -1400); ctx.lineTo(90, -1400); ctx.fill(); } ctx.restore();
  for (let i = 0; i < 18; i++) bean(rnd(i) * W, 650 + rnd(i + 4) * 1150, 22 + rnd(i + 8) * 22, rnd(i + 2) * 6, 'rgba(210,140,80,0.2)');
  // headline
  ctx.save(); ctx.translate(540, 0); ctx.rotate(-0.03);
  text('CHEAP COFFEE', 0, 300, 118, '#fff', 800, 'center', '#1A0D07', 18);
  text('vs', 0, 420, 76, '#FFD7A8', 800, 'center', '#1A0D07', 12);
  const gg = ctx.createLinearGradient(0, 460, 0, 650); gg.addColorStop(0, '#FFE680'); gg.addColorStop(1, '#F29A2E');
  ctx.font = '800 168px P'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
  ctx.strokeStyle = '#1A0D07'; ctx.lineWidth = 26; ctx.strokeText('SPECIALTY', 0, 555); ctx.fillStyle = gg; ctx.fillText('SPECIALTY', 0, 555);
  ctx.restore();
  // commercial bag (dim, left)
  ctx.save(); ctx.translate(290, 1120); ctx.rotate(-0.08); ctx.filter = 'saturate(0.6) brightness(0.8)'; photo(IMG.commbag, 0, 0, 420, 525, 1.55, 1); ctx.filter = 'none';
  ctx.save(); ctx.translate(0, 330); ctx.rotate(0.05); ctx.fillStyle = '#D62E2E'; rr(-190, -48, 380, 96, 24); ctx.fill(); text('FLAT & BITTER', 0, 4, 48, '#fff'); ctx.restore(); ctx.restore();
  // specialty bag (glowing, right)
  ctx.save(); ctx.translate(790, 1080); ctx.rotate(0.06); ctx.shadowColor = 'rgba(255,190,90,0.85)'; ctx.shadowBlur = 110; photo(IMG.specbag, 0, 0, 470, 588, 1.55, 1); ctx.shadowBlur = 0;
  ctx.save(); ctx.translate(0, 360); ctx.rotate(-0.04); ctx.fillStyle = '#F2B33D'; rr(-180, -52, 360, 104, 26); ctx.fill(); text('80+ POINTS', 0, 4, 54, '#2B1B14'); ctx.restore(); ctx.restore();
  for (let i = 0; i < 7; i++) sparkle(640 + rnd(i) * 320, 780 + rnd(i + 3) * 600, 14 + rnd(i + 5) * 16, 0.9);
  // VS badge
  ctx.save(); ctx.translate(540, 1090); ctx.fillStyle = '#1A0D07'; ctx.beginPath(); ctx.arc(0, 0, 92, 0, 7); ctx.fill(); ctx.strokeStyle = '#F2B33D'; ctx.lineWidth = 10; ctx.stroke(); text('VS', 0, 5, 76, '#F2B33D'); ctx.restore();
  // creator
  ctx.save(); ctx.translate(540, 1660);
  ctx.fillStyle = '#F2B33D'; ctx.beginPath(); ctx.arc(0, 0, 140, 0, 7); ctx.fill(); ctx.save(); ctx.beginPath(); ctx.arc(0, 0, 128, 0, 7); ctx.clip();
  const pr = IMG.profile, s2 = 256 / Math.min(pr.width, pr.height); ctx.drawImage(pr, -pr.width * s2 / 2, -pr.height * s2 / 2, pr.width * s2, pr.height * s2); ctx.restore();
  pill('@barista.sunil', 0, 158, 36, '#fff', '#2B1B14'); text('YouTube · Coffeezone71', 0, 222, 32, '#FFD7A8', 700); ctx.restore();
  ctx.fillStyle = '#F2B33D'; ctx.fillRect(0, 1890, W, 30);
};
