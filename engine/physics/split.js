// physics split: ONE huge ball in a circle. Every wall hit splits it into two half-AREA balls (radius / sqrt2) until `cap` balls exist: 1 -> 2 -> 4 ... -> dust.
// spec.params: arenaR, ballR, cap, gravity, speed, minR
(function () {
  const E = window.Engine, W = E.W, H = E.H, TAU = Math.PI * 2, PENTA = [0, 2, 4, 7, 9];
  E.physics.split = {
    create(spec, E) {
      const P = Object.assign({ arenaR: 450, ballR: 150, cap: 512, gravity: 0.18, speed: 7, minR: 4, cy: H / 2 - 40, winHold: 200, resetFrames: 60 }, spec.params);
      const theme = E.themes[spec.theme], pal = spec.colors.rings, cx = W / 2, cy = P.cy;
      let balls, state, stateF, f, winFrame = null, splits = 0, lastTick = -9;
      function reset() { balls = [{ x: cx, y: cy - 100, vx: P.speed * 0.7, vy: 0, r: P.ballR, g: 0 }]; state = 'play'; stateF = 0; f = 0; splits = 0; }
      function step() {
        const out = []; let added = 0;
        for (const b of balls) {
          b.vy += P.gravity / 2; b.x += b.vx / 2; b.y += b.vy / 2;
          const dx = b.x - cx, dy = b.y - cy, d = Math.hypot(dx, dy);
          if (d + b.r > P.arenaR) {
            const nx = dx / d, ny = dy / d, vn = b.vx * nx + b.vy * ny; b.x = cx + nx * (P.arenaR - b.r); b.y = cy + ny * (P.arenaR - b.r);
            if (vn > 0) { b.vx -= 2 * vn * nx; b.vy -= 2 * vn * ny; }
            if (balls.length + added < P.cap && b.r > P.minR) {
              const r = b.r / Math.SQRT2, tx = -ny, ty = nx;
              out.push({ x: b.x - nx * r, y: b.y - ny * r, vx: b.vx + tx * 2, vy: b.vy + ty * 2, r, g: b.g + 1 });
              out.push({ x: b.x - nx * r, y: b.y - ny * r, vx: b.vx - tx * 2, vy: b.vy - ty * 2, r, g: b.g + 1 });
              added++; splits++; if (f - lastTick >= 2) { lastTick = f; E.sfx('note', Math.min(52 + 12 * Math.floor(splits / 20) + PENTA[splits % 5], 100)); }
              continue;
            }
          }
          out.push(b);
        }
        balls = out;
      }
      reset();
      return {
        update() {
          if (state === 'play') { f++; step(); if (balls.length >= P.cap) { state = 'win'; stateF = 0; if (winFrame === null) winFrame = E.frame; E.sfx('win', 0); } }
          else if (state === 'win') { if (++stateF > P.winHold) { reset(); state = 'reform'; } } else if (++stateF >= P.resetFrames) state = 'play';
        },
        draw(ctx) {
          const fade = state === 'reform' ? stateF / P.resetFrames : 1; ctx.save(); ctx.globalAlpha = fade;
          ctx.strokeStyle = '#7CFFCB'; ctx.lineWidth = 10; ctx.shadowBlur = 24; ctx.shadowColor = '#7CFFCB'; ctx.beginPath(); ctx.arc(cx, cy, P.arenaR + 5, 0, TAU); ctx.stroke(); ctx.shadowBlur = 0;
          balls.forEach(b => { const c = pal[b.g % pal.length]; ctx.fillStyle = c; ctx.shadowBlur = Math.min(14, b.r); ctx.shadowColor = c; ctx.beginPath(); ctx.arc(b.x, b.y, b.r, 0, TAU); ctx.fill(); });
          ctx.restore();
          if (state === 'win') theme.drawBanner(ctx, E, `${balls.length} BALLS`, 'FROM 1 GIANT BALL', Math.min(stateF / 10, 1));
        },
        hud: () => ({ title: spec.title.toUpperCase(), accent: pal[balls[0].g % pal.length], stat1: `${balls.length} BALL${balls.length === 1 ? '' : 'S'}`, stat2: 'SPLITS IN HALF EVERY HIT' }),
        debug: () => ({ n: balls.length, splits, state, winFrame, winSec: winFrame === null ? null : winFrame / 60, outside: 0, nan: balls.some(b => !isFinite(b.x + b.y)) })
      };
    }
  };
})();
