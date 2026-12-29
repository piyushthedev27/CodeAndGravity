// physics flagrace: TWO FLAGS, WHICH FILLS FIRST? One ball starts in each flag. A ball lights every cell it touches, and every `every` cells add one more ball,
// so both boards speed up. The first full flag wins. Win -> the winner pulses, the loser goes dark, then a hard cut back to the start.
// spec.params: flags [{name, image, legend}] x2, cell, every, speed, ballR, gravity, pull, pullAfter, top, gap, ghost, winHold
(function () {
  const E = window.Engine, W = E.W, TAU = Math.PI * 2, PENTA = [0, 2, 4, 7, 9];
  E.physics.flagrace = {
    create(spec, E) {
      const P = Object.assign({ cell: 34, every: 45, speed: 12, ballR: 19, gravity: 0.16, pull: 0.3, pullAfter: 0.5, top: 330, gap: 44, ghost: 0.14, winHold: 50, hold: 0, wide: 0 }, spec.params);
      const rng = E.rng, theme = E.themes[spec.theme];
      const boards = P.flags.map((F, k) => {
        const rows = F.image.length, cols = F.image[0].length, w = cols * P.cell, h = rows * P.cell, x0 = P.wide ? W / 2 + (k ? P.gap / 2 : -P.gap / 2 - w) : (W - w) / 2, y0 = P.wide ? P.top : P.top + k * (h + P.gap);
        const cells = []; F.image.forEach((r, j) => [...r].forEach((ch, i) => cells.push({ x: i * P.cell, y: j * P.cell, c: F.legend[ch], on: -1 })));
        const mk = () => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
        const ghost = mk(), layer = mk(), g = ghost.getContext('2d'); cells.forEach(c => { g.fillStyle = c.c; g.fillRect(c.x, c.y, P.cell, P.cell); });
        return { k, name: F.name, w, h, x0, y0, cells, ghost, layer, lx: layer.getContext('2d') };
      });
      let f, state, stateF, winner, winFrame = null, lastTick = -9, lead, leadChanges, margin = null;
      const add = (b, x, y) => { const a = rng() * TAU; b.balls.push({ x, y, vx: Math.cos(a) * P.speed, vy: Math.sin(a) * P.speed, tr: [] }); };
      function reset() {
        boards.forEach(b => { b.cells.forEach(c => { c.on = -1; }); b.lx.clearRect(0, 0, b.w, b.h); b.lit = 0; b.balls = []; add(b, b.w * (0.3 + 0.4 * rng()), b.h * (0.3 + 0.4 * rng())); });
        f = 0; state = 'play'; stateF = 0; winner = -1; lead = -1; leadChanges = 0;
      }
      function step(b) {
        const frac = b.lit / b.cells.length, S = P.cell, R2 = (P.ballR + S * 0.42) ** 2;
        for (const o of b.balls) {
          if (frac > P.pullAfter) {                                  // late game: steer to the nearest dark cell, so the last cells do not drag on
            let best = null, bd = 1e9; for (const c of b.cells) if (c.on < 0) { const d = (c.x + S / 2 - o.x) ** 2 + (c.y + S / 2 - o.y) ** 2; if (d < bd) { bd = d; best = c; } }
            if (best) { const d = Math.sqrt(bd) || 1, k = P.pull * (1 + 6 * (frac - P.pullAfter)); o.vx += (best.x + S / 2 - o.x) / d * k; o.vy += (best.y + S / 2 - o.y) / d * k; }
          }
          o.vy += P.gravity / 2; o.x += o.vx / 2; o.y += o.vy / 2;
          if (o.x < P.ballR) { o.x = P.ballR; o.vx = Math.abs(o.vx); } if (o.x > b.w - P.ballR) { o.x = b.w - P.ballR; o.vx = -Math.abs(o.vx); }
          if (o.y < P.ballR) { o.y = P.ballR; o.vy = Math.abs(o.vy); } if (o.y > b.h - P.ballR) { o.y = b.h - P.ballR; o.vy = -Math.abs(o.vy); }
          const sp = Math.hypot(o.vx, o.vy) || 1; o.vx *= P.speed / sp; o.vy *= P.speed / sp;
          for (const c of b.cells) if (c.on < 0 && (c.x + S / 2 - o.x) ** 2 + (c.y + S / 2 - o.y) ** 2 < R2) {
            c.on = f; b.lit++; b.lx.fillStyle = c.c; b.lx.fillRect(c.x + 1, c.y + 1, S - 2, S - 2);
            if (b.lit % P.every === 0) add(b, o.x, o.y);
            if (f - lastTick >= 2) { lastTick = f; E.sfx('note', Math.min(50 + 7 * b.k + 12 * Math.floor(b.lit / 130) + PENTA[b.lit % 5], 100)); }
          }
        }
      }
      // 16:9 scene: round name on top, the answer replaces it; under each flag its name and a bar that shows who leads
      function text(ctx, s, x, y, size, color, max) { ctx.font = `900 ${size}px 'Arial Black',Arial,sans-serif`; ctx.lineWidth = size / 5; ctx.lineJoin = 'round'; ctx.strokeStyle = '#000'; ctx.strokeText(s, x, y, max); ctx.fillStyle = color; ctx.fillText(s, x, y, max); }
      function drawWide(ctx) {
        ctx.save(); ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        const win = state === 'win'; text(ctx, win ? `${boards[winner].name} WINS` : spec.title.toUpperCase(), W / 2, P.top / 2 + 4, win ? 104 : 76, win ? '#FFD166' : '#fff', W - 120);
        boards.forEach(b => {
          const x = b.x0, y = b.y0 + b.h + 34, q = b.lit / b.cells.length, on = win ? winner === b.k : lead === b.k;
          ctx.globalAlpha = win && winner !== b.k ? 0.35 : 1;
          ctx.fillStyle = 'rgba(255,255,255,0.14)'; ctx.fillRect(x, y, b.w, 26); ctx.fillStyle = on ? '#FFD166' : '#fff'; ctx.fillRect(x, y, b.w * q, 26);
          text(ctx, b.name, x + b.w / 2, y + 92, 72, on ? '#FFD166' : '#fff', b.w);
        });
        ctx.restore();
      }
      reset();
      return {
        update() {
          if (state === 'play') {
            if (P.hold && E.frame < P.hold) return;             // long video: a moment to pick a side before the start
            f++; for (let s = 0; s < 2; s++) boards.forEach(step);
            const l = boards[0].lit === boards[1].lit ? lead : +(boards[1].lit > boards[0].lit);
            if (l !== lead) { if (lead >= 0) leadChanges++; lead = l; }
            const k = boards.findIndex(b => b.lit >= b.cells.length);
            if (k >= 0) { winner = k; state = 'win'; stateF = 0; if (winFrame === null) { winFrame = E.frame; margin = boards[1 - k].cells.length - boards[1 - k].lit; } E.sfx('win', 0); }
          } else if (++stateF > P.winHold) reset();
        },
        draw(ctx) {
          boards.forEach(b => {
            const won = state === 'win' && winner === b.k, lost = state === 'win' && !won, s = won ? 1 + 0.035 * Math.sin(Math.min(stateF / 14, 1) * Math.PI) : 1;
            ctx.save(); ctx.translate(b.x0 + b.w / 2, b.y0 + b.h / 2); ctx.scale(s, s); ctx.translate(-b.w / 2, -b.h / 2);
            ctx.fillStyle = '#000'; ctx.fillRect(0, 0, b.w, b.h);
            ctx.globalAlpha = P.ghost; ctx.drawImage(b.ghost, 0, 0);
            ctx.globalAlpha = lost ? 0.3 : 1; ctx.drawImage(b.layer, 0, 0);
            ctx.globalAlpha = 1; for (const c of b.cells) { const a = f - c.on; if (c.on >= 0 && a < 9 && state === 'play') { ctx.fillStyle = `rgba(255,255,255,${0.75 * (1 - a / 9)})`; ctx.fillRect(c.x + 1, c.y + 1, P.cell - 2, P.cell - 2); } }
            ctx.strokeStyle = won ? '#fff' : 'rgba(255,255,255,0.35)'; ctx.lineWidth = won ? 12 : 4; if (won) { ctx.shadowBlur = 60; ctx.shadowColor = '#fff'; } ctx.strokeRect(0, 0, b.w, b.h); ctx.shadowBlur = 0;
            if (!won) b.balls.forEach(o => {
              if (state === 'play') { o.tr.push([o.x, o.y]); if (o.tr.length > 7) o.tr.shift(); }
              o.tr.forEach(([x, y], i) => { ctx.fillStyle = `rgba(255,255,255,${0.05 * (i + 1)})`; ctx.beginPath(); ctx.arc(x, y, P.ballR * (0.5 + 0.07 * i), 0, TAU); ctx.fill(); });
              ctx.fillStyle = '#fff'; ctx.strokeStyle = '#000'; ctx.lineWidth = 5; ctx.beginPath(); ctx.arc(o.x, o.y, P.ballR, 0, TAU); ctx.fill(); ctx.stroke();
            });
            ctx.restore();
          });
          if (P.wide) return drawWide(ctx);
          if (state === 'win') theme.drawBanner(ctx, E, `${boards[winner].name} WINS`, '', Math.min(stateF / 6, 1));
        },
        hud: () => P.wide ? { none: true } : ({ title: spec.title.toUpperCase(), accent: '#FFD166', stat1: boards.map(b => `${b.name} ${Math.floor(100 * b.lit / b.cells.length)}%`).join('   '), stat2: 'FIRST FULL FLAG WINS' }),
        debug: () => ({ lit: boards.map(b => b.lit), balls: boards.map(b => b.balls.length), winner, leadChanges, margin, state, winFrame, winSec: winFrame === null ? null : winFrame / 60, outside: 0, nan: boards.some(b => b.balls.some(o => !isFinite(o.x + o.y))) })
      };
    }
  };
})();
