// physics focus: ONE CURVED MIRROR. Balls fall straight down onto a parabola, all pass through its focus at the same instant, bounce on the other side and return
// to the top line together. Exact geometry: line -> mirror -> focus has the same length for every ball (the definition of a parabola).
// A ball starting at x lands back at -4p^2/x, so |x| is kept between 2p/ratio and 2p*ratio and the set maps onto itself.
// spec.params: p (focus height), top (start line above the vertex), vy (screen y of the vertex), half (widest |x|), trip (frames per round), gap (frames between waves), waves [counts]
(function () {
  const E = window.Engine, W = E.W, TAU = Math.PI * 2, PENTA = [0, 2, 4, 7, 9];
  E.physics.focus = {
    create(spec, E) {
      const P = Object.assign({ p: 150, top: 860, vy: 1380, half: 470, trip: 144, gap: 130, waves: [1, 2, 4, 8, 16, 32, 64] }, spec.params);
      const theme = E.themes[spec.theme], cx = W / 2, mid = 2 * P.p, ratio = P.half / mid, total = 2 * (P.top + P.p), speed = total / P.trip;
      const curve = x => x * x / (4 * P.p), at = (x, y) => [cx + x, P.vy - y];
      const balls = [];
      P.waves.forEach((c, w) => {
        const per = Math.ceil(c / 2);
        for (let j = 0; j < c; j++) {
          const u = c < 3 ? 0.6 : -1 + 2 * (Math.floor(j / 2) + 0.5) / per, x = (j % 2 ? 1 : -1) * mid * Math.pow(ratio, u), x2 = -4 * P.p * P.p / x;
          const pts = [at(x, P.top), at(x, curve(x)), at(0, P.p), at(x2, curve(x2)), at(x2, P.top)];
          const lens = pts.slice(1).map((q, i) => Math.hypot(q[0] - pts[i][0], q[1] - pts[i][1]));
          balls.push({ w, t0: w * P.gap, pts, lens, hue: 150 + (Math.abs(u) + (x > 0 ? 0 : 1)) * 105, rank: Math.round((u + 1) * 5), r: c > 16 ? 9 : 14 });
        }
      });
      const err = Math.max(...balls.map(b => Math.abs(b.lens.reduce((s, l) => s + l, 0) - total)));
      const pos = (b, s) => { let i = 0; while (i < 3 && s > b.lens[i]) s -= b.lens[i++]; const k = Math.min(s / b.lens[i], 1), a = b.pts[i], z = b.pts[i + 1]; return [a[0] + (z[0] - a[0]) * k, a[1] + (z[1] - a[1]) * k]; };
      function path(ctx, b, from, to) {
        ctx.beginPath(); ctx.moveTo(...pos(b, from)); let d = 0;
        for (let i = 0; i < 3; i++) { d += b.lens[i]; if (d > from && d < to) ctx.lineTo(...b.pts[i + 1]); }
        ctx.lineTo(...pos(b, to)); ctx.stroke();
      }
      let f = 0, started = 0, meets = 0, flash = 0, winFrame = null, lastNote = -9;
      const last = P.waves.length - 1;
      return {
        update() {
          f++; flash *= 0.9;
          balls.forEach(b => {
            const a = f - b.t0, s = a * speed, prev = s - speed;
            if (a === 1) started++;
            if (prev < b.lens[0] && s >= b.lens[0] && f - lastNote >= 2) { lastNote = f; E.sfx('note', 55 + PENTA[b.rank % 5] + 12 * Math.floor(b.rank / 5)); }
          });
          P.waves.forEach((c, w) => {
            const a = f - w * P.gap;
            if (a === Math.ceil(P.trip / 2)) { meets += c; flash = 1; E.sfx('shatter', 0); }
            if (a === P.trip) { if (w === last) { winFrame = E.frame; E.sfx('win', 0); } else E.sfx('note', 79); }
          });
        },
        draw(ctx) {
          const keep = Math.max(0, Math.min(1, (spec.duration * 60 - f) / 30)), [fx, fy] = at(0, P.p);
          ctx.save(); ctx.lineJoin = 'round'; ctx.lineCap = 'round';
          ctx.strokeStyle = 'rgba(255,255,255,0.18)'; ctx.lineWidth = 3; ctx.setLineDash([10, 14]); ctx.beginPath(); ctx.moveTo(cx - P.half - 20, P.vy - P.top); ctx.lineTo(cx + P.half + 20, P.vy - P.top); ctx.stroke(); ctx.setLineDash([]);
          balls.forEach(b => {
            const a = f - b.t0; if (a <= 0) return;
            ctx.strokeStyle = `hsl(${b.hue},95%,65%)`; ctx.lineWidth = 2; ctx.globalAlpha = (a > P.trip ? 0.10 : 0.30) * keep; path(ctx, b, 0, Math.min(a * speed, total));
          });
          ctx.globalAlpha = 1; ctx.strokeStyle = '#9ff7ff'; ctx.lineWidth = 12; ctx.shadowBlur = 30; ctx.shadowColor = '#35e0ff'; ctx.beginPath();
          for (let x = -P.half - 25; x <= P.half + 25; x += 10) { const q = at(x, curve(x)); x === -P.half - 25 ? ctx.moveTo(...q) : ctx.lineTo(...q); }
          ctx.stroke();
          ctx.shadowBlur = 20 + 60 * flash; ctx.shadowColor = '#fff3b0'; ctx.strokeStyle = '#FFD166'; ctx.lineWidth = 5; ctx.beginPath(); ctx.arc(fx, fy, 20, 0, TAU); ctx.stroke(); ctx.shadowBlur = 0;
          balls.forEach(b => {
            const a = f - b.t0; if (a < 0 || (a > P.trip && (b.w !== last))) return;
            const s = Math.min(a * speed, total), c = `hsl(${b.hue},95%,68%)`;
            if (a <= P.trip) { ctx.strokeStyle = c; ctx.globalAlpha = 0.75; ctx.lineWidth = b.r; path(ctx, b, Math.max(0, s - 90), s); }
            ctx.globalAlpha = a > P.trip ? keep : 1; ctx.fillStyle = c; ctx.shadowBlur = 16; ctx.shadowColor = c; ctx.beginPath(); ctx.arc(...pos(b, s), b.r, 0, TAU); ctx.fill(); ctx.shadowBlur = 0;
          });
          if (flash > 0.03) { ctx.globalAlpha = flash; ctx.strokeStyle = '#fff'; ctx.lineWidth = 8 * flash; ctx.beginPath(); ctx.arc(fx, fy, 25 + 150 * (1 - flash), 0, TAU); ctx.stroke(); ctx.fillStyle = '#fff'; ctx.shadowBlur = 80; ctx.shadowColor = '#fff3b0'; ctx.beginPath(); ctx.arc(fx, fy, 38 * flash, 0, TAU); ctx.fill(); }
          ctx.restore();
          if (winFrame !== null) theme.drawBanner(ctx, E, 'ALL BACK!', `${balls.length} BALLS, ONE SPOT`, Math.min((E.frame - winFrame) / 20, 1));
        },
        hud: () => ({ title: spec.title.toUpperCase(), accent: '#FFD166', stat1: `${started} ${started === 1 ? 'BALL' : 'BALLS'}`, stat2: `${meets} THROUGH THE SPOT` }),
        debug: () => ({ f, started, meets, winFrame, winSec: winFrame === null ? null : winFrame / 60, pathError: err, outside: 0, nan: !(err < 0.001) })
      };
    }
  };
})();
