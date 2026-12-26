// physics pendulum: PENDULUM WAVE seen from above. n dots swing across the screen on thin rails; dot i makes (n0+i) swings in one cycle `cyc` seconds, so they drift out of
// phase into waves, spirals and chaos, then all line up again exactly at the end (the loop). Each dot plays a note when it crosses the middle.
// spec.params: n, n0, cyc, amp, dotR, trail
(function () {
  const E = window.Engine, W = E.W, H = E.H, TAU = Math.PI * 2, PENTA = [0, 2, 4, 7, 9];
  E.physics.pendulum = {
    create(spec, E) {
      const P = Object.assign({ n: 21, n0: 10, cyc: 36, amp: 500, dotR: 17, trail: 26, cy: H / 2 - 40, margin: 80, early: 150 }, spec.params);
      const theme = E.themes[spec.theme], n = P.n, cyc = P.cyc * 60, xs = i => P.margin + (W - 2 * P.margin) * i / (n - 1);
      let f = 0, winFrame = null, prev = new Array(n).fill(P.amp), hist = Array.from({ length: n }, () => []), lastTick = -9, crossings = 0;
      const yOf = (i, fr) => P.amp * Math.cos(TAU * (P.n0 + i) * (fr % cyc) / cyc);
      return {
        update() {
          f++;
          for (let i = 0; i < n; i++) {
            const y = yOf(i, f); hist[i].push(y); if (hist[i].length > P.trail) hist[i].shift();
            if (prev[i] * y < 0) { crossings++; if (f - lastTick >= 1) { lastTick = f; E.sfx('note', Math.min(50 + PENTA[i % 5] + 12 * Math.floor(i / 5), 100)); } }
            prev[i] = y;
          }
          if (winFrame === null && f >= cyc - P.early) { winFrame = E.frame; E.sfx('win', 0); }
        },
        draw(ctx) {
          ctx.save(); ctx.translate(0, P.cy);
          ctx.strokeStyle = 'rgba(255,255,255,0.10)'; ctx.lineWidth = 2;
          for (let i = 0; i < n; i++) { ctx.beginPath(); ctx.moveTo(xs(i), -P.amp - 20); ctx.lineTo(xs(i), P.amp + 20); ctx.stroke(); }
          ctx.strokeStyle = 'rgba(255,255,255,0.22)'; ctx.beginPath(); ctx.moveTo(P.margin - 30, 0); ctx.lineTo(W - P.margin + 30, 0); ctx.stroke();
          for (let i = 0; i < n; i++) {
            const c = P.colors ? P.colors[i % P.colors.length] : `hsl(${(i / n) * 300},90%,62%)`, h = hist[i];
            h.forEach((y, k) => { ctx.globalAlpha = (k / h.length) * 0.35; ctx.fillStyle = c; ctx.beginPath(); ctx.arc(xs(i), y, P.dotR * (0.4 + 0.6 * k / h.length), 0, TAU); ctx.fill(); });
            ctx.globalAlpha = 1; ctx.shadowBlur = 20; ctx.shadowColor = c; ctx.fillStyle = c; ctx.beginPath(); ctx.arc(xs(i), h.length ? h[h.length - 1] : P.amp, P.dotR, 0, TAU); ctx.fill(); ctx.shadowBlur = 0;
          }
          ctx.restore();
          if (f > cyc - P.early) theme.drawBanner(ctx, E, 'BACK IN SYNC', `${n} PENDULUMS`, Math.min((f - (cyc - P.early)) / 20, 1));
        },
        hud: () => ({ title: spec.title.toUpperCase(), accent: `hsl(${(f / cyc) * 300},90%,65%)`, stat1: `${n} PENDULUMS`, stat2: `${Math.floor((f % cyc) / 60)}s / ${P.cyc}s` }),
        debug: () => ({ f, crossings, winFrame, winSec: winFrame === null ? null : winFrame / 60, outside: 0, nan: false })
      };
    }
  };
})();
