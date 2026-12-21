window.drawThumb = () => {
  // split background
  const gA = ctx.createLinearGradient(0, 0, 0, H); gA.addColorStop(0, '#2F6B3E'); gA.addColorStop(1, '#173A22');
  const gR = ctx.createLinearGradient(0, 0, 0, H); gR.addColorStop(0, '#8B3A1E'); gR.addColorStop(1, '#3A140A');
  ctx.save(); ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(600, 0); ctx.lineTo(480, H); ctx.lineTo(0, H); ctx.closePath(); ctx.fillStyle = gA; ctx.fill(); ctx.restore();
  ctx.save(); ctx.beginPath(); ctx.moveTo(600, 0); ctx.lineTo(W, 0); ctx.lineTo(W, H); ctx.lineTo(480, H); ctx.closePath(); ctx.fillStyle = gR; ctx.fill(); ctx.restore();
  for (let i = 0; i < 26; i++) bean(rnd(i) * W, rnd(i + 40) * H, 26 + rnd(i + 7) * 20, rnd(i + 3) * 6, 'rgba(255,255,255,0.06)');
  // headline
  ctx.save(); ctx.translate(540, 0); ctx.rotate(-0.03);
  text('WHICH COFFEE', 0, 190, 84, '#fff', 800, 'center', '#000', 16);
  const gg = ctx.createLinearGradient(0, 260, 0, 400); gg.addColorStop(0, '#FFE680'); gg.addColorStop(1, '#F29A2E');
  ctx.font = '800 128px P'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round'; ctx.strokeStyle = '#000'; ctx.lineWidth = 24;
  ctx.strokeText('IS BETTER?', 0, 320); ctx.fillStyle = gg; ctx.fillText('IS BETTER?', 0, 320); ctx.restore();
  // photos
  ctx.save(); ctx.translate(290, 820); ctx.rotate(-0.06); photo(IMG.arabica, 0, 0, 470, 470, 1.25, 1); ctx.restore();
  ctx.save(); ctx.translate(800, 900); ctx.rotate(0.06); photo(IMG.robusta, 0, 0, 470, 470, 1.25, 1); ctx.restore();
  // names
  ctx.save(); ctx.translate(285, 1170); ctx.rotate(-0.05); ctx.fillStyle = '#fff'; rr(-235, -70, 470, 140, 30); ctx.fill(); text('ARABICA', 0, 6, 92, '#2F6B3E'); ctx.restore();
  ctx.save(); ctx.translate(800, 1250); ctx.rotate(0.05); ctx.fillStyle = '#fff'; rr(-240, -70, 480, 140, 30); ctx.fill(); text('ROBUSTA', 0, 6, 92, '#8B3A1E'); ctx.restore();
  // VS burst
  ctx.save(); ctx.translate(545, 1000); ctx.rotate(0.1); ctx.fillStyle = '#F2B33D'; ctx.beginPath(); for (let j = 0; j < 24; j++) { const r = j % 2 ? 110 : 145, an = j / 24 * Math.PI * 2; ctx.lineTo(Math.cos(an) * r, Math.sin(an) * r); } ctx.fill();
  ctx.strokeStyle = '#000'; ctx.lineWidth = 6; ctx.stroke(); text('VS', 0, 6, 110, '#1A0D07'); ctx.restore();
  // badges
  ctx.save(); ctx.translate(860, 560); ctx.rotate(0.12); ctx.fillStyle = '#E8322B'; rr(-160, -60, 320, 120, 26); ctx.fill(); text('2× CAFFEINE', 0, 4, 44, '#fff'); ctx.restore();
  ctx.save(); ctx.translate(230, 1360); ctx.rotate(-0.05); pill('SWEET & BRIGHT', 0, 0, 40, '#fff', '#2F6B3E'); ctx.restore();
  ctx.save(); ctx.translate(840, 1420); ctx.rotate(0.05); pill('STRONG & BOLD', 0, 0, 40, '#fff', '#8B3A1E'); ctx.restore();
  // creator
  const bb = ctx.createLinearGradient(0, 1450, 0, H); bb.addColorStop(0, 'rgba(0,0,0,0)'); bb.addColorStop(1, 'rgba(0,0,0,0.75)'); ctx.fillStyle = bb; ctx.fillRect(0, 1450, W, H - 1450);
  ctx.save(); ctx.translate(540, 1640);
  ctx.fillStyle = '#F2B33D'; ctx.beginPath(); ctx.arc(0, 0, 130, 0, 7); ctx.fill(); ctx.save(); ctx.beginPath(); ctx.arc(0, 0, 119, 0, 7); ctx.clip();
  const pr = IMG.profile, s2 = 238 / Math.min(pr.width, pr.height); ctx.drawImage(pr, -pr.width * s2 / 2, -pr.height * s2 / 2, pr.width * s2, pr.height * s2); ctx.restore();
  pill('@barista.sunil', 0, 150, 36, '#fff', '#2B1B14'); text('YouTube · Coffeezone71', 0, 212, 32, '#FFD7A8', 700); ctx.restore();
  ctx.fillStyle = '#F2B33D'; ctx.fillRect(0, 1890, W, 30);
};
