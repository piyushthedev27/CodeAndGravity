// physics dominoes: top-down view. N dominoes stand on an outward SPIRAL, each one bigger than the last (1 -> N). The first one is tipped; a falling domino
// starts the next one once its tip reaches it. Bigger dominoes fall slower, so the chain slows to a giant final topple. No balls, no outline.
// spec.params: n, b (spiral gap), lmin, lmax (domino width px), tip (frame the first one is pushed), maxR
(function () {
  const E = window.Engine, W = E.W, H = E.H, PENTA = [0, 2, 4, 7, 9];
  E.physics.dominoes = {
    create(spec, E) {
      const P = Object.assign({ n: 100, b: 17, lmin: 9, lmax: 64, tip: 40, maxR: 450, cy: H / 2 - 40, winHold: 200, resetFrames: 60, fall0: 12, fallK: 0.26 }, spec.params);
      const theme = E.themes[spec.theme], cx = W / 2, cy = P.cy, N = P.n;
      const doms = []; let th = 2.2;
      const sides = P.shape === 'square' ? 4 : P.shape === 'triangle' ? 3 : 0, sq = sides > 0, pw = sides === 3 ? 6 : 8;   // shape: bends the spiral into a rounded square / triangle
      const at = t => { let s = 0; for (let k = 0; k < sides; k++) s += Math.max(0, Math.cos(t - Math.PI / 2 - k * 2 * Math.PI / sides)) ** pw; const r = P.b * t * Math.pow(s, -1 / pw); return [r * Math.cos(t), r * Math.sin(t)]; };
      for (let i = 0; i < N; i++) {                                         // place along r = b*theta, spaced so a falling domino just reaches the next
        const L = P.lmin + (P.lmax - P.lmin) * (i / (N - 1)), Hh = L * 1.15, thick = Math.max(4, L * 0.3), r = P.b * th;
        let x = r * Math.cos(th), y = r * Math.sin(th), tx = P.b * Math.cos(th) - r * Math.sin(th), ty = P.b * Math.sin(th) + r * Math.cos(th);
        if (sq) { [x, y] = at(th); const a = at(th - 0.001), z = at(th + 0.001); tx = z[0] - a[0]; ty = z[1] - a[1]; }
        doms.push({ x, y, ang: Math.atan2(ty, tx), L, Hh, thick, gap: 0.8 * Hh, Tf: P.fall0 + P.fallK * i, hue: (i / N) * 300, t: -1 });
        let s = 0.8 * Hh;
        while (s > 0) { const a = sq && at(th), z = sq && at(th + 0.002), ds = sq ? Math.hypot(z[0] - a[0], z[1] - a[1]) : Math.hypot(P.b, P.b * th) * 0.002; s -= ds; th += 0.002; }
      }
      const rmax = Math.max(...doms.map(d => (sq ? Math.max(Math.abs(d.x), Math.abs(d.y)) : Math.hypot(d.x, d.y)) + d.L / 2)), sc = P.fill ? P.fill / rmax : Math.min(1, P.maxR / rmax);   // fill: scale a short chain UP too (half width in px)
      doms.forEach(d => { d.x *= sc; d.y *= sc; d.L *= sc; d.Hh *= sc; d.thick *= sc; d.gap *= sc; });
      let f, state, stateF, fallen, winFrame = null, lastTick = -9;
      function reset() { doms.forEach(d => { d.t = -1; }); f = 0; state = 'play'; stateF = 0; fallen = 0; }
      const ang = d => Math.PI / 2 * Math.min(1, (d.t / d.Tf) ** 2);
      reset();
      return {
        update() {
          if (state === 'play') {
            f++; if (f === P.tip) doms[0].t = 0;
            for (let i = 0; i < N; i++) {
              const d = doms[i]; if (d.t < 0) continue;
              d.t++;
              if (i + 1 < N && doms[i + 1].t < 0 && d.Hh * Math.sin(ang(d)) >= d.gap) {
                doms[i + 1].t = 0;
                if (f - lastTick >= 2) { lastTick = f; E.sfx('note', Math.min(48 + PENTA[i % 5] + 12 * Math.floor(i / 12), 100)); }
              }
              if (d.t === Math.ceil(d.Tf)) fallen++;
            }
            if (fallen >= N) { state = 'win'; stateF = 0; if (winFrame === null) winFrame = E.frame; E.sfx('win', 0); }
          } else if (state === 'win') { if (++stateF > P.winHold) { reset(); state = 'reform'; } }
          else if (++stateF >= P.resetFrames) state = 'play';
        },
        draw(ctx) {
          const fade = state === 'reform' ? stateF / P.resetFrames : 1;
          ctx.save(); ctx.globalAlpha = fade; ctx.translate(cx, cy);
          for (const d of doms) {
            const a = d.t < 0 ? 0 : ang(d), s = Math.sin(a), len = d.thick + (d.Hh - d.thick) * s;
            ctx.save(); ctx.translate(d.x, d.y); ctx.rotate(d.ang);
            const lit = d.t >= 0, c = lit ? `hsl(${d.hue},90%,${55 + 10 * (1 - s)}%)` : `hsl(${d.hue},40%,78%)`;
            ctx.fillStyle = c; if (lit && d.t < d.Tf + 10) { ctx.shadowBlur = 18; ctx.shadowColor = c; }
            ctx.fillRect(-d.thick / 2, -d.L / 2, len, d.L); ctx.restore();
          }
          ctx.restore();
          if (state === 'win') theme.drawBanner(ctx, E, P.done || `${N} DOMINOES`, 'EACH ONE BIGGER', Math.min(stateF / 10, 1));
        },
        hud: () => ({ title: spec.title.toUpperCase(), accent: `hsl(${(fallen / N) * 300},90%,65%)`, stat1: `${fallen} / ${N}`, stat2: 'DOMINOES FALLEN' }),
        debug: () => ({ fallen, state, winFrame, winSec: winFrame === null ? null : winFrame / 60, outside: 0, nan: doms.some(d => !isFinite(d.x + d.y)) })
      };
    }
  };
})();
