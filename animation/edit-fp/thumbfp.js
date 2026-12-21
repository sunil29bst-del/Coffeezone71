window.drawThumb = () => {
  ctx.fillStyle = '#060404'; ctx.fillRect(0, 0, W, H);
  const im = IMG.exploded, s = 1500 / im.height; ctx.save(); ctx.globalAlpha = 0.95; ctx.drawImage(im, 560 - im.width * s / 2, 470, im.width * s, im.height * s); ctx.restore();
  for (const [x0, x1] of [[120, 260], [1000, 860]]) { const h = ctx.createLinearGradient(x0, 0, x1, 0); h.addColorStop(0, 'rgba(6,4,4,1)'); h.addColorStop(1, 'rgba(6,4,4,0)'); ctx.fillStyle = h; ctx.fillRect(Math.min(x0, x1) - (x0 < x1 ? 200 : 0), 0, 140 + 200, H); }
  const bb = ctx.createLinearGradient(0, 1450, 0, 1800); bb.addColorStop(0, 'rgba(6,4,4,0)'); bb.addColorStop(1, 'rgba(6,4,4,0.95)'); ctx.fillStyle = bb; ctx.fillRect(0, 1450, W, 470);
  const g = ctx.createRadialGradient(560, 1150, 100, 560, 1150, 900); g.addColorStop(0, 'rgba(255,150,60,0.22)'); g.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  const v = ctx.createLinearGradient(0, 0, 0, 640); v.addColorStop(0, 'rgba(6,4,4,1)'); v.addColorStop(1, 'rgba(6,4,4,0)'); ctx.fillStyle = v; ctx.fillRect(0, 0, W, 640);
  ctx.save(); ctx.translate(540, 0); ctx.rotate(-0.03);
  text("YOU'RE USING YOUR", 0, 230, 72, '#fff', 800, 'center', '#000', 14);
  const gg = ctx.createLinearGradient(0, 290, 0, 470); gg.addColorStop(0, '#FFE680'); gg.addColorStop(1, '#F29A2E');
  ctx.font = '800 132px P'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round'; ctx.strokeStyle = '#000'; ctx.lineWidth = 24;
  ctx.strokeText('FRENCH PRESS', 0, 380); ctx.fillStyle = gg; ctx.fillText('FRENCH PRESS', 0, 380);
  ctx.restore();
  ctx.save(); ctx.translate(540, 540); ctx.rotate(0.04); ctx.fillStyle = '#E8322B'; rr(-230, -70, 460, 140, 30); ctx.fill(); text('WRONG', 0, 6, 110, '#fff'); ctx.restore();
  // mistakes badge
  ctx.save(); ctx.translate(860, 1060); ctx.rotate(0.12); ctx.fillStyle = '#F2B33D'; ctx.beginPath(); for (let j = 0; j < 24; j++) { const r = j % 2 ? 135 : 160, an = j / 24 * Math.PI * 2; ctx.lineTo(Math.cos(an) * r, Math.sin(an) * r); } ctx.fill();
  text('3', 0, -30, 110, '#1A0D07'); text('MISTAKES', 0, 55, 38, '#1A0D07'); ctx.restore();
  // flags
  ctx.save(); ctx.translate(205, 1000); ctx.rotate(-0.1); card(0, 0, 250, 300, 22); flag('fr', 0, -62, 170, 0.3, 1, false); flag('it', 0, 70, 170, 1.2, 1, false); text('?', 105, -130, 90, '#E8322B', 800, 'center', '#fff', 12); ctx.restore();
  // recipe pill
  ctx.save(); ctx.translate(250, 1330); ctx.rotate(-0.05); pill('+ MY RECIPE', 0, 0, 46, '#fff', '#1A0D07'); ctx.restore();
  // creator
  ctx.save(); ctx.translate(540, 1640);
  ctx.fillStyle = '#F2B33D'; ctx.beginPath(); ctx.arc(0, 0, 130, 0, 7); ctx.fill(); ctx.save(); ctx.beginPath(); ctx.arc(0, 0, 119, 0, 7); ctx.clip();
  const pr = IMG.profile, s2 = 238 / Math.min(pr.width, pr.height); ctx.drawImage(pr, -pr.width * s2 / 2, -pr.height * s2 / 2, pr.width * s2, pr.height * s2); ctx.restore();
  pill('@barista.sunil', 0, 150, 36, '#fff', '#2B1B14'); text('YouTube · Coffeezone71', 0, 212, 32, '#FFD7A8', 700); ctx.restore();
  ctx.fillStyle = '#F2B33D'; ctx.fillRect(0, 1890, W, 30);
};
