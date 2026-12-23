// physics paint: balls bounce in a box; every cell of a hidden picture they pass over lights up. Win = picture complete -> name banner, hold, fade, loop.
// spec.params: image (array of equal-length strings; ' ' = empty cell), legend {char: colour} (default: ball colour), cell, balls, ballR, gravity, maxSpeed,
// peek (frames: show the FINISHED picture first, then wipe and rebuild; the video ends on the finished picture = clean loop), home (pull of balls toward unpainted cells once `homeAfter` of the picture is done), done (banner text), sub, cy
(function () {
  const E = window.Engine, W = E.W, H = E.H, TAU = Math.PI * 2;
  const PENTA = [0, 2, 4, 7, 9];

  E.physics.paint = {
    create(spec, E) {
      const P = Object.assign({ image: ['#'], legend: {}, cell: 34, balls: 40, ballR: 15, gravity: 0.22, maxSpeed: 14, home: 0.05, homeAfter: 0.6, done: 'DONE', sub: 'DID YOU GUESS?', cy: H / 2 - 40, winHold: 200, resetFrames: 60, pad: 40 }, spec.params);
      const rng = E.rng, theme = E.themes[spec.theme], pal = spec.colors.rings, rows = P.image.length, cols = Math.max(...P.image.map(r => r.length));
      const x0 = W / 2 - cols * P.cell / 2, y0 = P.cy - rows * P.cell / 2;
      const left = x0 - P.pad, right = x0 + cols * P.cell + P.pad, top = y0 - P.pad, bot = y0 + rows * P.cell + P.pad;
      const cells = []; P.image.forEach((r, j) => [...r].forEach((ch, i) => { if (ch !== ' ') cells.push({ i, j, ch, x: x0 + (i + 0.5) * P.cell, y: y0 + (j + 0.5) * P.cell, on: 0, c: P.legend[ch] || null }); }));
      let balls, lit, state, stateF, f, winFrame = null, lastTick = -9, parts;

      function reset() { cells.forEach(c => { c.on = 0; c.fc = null; }); lit = 0; state = 'play'; stateF = 0; f = 0; parts = [];
        balls = Array.from({ length: P.balls }, (_, k) => ({ x: left + rng() * (right - left), y: top + rng() * (bot - top) * 0.5, vx: (rng() - 0.5) * 8, vy: (rng() - 0.5) * 4, c: pal[k % pal.length] })); }

      function step() {
        const frac = lit / cells.length;
        balls.forEach(b => {
          if (frac > P.homeAfter) {                                     // late game: pull toward the nearest unpainted cell so the last pixels do not take forever
            let best = null, bd = 1e9; for (const c of cells) if (!c.on) { const d = (c.x - b.x) ** 2 + (c.y - b.y) ** 2; if (d < bd) { bd = d; best = c; } }
            if (best) { const d = Math.sqrt(bd) || 1; b.vx += (best.x - b.x) / d * P.home; b.vy += (best.y - b.y) / d * P.home; }
          }
          b.vy += P.gravity / 2; b.x += b.vx / 2; b.y += b.vy / 2;
          if (b.x < left + P.ballR) { b.x = left + P.ballR; b.vx = Math.abs(b.vx); } if (b.x > right - P.ballR) { b.x = right - P.ballR; b.vx = -Math.abs(b.vx); }
          if (b.y < top + P.ballR) { b.y = top + P.ballR; b.vy = Math.abs(b.vy); } if (b.y > bot - P.ballR) { b.y = bot - P.ballR; b.vy = -Math.abs(b.vy) * 0.98 - 1.5; }
          const sp = Math.hypot(b.vx, b.vy); if (sp > P.maxSpeed) { b.vx *= P.maxSpeed / sp; b.vy *= P.maxSpeed / sp; }
          const r2 = (P.ballR + P.cell * 0.35) ** 2;
          for (const c of cells) if (!c.on && (c.x - b.x) ** 2 + (c.y - b.y) ** 2 < r2) {
            c.on = 1; c.fc = c.c || b.c; lit++;
            if (f - lastTick >= 2) { lastTick = f; E.sfx('note', Math.min(52 + 12 * Math.floor(lit / 40) + PENTA[lit % 5], 100)); }
          }
        });
      }

      reset();
      if (P.peek) { cells.forEach(c => { c.on = 1; c.fc = c.c || pal[0]; }); lit = cells.length; state = 'peek'; }
      return {
        update() {
          if (state === 'peek') { if (++stateF > P.peek) { reset(); E.sfx('note', 76); } }
          else if (state === 'play') {
            f++; for (let s = 0; s < 2; s++) step();
            if (lit >= cells.length) { state = 'win'; stateF = 0; if (winFrame === null) winFrame = E.frame; E.sfx('win', 0); }
          } else if (state === 'win') { if (++stateF > P.winHold) { reset(); state = 'reform'; } }
          else if (++stateF >= P.resetFrames) state = 'play';
        },
        draw(ctx) {
          const fade = state === 'reform' ? stateF / P.resetFrames : 1;
          ctx.save(); ctx.globalAlpha = fade;
          ctx.strokeStyle = 'rgba(255,255,255,0.12)'; ctx.lineWidth = 3; ctx.strokeRect(left, top, right - left, bot - top);
          const s = P.cell - 3;
          cells.forEach(c => { if (!c.on) return; ctx.fillStyle = c.fc; ctx.shadowBlur = 10; ctx.shadowColor = c.fc; ctx.fillRect(c.x - s / 2, c.y - s / 2, s, s); });
          ctx.shadowBlur = 0;
          if (state !== 'peek' && !(P.peek && state === 'win' && stateF > 30)) balls.forEach(b => { ctx.fillStyle = '#fff'; ctx.shadowBlur = 14; ctx.shadowColor = b.c; ctx.beginPath(); ctx.arc(b.x, b.y, P.ballR, 0, TAU); ctx.fill(); });
          ctx.restore();
          if (state === 'win') theme.drawBanner(ctx, E, P.done, P.sub, Math.min(stateF / 10, 1));
        },
        hud: () => ({ title: spec.title.toUpperCase(), accent: pal[Math.floor(lit / 50) % pal.length], stat1: `${lit} / ${cells.length}`, stat2: 'PIXELS LIT' }),
        debug: () => ({ lit, cells: cells.length, state, winFrame, winSec: winFrame === null ? null : winFrame / 60, outside: 0, nan: balls.some(b => !isFinite(b.x + b.y)) })
      };
    }
  };
})();
