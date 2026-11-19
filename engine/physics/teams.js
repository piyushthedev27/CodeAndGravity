// physics teams: coloured balls bounce in a box; when two different teams touch, one of them converts the other (weighted coin: the bigger team is more likely to win).
// Win = one team owns every ball -> banner with its name. params.start = balls per team ([1,99] = "one infects the rest"); params.sure:true = team 0 always wins a touch.
// spec.params: start, names, ballR, speed, boxW, boxH, cy, sure, sub
(function () {
  const E = window.Engine, W = E.W, H = E.H, TAU = Math.PI * 2, PENTA = [0, 2, 4, 7, 9];
  E.physics.teams = {
    create(spec, E) {
      const P = Object.assign({ start: [60, 60], names: ['RED', 'BLUE'], ballR: 15, speed: 5, boxW: 940, boxH: 1160, cy: H / 2 - 30, sure: false, winHold: 200, resetFrames: 60, sub: 'TOOK OVER EVERYTHING' }, spec.params);
      const rng = E.rng, theme = E.themes[spec.theme], pal = spec.colors.rings, L = W / 2 - P.boxW / 2, R = W / 2 + P.boxW / 2, T = P.cy - P.boxH / 2, B = P.cy + P.boxH / 2;
      let balls, cnt, state, stateF, f, winFrame = null, winner = 0, lastTick = -9, parts;
      function reset() {
        balls = []; cnt = P.start.slice(); state = 'play'; stateF = 0; f = 0; parts = [];
        P.start.forEach((n, t) => { for (let i = 0; i < n; i++) { const a = rng() * TAU; balls.push({ x: L + P.ballR + rng() * (P.boxW - 2 * P.ballR), y: T + P.ballR + rng() * (P.boxH - 2 * P.ballR), vx: Math.cos(a) * P.speed, vy: Math.sin(a) * P.speed, t }); } });
      }
      function step() {
        for (const b of balls) {
          b.x += b.vx / 2; b.y += b.vy / 2;
          if (b.x < L + P.ballR) { b.x = L + P.ballR; b.vx = Math.abs(b.vx); } if (b.x > R - P.ballR) { b.x = R - P.ballR; b.vx = -Math.abs(b.vx); }
          if (b.y < T + P.ballR) { b.y = T + P.ballR; b.vy = Math.abs(b.vy); } if (b.y > B - P.ballR) { b.y = B - P.ballR; b.vy = -Math.abs(b.vy); }
        }
        const min = 2 * P.ballR, total = balls.length;
        for (let i = 0; i < total; i++) for (let j = i + 1; j < total; j++) {
          const a = balls[i], b = balls[j], dx = b.x - a.x, dy = b.y - a.y;
          if (Math.abs(dx) > min || Math.abs(dy) > min) continue;
          const d = Math.hypot(dx, dy); if (d >= min || d === 0) continue;
          const nx = dx / d, ny = dy / d, rel = (b.vx - a.vx) * nx + (b.vy - a.vy) * ny, push = (min - d) / 2;
          a.x -= nx * push; a.y -= ny * push; b.x += nx * push; b.y += ny * push;
          if (rel < 0) { a.vx += rel * nx; a.vy += rel * ny; b.vx -= rel * nx; b.vy -= rel * ny; }
          if (a.t !== b.t) {
            let w = a, l = b; const pa = P.sure ? (a.t === 0 ? 1 : 0) : cnt[a.t] / (cnt[a.t] + cnt[b.t]);
            if (rng() >= pa) { w = b; l = a; }
            cnt[l.t]--; l.t = w.t; cnt[w.t]++;
            if (f - lastTick >= 2) { lastTick = f; E.sfx('note', Math.min(52 + 12 * Math.floor(cnt[w.t] / 40) + PENTA[f % 5], 100)); }
            for (let k = 0; k < 4; k++) parts.push({ x: l.x, y: l.y, vx: (rng() - 0.5) * 6, vy: (rng() - 0.5) * 6, life: 14, c: pal[w.t % pal.length] });
          }
        }
      }
      reset();
      return {
        update() {
          if (state === 'play') { f++; step(); const k = cnt.findIndex(c => c === balls.length); if (k >= 0) { winner = k; state = 'win'; stateF = 0; if (winFrame === null) winFrame = E.frame; E.sfx('win', 0); } }
          else if (state === 'win') { if (++stateF > P.winHold) { reset(); state = 'reform'; } } else if (++stateF >= P.resetFrames) state = 'play';
          parts.forEach(p => { p.x += p.vx; p.y += p.vy; p.life--; }); parts = parts.filter(p => p.life > 0);
        },
        draw(ctx) {
          const fade = state === 'reform' ? stateF / P.resetFrames : 1; ctx.save(); ctx.globalAlpha = fade;
          ctx.strokeStyle = 'rgba(255,255,255,0.15)'; ctx.lineWidth = 3; ctx.strokeRect(L, T, P.boxW, P.boxH);
          balls.forEach(b => { const c = pal[b.t % pal.length]; ctx.fillStyle = c; ctx.shadowBlur = 12; ctx.shadowColor = c; ctx.beginPath(); ctx.arc(b.x, b.y, P.ballR, 0, TAU); ctx.fill(); });
          ctx.shadowBlur = 0; parts.forEach(p => { ctx.globalAlpha = p.life / 14 * fade; ctx.fillStyle = p.c; ctx.fillRect(p.x - 2, p.y - 2, 4, 4); }); ctx.restore();
          if (state === 'win') theme.drawBanner(ctx, E, `${P.names[winner]} WINS`, P.sub, Math.min(stateF / 10, 1));
        },
        hud: () => ({ title: spec.title.toUpperCase(), accent: pal[cnt.indexOf(Math.max(...cnt)) % pal.length], stat1: P.names.map((n, i) => `${n} ${cnt[i]}`).join('  '), stat2: 'LAST TEAM STANDING' }),
        debug: () => ({ cnt, state, winFrame, winSec: winFrame === null ? null : winFrame / 60, outside: 0, nan: balls.some(b => !isFinite(b.x + b.y)) })
      };
    }
  };
})();
