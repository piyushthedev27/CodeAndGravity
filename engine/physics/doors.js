// physics doors: WHICH DOOR? Balls drop from random places through a peg field into three doors. The first door to catch `goal` balls wins.
// spec.params: goal, dropEvery, gravity, winHold
(function () {
  const E = window.Engine, W = E.W, TAU = Math.PI * 2, NAMES = ['A', 'B', 'C'], COL = ['#FF5A6E', '#4DA3FF', '#FFC531'];
  E.physics.doors = {
    create(spec, E) {
      const P = Object.assign({ goal: 12, dropEvery: 42, gravity: 0.2, pegR: 9, ballR: 17, top: 560, rows: 7, rowH: 95, gapX: 112, floor: 1430, winHold: 200, resetFrames: 60 }, spec.params);
      const rng = E.rng, theme = E.themes[spec.theme], L = 90, R = W - 90, dw = (R - L) / 3, doorY = P.top + P.rows * P.rowH + 20;
      const pegs = [];
      for (let r = 0; r < P.rows; r++) for (let x = L + (r % 2 ? P.gapX : P.gapX / 2); x < R - 20; x += P.gapX) pegs.push({ x, y: P.top + r * P.rowH });
      let balls, score, state, stateF, f, winner, winFrame = null, lastTick = -9;
      function reset() { balls = []; score = [0, 0, 0]; state = 'play'; stateF = 0; f = 0; winner = -1; }
      function step(b) {
        b.vy += P.gravity / 2; b.x += b.vx / 2; b.y += b.vy / 2;
        for (const p of pegs) {
          const dx = b.x - p.x, dy = b.y - p.y, d = Math.hypot(dx, dy), min = P.pegR + P.ballR;
          if (d >= min || d === 0) continue;
          const nx = dx / d, ny = dy / d, vn = b.vx * nx + b.vy * ny; b.x = p.x + nx * min; b.y = p.y + ny * min;
          if (vn < 0) { b.vx -= 1.55 * vn * nx; b.vy -= 1.55 * vn * ny; b.vx += (rng() - 0.5) * 1.6; if (vn < -2 && f - lastTick >= 8) { lastTick = f; E.sfx('note', 60 + Math.floor(rng() * 12)); } }
        }
        if (b.x < L + P.ballR) { b.x = L + P.ballR; b.vx = Math.abs(b.vx) * 0.6; } if (b.x > R - P.ballR) { b.x = R - P.ballR; b.vx = -Math.abs(b.vx) * 0.6; }
        if (b.y > doorY && b.door === undefined) {
          b.door = Math.min(2, Math.floor((b.x - L) / dw));
          if (state === 'play') { score[b.door]++; E.sfx('shatter', 0); if (score[b.door] >= P.goal) { winner = b.door; state = 'win'; stateF = 0; if (winFrame === null) winFrame = E.frame; E.sfx('win', 0); } }
        }
        if (b.door !== undefined) {                                   // inside a door: stay between its walls and fade out
          const a = L + b.door * dw + P.ballR, z = a + dw - 2 * P.ballR; b.x = Math.max(a, Math.min(z, b.x)); b.age = (b.age || 0) + 0.5;
        }
      }
      reset();
      return {
        update() {
          if (state === 'play') { f++; if ((f - 1) % P.dropEvery === 0) balls.push({ x: L + 40 + rng() * (R - L - 80), y: P.top - 110, vx: (rng() - 0.5) * 2, vy: 0 }); }
          else if (state === 'win') { if (++stateF > P.winHold) { reset(); state = 'reform'; } } else if (++stateF >= P.resetFrames) state = 'play';
          balls.forEach(b => { step(b); step(b); }); balls = balls.filter(b => (b.age || 0) < 30 && b.y < P.floor + 40);
        },
        draw(ctx) {
          const fade = state === 'reform' ? stateF / P.resetFrames : 1; ctx.save(); ctx.globalAlpha = fade;
          ctx.fillStyle = 'rgba(255,255,255,0.8)'; pegs.forEach(p => { ctx.beginPath(); ctx.arc(p.x, p.y, P.pegR, 0, TAU); ctx.fill(); });
          NAMES.forEach((name, i) => {
            const x = L + i * dw;
            ctx.globalAlpha = fade * (winner === i ? 0.55 : 0.2); ctx.fillStyle = COL[i]; ctx.fillRect(x + 8, doorY, dw - 16, P.floor - doorY);
            ctx.globalAlpha = fade; ctx.strokeStyle = COL[i]; ctx.lineWidth = 8; ctx.strokeRect(x + 8, doorY, dw - 16, P.floor - doorY);
            ctx.fillStyle = '#fff'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.font = "900 90px 'Arial Black',sans-serif"; ctx.fillText(name, x + dw / 2, doorY + (P.floor - doorY) / 2 - 20);
            ctx.font = "900 44px 'Arial Black',sans-serif"; ctx.fillStyle = COL[i]; ctx.fillText(String(score[i]), x + dw / 2, P.floor - 36);
          });
          balls.forEach(b => { ctx.globalAlpha = fade * (1 - (b.age || 0) / 30); ctx.fillStyle = '#7CFFCB'; ctx.shadowBlur = 14; ctx.shadowColor = '#7CFFCB'; ctx.beginPath(); ctx.arc(b.x, b.y, P.ballR, 0, TAU); ctx.fill(); });
          ctx.restore();
          if (state === 'win') theme.drawBanner(ctx, E, `DOOR ${NAMES[winner]} WINS`, 'DID YOU PICK IT?', Math.min(stateF / 10, 1));
        },
        hud: () => ({ title: spec.title.toUpperCase(), accent: winner >= 0 ? COL[winner] : '#7CFFCB', stat1: NAMES.map((n, i) => `${n} ${score[i]}`).join('   '), stat2: `FIRST DOOR TO ${P.goal} WINS` }),
        debug: () => ({ score: score.slice(), state, winFrame, winSec: winFrame === null ? null : winFrame / 60, outside: 0, nan: balls.some(b => !isFinite(b.x + b.y)) })
      };
    }
  };
})();
