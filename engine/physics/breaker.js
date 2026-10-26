// physics breaker: "escalating attempts at the core". Concentric layers of coloured segments guard a glowing core.
// A ball is launched again and again; every attempt is faster (label "SPEED x") and breaks wider holes / pierces more layers, so damage
// accumulates until it finally reaches the core. Each ring hit plays a note; big breaks shatter. After the win everything re-forms (loop).
// spec.params: layers, segs, r0, dr, thick, ballR, speed0, speedGrow, maxSpeed, bounces, reach, cy, coreR, banner,
//   spin (rad/frame, layers turn in alternating directions), hueBase + hueSpan + hueStep (palette), coreHue
(function () {
  const E = window.Engine, W = E.W, H = E.H, TAU = Math.PI * 2;
  const PENTA = [0, 2, 4, 7, 9];

  E.physics.breaker = {
    create(spec, E) {
      const P = Object.assign({ layers: 7, segs: 60, r0: 150, dr: 62, thick: 34, ballR: 14, speed0: 3, speedGrow: 1.16, maxSpeed: 34, bounces: 5,
        reach: 0.55, pierceDiv: 11, spin: 0, hueBase: 0, hueSpan: 360, hueStep: 18, coreHue: 330, cy: H / 2 + 20, coreR: 46, maxAttemptFrames: 330, winHold: 180, resetFrames: 60, banner: 'REACHED THE CORE!' }, spec.params);
      const cx = W / 2, cy = P.cy, rng = E.rng, theme = E.themes[spec.theme];
      const rOf = i => P.r0 + i * P.dr, arena = rOf(P.layers - 1) + 120, segA = TAU / P.segs;
      let alive, ball, trail, parts, speed, attempt, hits, totalHits, pierce, attemptF, state, stateF, winFrame = null, pulse = 0, lastBreak = 0;

      function launch() {                                           // fire from the outer wall toward a random point near the core
        const a = rng() * TAU, tx = cx + (rng() - 0.5) * P.r0, ty = cy + (rng() - 0.5) * P.r0;
        const sx = cx + Math.cos(a) * (arena - 30), sy = cy + Math.sin(a) * (arena - 30), dx = tx - sx, dy = ty - sy, d = Math.hypot(dx, dy);
        ball = { x: sx, y: sy, vx: dx / d * speed, vy: dy / d * speed }; trail = []; hits = 0; attemptF = 0; pierce = Math.floor(speed / P.pierceDiv);
      }
      function reset() {
        alive = Array.from({ length: P.layers }, () => new Array(P.segs).fill(true)); parts = [];
        speed = P.speed0; attempt = 1; totalHits = 0; state = 'play'; stateF = 0; launch();
      }
      const hue = (i, s) => (P.hueBase + s / P.segs * P.hueSpan + i * P.hueStep) % 360;
      const off = i => P.spin * pulse * (i % 2 ? 1 : -1);                 // angle each layer has turned by
      function burst(x, y, n, h, v) {
        for (let k = 0; k < n; k++) { const a = rng() * TAU, s = v * (0.4 + rng() * 0.7); parts.push({ x, y, vx: Math.cos(a) * s, vy: Math.sin(a) * s, life: 34, max: 34, h, s: 3 + rng() * 4 }); }
      }
      function nextAttempt() { attempt++; speed = Math.min(P.maxSpeed, speed * P.speedGrow); launch(); }

      function collide() {
        const dx = ball.x - cx, dy = ball.y - cy, d = Math.hypot(dx, dy), nx = dx / d, ny = dy / d;
        if (d + P.ballR > arena) {                                  // outer wall: reflect inward
          const vn = ball.vx * nx + ball.vy * ny; if (vn > 0) { ball.vx -= 2 * vn * nx; ball.vy -= 2 * vn * ny; }
          ball.x = cx + nx * (arena - P.ballR); ball.y = cy + ny * (arena - P.ballR); return;
        }
        if (d < P.coreR + P.ballR * 0.5) { state = 'win'; stateF = 0; if (winFrame === null) winFrame = E.frame; E.sfx('win', 0); burst(cx, cy, 140, 50, 12); return; }
        const ang = (Math.atan2(dy, dx) + TAU) % TAU;
        for (let i = 0; i < P.layers; i++) {
          if (Math.abs(d - rOf(i)) > P.thick / 2 + P.ballR * 0.6) continue;
          const seg = Math.floor((((ang - off(i)) % TAU + TAU) % TAU) / segA); if (!alive[i][seg]) continue;
          const half = Math.max(0, Math.floor(P.reach * speed / 2.2));   // faster ball = wider hole
          for (let k = -half; k <= half; k++) alive[i][(seg + k + P.segs * 4) % P.segs] = false;
          burst(ball.x, ball.y, 6 + half * 3, hue(i, seg), 3 + speed * 0.25);
          hits++; totalHits++;
          E.sfx('note', 55 + PENTA[totalHits % 5] + 12 * Math.min(2, Math.floor(attempt / 7)));
          if (half >= 3 && totalHits - lastBreak > 2) { lastBreak = totalHits; E.sfx('shatter', 0); }
          if (pierce > 0) pierce--;                                  // strong enough to punch straight through this layer
          else { const vn = ball.vx * nx + ball.vy * ny; ball.vx -= 2 * vn * nx; ball.vy -= 2 * vn * ny; ball.x += nx * Math.sign(vn) * -2; ball.y += ny * Math.sign(vn) * -2; }
          return;
        }
      }

      reset();
      return {
        update() {
          pulse++;
          if (state === 'play') {
            attemptF++;
            for (let s = 0; s < 4; s++) { ball.x += ball.vx / 4; ball.y += ball.vy / 4; if (state === 'play') collide(); }
            trail.push([ball.x, ball.y]); if (trail.length > 14) trail.shift();
            if (state === 'play' && (hits >= P.bounces || attemptF > P.maxAttemptFrames)) nextAttempt();
          } else if (state === 'win') { if (++stateF > P.winHold) { reset(); state = 'reform'; stateF = 0; } }
          else if (++stateF >= P.resetFrames) state = 'play';
          parts.forEach(p => { p.x += p.vx; p.y += p.vy; p.vy += 0.12; p.life--; }); parts = parts.filter(p => p.life > 0);
        },

        draw(ctx) {
          const fade = state === 'reform' ? stateF / P.resetFrames : 1;
          ctx.save(); ctx.globalAlpha = fade;
          ctx.strokeStyle = 'rgba(255,255,255,0.14)'; ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(cx, cy, arena, 0, TAU); ctx.stroke();
          ctx.lineWidth = P.thick; ctx.lineCap = 'butt';
          for (let i = 0; i < P.layers; i++) for (let s = 0; s < P.segs; s++) {
            if (!alive[i][s]) continue;
            ctx.strokeStyle = `hsl(${hue(i, s)},85%,${52 + i * 1.5}%)`;
            ctx.beginPath(); ctx.arc(cx, cy, rOf(i), s * segA + off(i) + 0.012, (s + 1) * segA + off(i) - 0.012); ctx.stroke();
          }
          const g = ctx.createRadialGradient(cx, cy, 2, cx, cy, P.coreR * (1.6 + 0.12 * Math.sin(pulse / 8)));   // the goal: a pulsing hot core
          g.addColorStop(0, '#fff'); g.addColorStop(0.35, `hsl(${P.coreHue},100%,68%)`); g.addColorStop(1, `hsla(${P.coreHue},100%,68%,0)`);
          ctx.fillStyle = g; ctx.beginPath(); ctx.arc(cx, cy, P.coreR * 1.7, 0, TAU); ctx.fill();
          ctx.strokeStyle = '#fff'; ctx.lineWidth = 4; ctx.beginPath(); ctx.arc(cx, cy, P.coreR, 0, TAU); ctx.stroke();
          trail.forEach(([x, y], i) => { ctx.fillStyle = `rgba(255,255,255,${(i / trail.length) * 0.35})`; ctx.beginPath(); ctx.arc(x, y, P.ballR * (0.35 + 0.65 * i / trail.length), 0, TAU); ctx.fill(); });
          ctx.save(); ctx.shadowBlur = 30; ctx.shadowColor = '#fff'; ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(ball.x, ball.y, P.ballR, 0, TAU); ctx.fill(); ctx.restore();
          parts.forEach(p => { ctx.globalAlpha = fade * Math.max(p.life / p.max, 0); ctx.fillStyle = `hsl(${p.h},90%,62%)`; ctx.fillRect(p.x - p.s / 2, p.y - p.s / 2, p.s, p.s); });
          ctx.restore();
          if (state === 'win') theme.drawBanner(ctx, E, P.banner, `ATTEMPT ${attempt}`, Math.min(stateF / 10, 1));
        },

        hud: () => ({ title: spec.title.toUpperCase(), accent: `hsl(${(attempt * 37) % 360},90%,66%)`,
          stat1: state === 'win' ? 'CORE REACHED' : `SPEED ${speed.toFixed(1)}`, stat2: `ATTEMPT ${attempt}  ·  ${alive.reduce((n, l) => n + l.filter(Boolean).length, 0)} TILES LEFT` }),
        debug: () => ({ hits: totalHits, attempt, speed, state, winFrame, winSec: winFrame === null ? null : winFrame / 60, outside: 0, nan: !isFinite(ball.x + ball.y + ball.vx + ball.vy) })
      };
    }
  };
})();
