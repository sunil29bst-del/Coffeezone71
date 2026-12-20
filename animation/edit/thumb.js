window.drawThumb = () => {
  // dark coffee background with warm glow
  const g = ctx.createRadialGradient(540, 1050, 60, 540, 1050, 1100); g.addColorStop(0, '#6B3A1E'); g.addColorStop(0.45, '#2E1810'); g.addColorStop(1, '#0E0604');
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  // light rays
  ctx.save(); ctx.translate(540, 1050); for (let i = 0; i < 18; i++) { ctx.rotate(Math.PI * 2 / 18); ctx.fillStyle = i % 2 ? 'rgba(255,190,110,0.05)' : 'rgba(255,190,110,0.02)'; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(-90, -1300); ctx.lineTo(90, -1300); ctx.fill(); } ctx.restore();
  // floating beans
  for (let i = 0; i < 16; i++) bean(rnd(i) * W, 250 + rnd(i + 4) * 1500, 22 + rnd(i + 8) * 20, rnd(i + 2) * 6, 'rgba(210,140,80,0.18)');
  // lab flasks
  erlenmeyer(160, 1260, 0.85, 0.55, 'rgba(46,200,180,0.75)', 0.3);
  erlenmeyer(925, 1290, 0.72, 0.45, 'rgba(255,140,60,0.8)', 1.1);
  // big glowing chemex
  const CY = 1190, CS = 0.95;
  ctx.save(); ctx.shadowColor = 'rgba(255,170,80,0.6)'; ctx.shadowBlur = 90; chemex(540, CY, CS, { collar: 1, tie: 1, coffee: 0.5, glow: 1, t: 0.4 }); ctx.restore();
  chemex(540, CY, CS, { collar: 1, tie: 1, coffee: 0.5, glow: 1, t: 0.4 });
  for (let i = 0; i < 8; i++) { ctx.fillStyle = 'rgba(255,255,255,0.75)'; ctx.beginPath(); ctx.arc(150 + rnd(i) * 70, 1150 - rnd(i + 1) * 200, 6 + rnd(i + 2) * 12, 0, 7); ctx.fill(); }
  // red arrow to the air channel
  ctx.save(); ctx.strokeStyle = '#FF3B30'; ctx.fillStyle = '#FF3B30'; ctx.lineWidth = 20; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.moveTo(930, 900); ctx.quadraticCurveTo(900, 1010, 760, 1010); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(715, 1010); ctx.lineTo(775, 965); ctx.lineTo(778, 1055); ctx.closePath(); ctx.fill(); ctx.restore();
  ctx.save(); ctx.translate(890, 845); ctx.rotate(0.08); ctx.fillStyle = '#FF3B30'; rr(-145, -48, 290, 96, 24); ctx.fill(); text('SECRET!', 0, 4, 54, '#fff'); ctx.restore();
  // headline
  ctx.save(); ctx.translate(540, 0); ctx.rotate(-0.025);
  text('THIS COFFEE MAKER', 0, 330, 86, '#fff', 800, 'center', '#1A0D07', 14);
  text('IS SECRETLY A', 0, 430, 64, '#FFD7A8', 800, 'center', '#1A0D07', 12);
  const gg = ctx.createLinearGradient(0, 470, 0, 720); gg.addColorStop(0, '#FFE680'); gg.addColorStop(1, '#F29A2E');
  ctx.font = '800 150px P'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
  ctx.strokeStyle = '#1A0D07'; ctx.lineWidth = 24; ctx.strokeText('CHEMISTRY', 0, 548); ctx.fillStyle = gg; ctx.fillText('CHEMISTRY', 0, 548);
  ctx.strokeText('LAB', -40, 690); ctx.fillText('LAB', -40, 690);
  ctx.font = '120px serif'; ctx.fillText('🧪', 190, 690);
  ctx.restore();
  // inventor photo
  ctx.save(); ctx.translate(215, 1480); ctx.rotate(-0.06);
  ctx.fillStyle = 'rgba(0,0,0,0.4)'; ctx.beginPath(); ctx.arc(8, 14, 170, 0, 7); ctx.fill();
  ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(0, 0, 170, 0, 7); ctx.fill(); ctx.save(); ctx.beginPath(); ctx.arc(0, 0, 158, 0, 7); ctx.clip();
  const pe = IMG.peter, ps = 330 / pe.width; ctx.drawImage(pe, -165, -150, pe.width * ps, pe.height * ps); ctx.restore();
  pill('INVENTOR 1941', 0, 175, 34, C.orange, '#fff'); ctx.restore();
  // creator
  ctx.save(); ctx.translate(880, 1505);
  ctx.fillStyle = '#F2B33D'; ctx.beginPath(); ctx.arc(0, 0, 150, 0, 7); ctx.fill(); ctx.save(); ctx.beginPath(); ctx.arc(0, 0, 138, 0, 7); ctx.clip();
  const pr = IMG.profile, s2 = 276 / pr.width; ctx.drawImage(pr, -138, -138, 276, pr.height * s2); ctx.restore();
  pill('@barista.sunil', 0, 160, 30, '#fff', C.ink); ctx.restore();
};
