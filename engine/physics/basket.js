// physics basket: EVERY SHOT SCORES. Launch pads along the floor fire balls in true parabolas through one hoop. Every shot has the same gravity and the same top
// height, so the same flight time: launches `gap` frames apart also arrive `gap` frames apart. Waves grow from 1 ball to many.
// spec.params: pads (per side), air (frames of flight), floor, rim, rise (arc top above the rim), r, near, far, waves [[count, startFrame, gapFrames]]
(function () {
  const E = window.Engine, W = E.W, TAU = Math.PI * 2, PENTA = [0, 2, 4, 7, 9];
  E.physics.basket = {
    create(spec, E) {
      const P = Object.assign({ pads: 10, air: 100, floor: 1400, rim: 700, rise: 260, r: 18, near: 150, far: 480,
        waves: [[1, 0, 0], [2, 80, 12], [4, 150, 10], [8, 230, 7], [12, 320, 5], [20, 430, 4], [40, 570, 3], [60, 760, 3]] }, spec.params);
      const theme = E.themes[spec.theme], cx = W / 2, n = P.pads * 2, up = P.floor - P.rim + P.rise;
      const g = 2 * Math.pow((Math.sqrt(up) + Math.sqrt(P.rise)) / P.air, 2), vy0 = Math.sqrt(2 * g * up);
      const padX = p => cx + (p % 2 ? 1 : -1) * (P.far - (P.far - P.near) * Math.floor(p / 2) / (P.pads - 1)), hue = p => 8 + Math.floor(p / 2) * 300 / P.pads;
      const balls = [];
      P.waves.forEach(([c, t0, gap]) => {
        for (let j = 0; j < c; j++) balls.push({ t0: t0 + j * gap, pad: c <= n ? (Math.floor(Math.floor(j / 2) * P.pads / Math.ceil(c / 2)) % P.pads) * 2 + j % 2 : j % n });
      });
      const pos = (b, a) => [padX(b.pad) + (cx - padX(b.pad)) * a / P.air, P.floor - vy0 * a + g * a * a / 2];
      let f = 0, score = 0, flash = 0, winFrame = null, bad = false;
      const used = new Set();
      function path(ctx, b, from, to) { ctx.beginPath(); for (let a = from; a < to; a += 3) { const [x, y] = pos(b, a); a === from ? ctx.moveTo(x, y) : ctx.lineTo(x, y); } ctx.lineTo(...pos(b, to)); ctx.stroke(); }
      function ball(ctx, x, y, spin) {
        ctx.save(); ctx.translate(x, y); ctx.rotate(spin); ctx.fillStyle = '#ff8a1f'; ctx.shadowBlur = 18; ctx.shadowColor = '#ff8a1f';
        ctx.beginPath(); ctx.arc(0, 0, P.r, 0, TAU); ctx.fill(); ctx.shadowBlur = 0; ctx.strokeStyle = '#3a1604'; ctx.lineWidth = 2.5;
        ctx.beginPath(); ctx.moveTo(-P.r, 0); ctx.lineTo(P.r, 0); ctx.moveTo(0, -P.r); ctx.lineTo(0, P.r); ctx.stroke();
        [-1, 1].forEach(s => { ctx.beginPath(); ctx.arc(s * P.r * 1.35, 0, P.r * 1.05, s > 0 ? 2.25 : -0.9, s > 0 ? 4.03 : 0.9); ctx.stroke(); });
        ctx.restore();
      }
      const rim = (ctx, from, to) => { ctx.strokeStyle = flash > 0.05 ? '#fff3b0' : '#ff5a36'; ctx.lineWidth = 12; ctx.shadowBlur = 16 + 50 * flash; ctx.shadowColor = '#ffb020'; ctx.beginPath(); ctx.ellipse(cx, P.rim, 74, 20, 0, from, to); ctx.stroke(); ctx.shadowBlur = 0; };
      return {
        update() {
          f++; flash *= 0.85;
          balls.forEach(b => {
            const a = f - b.t0;
            if (a === 1) used.add(b.pad);
            if (a === P.air) { score++; flash = 1; const k = Math.floor(b.pad / 2); E.sfx('note', 55 + PENTA[k % 5] + 12 * Math.floor(k / 5)); if (!Number.isFinite(pos(b, a)[1]) || Math.abs(pos(b, a)[1] - P.rim) > 1) bad = true; }
          });
          if (winFrame === null && score === balls.length) { winFrame = E.frame; E.sfx('win', 0); }
        },
        draw(ctx) {
          const keep = Math.max(0, Math.min(1, (spec.duration * 60 - f) / 30));
          ctx.save(); ctx.lineCap = 'round';
          ctx.fillStyle = 'rgba(255,255,255,0.05)'; ctx.strokeStyle = 'rgba(255,255,255,0.45)'; ctx.lineWidth = 6;
          ctx.beginPath(); ctx.rect(cx - 150, P.rim - 190, 300, 170); ctx.fill(); ctx.stroke(); ctx.strokeRect(cx - 55, P.rim - 100, 110, 80);
          used.forEach(p => { ctx.globalAlpha = 0.16 * keep; ctx.strokeStyle = `hsl(${hue(p)},90%,65%)`; ctx.lineWidth = 3; path(ctx, { pad: p }, 0, P.air); });
          for (let p = 0; p < n; p++) { ctx.globalAlpha = used.has(p) ? 0.35 + 0.65 * keep : 0.35; ctx.fillStyle = `hsl(${hue(p)},90%,62%)`; ctx.fillRect(padX(p) - 14, P.floor + P.r + 6, 28, 12); }
          ctx.globalAlpha = 1; rim(ctx, Math.PI, TAU);
          balls.forEach(b => {
            const a = f - b.t0;
            if (a < 0 || a > P.air + 16) return;
            if (a <= P.air) {
              ctx.strokeStyle = `hsl(${hue(b.pad)},95%,66%)`; ctx.globalAlpha = 0.7; ctx.lineWidth = 9; path(ctx, b, Math.max(0, a - 12), a); ctx.globalAlpha = 1;
              ball(ctx, ...pos(b, a), a * 0.12 * (b.pad % 2 ? -1 : 1));
            } else { ctx.globalAlpha = 1 - (a - P.air) / 16; ball(ctx, cx, P.rim + 9 * (a - P.air), a * 0.12); ctx.globalAlpha = 1; }
          });
          ctx.strokeStyle = 'rgba(255,255,255,0.6)'; ctx.lineWidth = 3;
          for (let i = 0; i <= 6; i++) { const x = cx - 70 + i * 140 / 6; ctx.beginPath(); ctx.moveTo(x, P.rim + 14); ctx.lineTo(cx + (x - cx) * 0.55 + (i % 2 ? 12 : -12), P.rim + 100); ctx.stroke(); }
          rim(ctx, 0, Math.PI);
          ctx.restore();
          if (winFrame !== null) theme.drawBanner(ctx, E, `ALL ${balls.length} IN!`, 'NOT ONE MISS', Math.min((E.frame - winFrame) / 20, 1));
        },
        hud: () => ({ title: spec.title.toUpperCase(), accent: '#FFD166', stat1: `SCORE ${score}`, stat2: `${n} LAUNCH PADS` }),
        debug: () => ({ f, score, total: balls.length, winFrame, winSec: winFrame === null ? null : winFrame / 60, outside: 0, nan: bad })
      };
    }
  };
})();
