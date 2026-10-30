// physics rings: one ball under gravity inside N concentric spinning rings, each with a gap.
// The ball bounces off the innermost ring until the gap lines up, escapes through it, the ring shatters, repeat.
// Every bounce plays the next note of a melody (public-domain Ode to Joy). After the last ring: payoff, then rings re-form
// exactly as at frame 0 so the video loops. spec.params: rings, r0, dr, thick, gapDeg[], spin[], gravity, ballR, cy
(function () {
  const E = window.Engine, W = E.W, H = E.H, TAU = Math.PI * 2;
  const wrap = a => { a %= TAU; if (a > Math.PI) a -= TAU; if (a < -Math.PI) a += TAU; return a; };
  const MELODY = [64, 64, 65, 67, 67, 65, 64, 62, 60, 60, 62, 64, 64, 62, 62];   // Ode to Joy (public domain)
  const mmss = s => `${String(Math.floor(s / 60)).padStart(2, '0')}:${String(Math.floor(s % 60)).padStart(2, '0')}`;

  E.physics.rings = {
    create(spec, E) {
      const P = Object.assign({ rings: 5, r0: 150, dr: 85, thick: 10, gapDeg: [75, 65, 55, 48, 42], spin: [0.011, -0.013, 0.015, -0.017, 0.019],
        gravity: 0.28, ballR: 18, maxSpeed: 15, cy: H / 2, winHold: 180, resetFrames: 60 }, spec.params);
      const cx = W / 2, cy = P.cy, rng = E.rng, theme = E.themes[spec.theme], pal = spec.colors.rings;
      const rings = Array.from({ length: P.rings }, (_, i) => ({
        r: P.r0 + i * P.dr, gapHalf: P.gapDeg[i % P.gapDeg.length] * Math.PI / 360, ang0: rng() * TAU, spin: P.spin[i % P.spin.length], color: pal[i % pal.length], alive: true
      }));
      let ball, trail, parts = [], cur, tr, bounces, state, stateF, winTime, winFrame = null, outside = 0, melodyIdx = 0;

      function reset() {
        cur = 0; tr = 0; bounces = 0; state = 'play'; stateF = 0; trail = []; parts = [];
        rings.forEach(r => r.alive = true);
        ball = { x: cx + (rng() - 0.5) * 60, y: cy - 40, vx: (rng() - 0.5) * 8, vy: -2 };
      }
      const gapAt = r => r.ang0 + r.spin * tr;

      function burst(x, y, n, speed, colors, life, grav = 0.12) {
        for (let i = 0; i < n; i++) { const a = rng() * TAU, v = speed * (0.4 + rng() * 0.6); parts.push({ x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v, life, max: life, c: colors[i % colors.length], g: grav, s: 3 + rng() * 4 }); }
      }
      function shatter(k) {
        const r = rings[k]; r.alive = false; E.sfx('shatter', 0);
        for (let i = 0; i < 56; i++) {                           // fragments along the ring (not across the gap)
          const a = gapAt(r) + r.gapHalf + (TAU - 2 * r.gapHalf) * i / 56, v = 3 + rng() * 5;
          parts.push({ x: cx + Math.cos(a) * r.r, y: cy + Math.sin(a) * r.r, vx: Math.cos(a) * v, vy: Math.sin(a) * v, life: 50, max: 50, c: r.color, g: 0.1, s: 4 + rng() * 5 });
        }
        if (++cur >= P.rings) { state = 'win'; stateF = 0; winTime = tr / 60; if (winFrame === null) winFrame = E.frame; E.sfx('win', 0); burst(ball.x, ball.y, 120, 11, pal, 90, 0.18); }
      }

      function collide() {
        const r = rings[cur], wall = r.r - P.thick / 2;
        const dx = ball.x - cx, dy = ball.y - cy, d = Math.hypot(dx, dy);
        if (d + P.ballR <= wall) return;
        const inGap = Math.abs(wrap(Math.atan2(dy, dx) - gapAt(r))) < r.gapHalf - P.ballR / r.r;
        if (inGap) { if (d - P.ballR > r.r + P.thick / 2) shatter(cur); return; }
        const nx = dx / d, ny = dy / d, vn = ball.vx * nx + ball.vy * ny;
        if (vn > 0) {
          ball.vx -= 2 * vn * nx; ball.vy -= 2 * vn * ny;
          if (vn > 1.5) { { const mel = P.melody || MELODY; E.sfx('note', mel[melodyIdx++ % mel.length] + (P.transpose || 0)); } bounces++; burst(cx + nx * wall, cy + ny * wall, 6, 3, [r.color], 18, 0); }
        }
        if (d + P.ballR > wall) { ball.x = cx + nx * (wall - P.ballR); ball.y = cy + ny * (wall - P.ballR); }
      }

      reset();
      return {
        update() {
          if (state === 'play') {
            tr++;
            for (let s = 0; s < 4; s++) { ball.vy += P.gravity / 4; ball.x += ball.vx / 4; ball.y += ball.vy / 4; if (cur < P.rings) collide(); }
            const sp = Math.hypot(ball.vx, ball.vy); if (sp > P.maxSpeed) { ball.vx *= P.maxSpeed / sp; ball.vy *= P.maxSpeed / sp; }
            trail.push([ball.x, ball.y]); if (trail.length > 16) trail.shift();
            if (Math.hypot(ball.x - cx, ball.y - cy) > rings[P.rings - 1].r + 80 && cur < P.rings) outside++;
          } else if (state === 'win') {
            if (++stateF > P.winHold) { state = 'reform'; stateF = 0; reset(); state = 'reform'; }
          } else if (++stateF >= P.resetFrames) state = 'play';     // reform: rings fade back in, ball waits
          parts.forEach(p => { p.x += p.vx; p.y += p.vy; p.vy += p.g; p.life--; }); parts = parts.filter(p => p.life > 0);
        },

        draw(ctx) {
          const fadeIn = state === 'reform' ? stateF / P.resetFrames : 1;
          rings.forEach((r, i) => {
            if (!r.alive) return;
            const g = gapAt(r), cur_ = i === cur;
            ctx.save(); ctx.globalAlpha = (cur_ ? 1 : 0.55) * fadeIn; ctx.lineCap = 'round';
            ctx.strokeStyle = r.color; ctx.lineWidth = P.thick; ctx.shadowBlur = cur_ ? 28 : 12; ctx.shadowColor = r.color;
            ctx.beginPath(); ctx.arc(cx, cy, r.r, g + r.gapHalf, g + TAU - r.gapHalf); ctx.stroke(); ctx.restore();
          });
          trail.forEach(([x, y], i) => { ctx.fillStyle = `rgba(255,255,255,${(i / trail.length) * 0.25})`; ctx.beginPath(); ctx.arc(x, y, P.ballR * (0.4 + 0.6 * i / trail.length), 0, TAU); ctx.fill(); });
          ctx.save(); ctx.shadowBlur = 30; ctx.shadowColor = '#fff'; ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(ball.x, ball.y, P.ballR, 0, TAU); ctx.fill(); ctx.restore();
          parts.forEach(p => { ctx.globalAlpha = Math.max(p.life / p.max, 0); ctx.fillStyle = p.c; ctx.fillRect(p.x - p.s / 2, p.y - p.s / 2, p.s, p.s); }); ctx.globalAlpha = 1;
          if (state === 'win') theme.drawBanner(ctx, E, 'ESCAPED!', `IN ${mmss(winTime)}`, Math.min(stateF / 10, 1));
        },

        hud: () => ({ title: spec.title.toUpperCase(), accent: pal[Math.min(cur, P.rings - 1) % pal.length],
          stat1: state === 'win' ? 'ALL RINGS BROKEN' : `RING ${Math.min(cur + 1, P.rings)} / ${P.rings}`, stat2: `${bounces} BOUNCES  ·  ${mmss(tr / 60)}` }),
        debug: () => ({ ringsBroken: cur, bounces, state, winFrame, winSec: winFrame === null ? null : winFrame / 60, outside, nan: !isFinite(ball.x + ball.y + ball.vx + ball.vy) })
      };
    }
  };
})();
