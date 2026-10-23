// physics plinko: balls drop through a triangle of pegs into bins and stack into a bell curve (Galton board).
// Landing bins are decided by the real peg collisions (seeded tiny jitter on the drop). spec.params: rows, gap, total, dropEvery, ...
// Multiplier mode: params.gates=[{row,mult}], params.start -> `start` balls drop; each ball crossing a gate splits into `mult` balls.
// Total = start * product(mult) (computed, overrides `total`); no bell-curve overlay.
(function () {
  const E = window.Engine, W = E.W, H = E.H, TAU = Math.PI * 2;
  const PENTA = [0, 2, 4, 7, 9];
  const choose = (n, k) => { let r = 1; for (let i = 1; i <= k; i++) r = r * (n - k + i) / i; return r; };

  E.physics.plinko = {
    create(spec, E) {
      const P = Object.assign({ rows: 12, gap: 66, pegR: 7, ballR: 8, gravity: 0.32, rest: 0.5, total: 300, dropEvery: 5, top: 400, floor: 1440, perRow: 4, rowStep: 14, kick: 1.7, winHold: 180, resetFrames: 60 }, spec.params);
      const gates = P.gates || [], toDrop = gates.length ? P.start : P.total;
      if (gates.length) P.total = P.start * gates.reduce((a, g) => a * g.mult, 1);
      const cx = W / 2, rng = E.rng, theme = E.themes[spec.theme], pal = spec.colors.rings, rowH = P.gap * 0.87;
      const pegs = []; for (let r = 0; r < P.rows; r++) for (let k = 0; k <= r; k++) pegs.push({ x: cx + (k - r / 2) * P.gap, y: P.top + r * rowH, row: r });
      const gateY = g => P.top + (g.row + 0.5) * rowH;
      const nBins = P.rows + 1, binX = k => cx + (k - P.rows / 2) * P.gap, binTop = P.top + (P.rows - 1) * rowH + P.gap * 0.55;
      let balls, dropped, landed, stack, state, stateF, winFrame = null, f, lastTick = -9, outside = 0;

      function reset() { balls = []; dropped = 0; landed = 0; stack = new Array(nBins).fill(0); state = 'play'; stateF = 0; f = 0; }
      const kOf = x => Math.max(0, Math.min(nBins - 1, Math.round((x - cx) / P.gap + P.rows / 2)));

      function stepBall(b) {
        if (b.phase === 'fall') {
          for (let s = 0; s < 2; s++) {
            b.vy += P.gravity / 2; b.x += b.vx / 2; b.y += b.vy / 2;
            if (b.gi < gates.length && b.y >= gateY(gates[b.gi])) {              // gate: this ball splits into `mult` balls
              for (let i = 1; i < gates[b.gi].mult; i++) balls.push({ x: b.x, y: b.y, vx: (i % 2 ? 1 : -1) * (0.4 + rng() * 0.8), vy: b.vy * 0.5, phase: 'fall', c: b.c, row: b.row, gi: b.gi + 1 });
              b.gi++; if (f - lastTick >= 3) { lastTick = f; E.sfx('tick', 84 + 3 * b.gi); }
            }
            for (const p of pegs) {
              const dx = b.x - p.x, dy = b.y - p.y, d = Math.hypot(dx, dy), min = P.pegR + P.ballR;
              if (d >= min || d === 0) continue;
              const nx = dx / d, ny = dy / d, vn = b.vx * nx + b.vy * ny;
              b.x = p.x + nx * min; b.y = p.y + ny * min;
              if (vn < 0) {
                if (p.row !== b.row) {                                  // first touch in a row = the fair coin flip of a Galton board:
                  b.row = p.row; b.vx = (rng() < 0.5 ? -1 : 1) * P.kick;  // an unbiased left/right kick, then the ball falls to the next row
                  b.vy = Math.min(b.vy, 1.5) * 0.3;
                } else { b.vx -= (1 + P.rest) * vn * nx * 0.5; b.vy -= (1 + P.rest) * vn * ny * 0.5; } if (f - lastTick >= 3) { lastTick = f; E.sfx('tick', 72 + PENTA[Math.floor(rng() * 5)] + 12 * Math.floor(rng() * 2)); } }
            }
            const half = (P.rows / 2 + 0.5) * P.gap - P.ballR; if (Math.abs(b.x - cx) > half) { b.x = cx + Math.sign(b.x - cx) * half; b.vx *= -0.3; }
            if (b.y > binTop) {                                       // enters a bin: reserve its slot in the stack
              b.k = kOf(b.x); const i = stack[b.k]++; b.phase = 'drop';
              b.tx = binX(b.k) + ((i % P.perRow) - (P.perRow - 1) / 2) * (P.ballR * 2); b.ty = P.floor - P.ballR - Math.floor(i / P.perRow) * P.rowStep;
              break;                                                  // registered once: don't run the 2nd substep as 'fall'
            }
          }
        } else if (b.phase === 'drop') {
          b.x += (b.tx - b.x) * 0.25; b.vy += P.gravity; b.y += b.vy;
          if (b.y >= b.ty) { b.y = b.ty; b.phase = 'rest'; landed++; }
        }
      }

      reset();
      return {
        update() {
          if (state === 'play') {
            f++;
            if (dropped < toDrop && (f - (gates.length ? 1 : 0)) % P.dropEvery === 0) { balls.push({ x: cx + (rng() - 0.5) * 3, y: P.top - 70, vx: (rng() - 0.5) * 0.6, vy: 0, gi: 0, phase: 'fall', c: pal[dropped % pal.length] }); dropped++; }
            balls.forEach(stepBall);
            if (landed >= P.total) { state = 'win'; stateF = 0; if (winFrame === null) winFrame = E.frame; E.sfx('win', 0); }
          } else if (state === 'win') { if (++stateF > P.winHold) { reset(); state = 'reform'; } }
          else if (++stateF >= P.resetFrames) state = 'play';
        },
        draw(ctx) {
          const fade = state === 'reform' ? stateF / P.resetFrames : 1;
          ctx.save(); ctx.globalAlpha = fade;
          ctx.strokeStyle = 'rgba(255,255,255,0.18)'; ctx.lineWidth = 3;                      // bin dividers
          for (let k = 0; k <= nBins; k++) { const x = binX(k) - P.gap / 2; ctx.beginPath(); ctx.moveTo(x, binTop); ctx.lineTo(x, P.floor); ctx.stroke(); }
          ctx.beginPath(); ctx.moveTo(binX(0) - P.gap / 2, P.floor); ctx.lineTo(binX(nBins - 1) + P.gap / 2, P.floor); ctx.stroke();
          ctx.fillStyle = 'rgba(255,255,255,0.8)'; ctx.shadowBlur = 8; ctx.shadowColor = '#fff';
          pegs.forEach(p => { ctx.beginPath(); ctx.arc(p.x, p.y, P.pegR, 0, TAU); ctx.fill(); });
          ctx.shadowBlur = 0;
          balls.forEach(b => { ctx.fillStyle = b.c; ctx.beginPath(); ctx.arc(b.x, b.y, P.ballR, 0, TAU); ctx.fill(); });
          gates.forEach(g => {                                                                  // gate lines with their multiplier
            const y = gateY(g), half = (P.rows / 2 + 0.5) * P.gap, c = pal[(g.row + 1) % pal.length];
            ctx.strokeStyle = c; ctx.lineWidth = 4; ctx.shadowBlur = 16; ctx.shadowColor = c; ctx.globalAlpha = fade * 0.9;
            ctx.beginPath(); ctx.moveTo(cx - half, y); ctx.lineTo(cx + half, y); ctx.stroke();
            ctx.shadowBlur = 0; ctx.fillStyle = c; ctx.font = "900 46px 'Arial Black',sans-serif"; ctx.textAlign = 'left'; ctx.textBaseline = 'bottom'; ctx.fillText(`×${g.mult}`, cx - half, y - 6);
          });
          ctx.globalAlpha = fade;
          if (state === 'win' && !gates.length) {                                               // ideal bell curve laid over the stacks
            ctx.globalAlpha = Math.min(stateF / 30, 1); ctx.strokeStyle = '#FFD166'; ctx.lineWidth = 6; ctx.shadowBlur = 20; ctx.shadowColor = '#FFD166'; ctx.beginPath();
            for (let k = 0; k < nBins; k++) { const h = P.total * choose(P.rows, k) / Math.pow(2, P.rows) / P.perRow * P.rowStep; k ? ctx.lineTo(binX(k), P.floor - h) : ctx.moveTo(binX(k), P.floor - h); }
            ctx.stroke();
          }
          ctx.restore();
          if (state === 'win') theme.drawBanner(ctx, E, P.banner || 'BELL CURVE!', `${P.total} BALLS`, Math.min(stateF / 10, 1));
        },
        hud: () => ({ title: spec.title.toUpperCase(), accent: pal[Math.floor(landed / 60) % pal.length], stat1: `${landed} / ${P.total}`, stat2: gates.length ? `${P.start} BALLS × ${gates.map(g => g.mult).join(' × ')}` : 'BALLS LANDED' }),
        debug: () => ({ bins: stack.slice(), landed, dropped, state, winFrame, winSec: winFrame === null ? null : winFrame / 60, outside, nan: balls.some(b => !isFinite(b.x + b.y)) })
      };
    }
  };
})();
