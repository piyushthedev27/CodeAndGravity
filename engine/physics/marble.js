// physics marble: MARBLE RACE down a zigzag of ramps with pegs under every drop. The camera follows the leader; the first marble across the line wins for its colour.
// spec.params: ramps, names, colors, perColor, gravity
(function () {
  const E = window.Engine, W = E.W, TAU = Math.PI * 2;
  E.physics.marble = {
    create(spec, E) {
      const P = Object.assign({ ramps: 12, names: ['RED', 'BLUE', 'GOLD', 'GREEN'], colors: ['#FF4B5E', '#3F9BFF', '#FFC531', '#35DD74'], perColor: 2, gravity: 0.3, r: 27, step: 300, drop: 105, hole: 230, winHold: 200 }, spec.params);
      const rng = E.rng, theme = E.themes[spec.theme], L = 90, R = W - 90, segs = [], pegs = [];
      for (let i = 0; i < P.ramps; i++) {
        const y = 760 + i * P.step, left = i % 2 === 0;
        segs.push(left ? { x1: L, y1: y, x2: R - P.hole, y2: y + P.drop } : { x1: R, y1: y, x2: L + P.hole, y2: y + P.drop });
        const px = left ? R - P.hole / 2 : L + P.hole / 2;                                  // two pegs in the drop, so the order changes
        pegs.push({ x: px - 55 + rng() * 40, y: y + P.drop + 55 }, { x: px + 20 + rng() * 40, y: y + P.drop + 100 });
      }
      const finish = 760 + P.ramps * P.step + 80;
      const n = P.names.length * P.perColor, order = Array.from({ length: n }, (_, i) => i);
      for (let i = n - 1; i > 0; i--) { const j = Math.floor(rng() * (i + 1)); [order[i], order[j]] = [order[j], order[i]]; }
      const balls = order.map((id, k) => ({ t: id % P.names.length, x: L + 50 + (k % 4) * 75, y: 640 - Math.floor(k / 4) * 75, vx: rng() * 0.4, vy: 0 }));
      let f = 0, cam = 0, winner = -1, winFrame = null, lastTick = -9;
      function touch(b, cx, cy, r, bounce) {                     // push a marble out of a point/segment spot and bounce it
        const dx = b.x - cx, dy = b.y - cy, d = Math.hypot(dx, dy);
        if (d >= r || d === 0) return;
        const nx = dx / d, ny = dy / d, vn = b.vx * nx + b.vy * ny; b.x = cx + nx * r; b.y = cy + ny * r;
        if (vn < 0) { b.vx -= (1 + bounce) * vn * nx; b.vy -= (1 + bounce) * vn * ny; if (vn < -2.2 && f - lastTick >= 8 && Math.abs(b.y - cam - 960) < 700) { lastTick = f; E.sfx('note', 64 + b.t * 3); } }
      }
      function step() {
        for (const b of balls) {
          b.vy += P.gravity / 4; b.x += b.vx / 4; b.y += b.vy / 4;
          for (const s of segs) {
            if (b.y < Math.min(s.y1, s.y2) - P.r - 8 || b.y > Math.max(s.y1, s.y2) + P.r + 8) continue;
            const ex = s.x2 - s.x1, ey = s.y2 - s.y1, u = Math.max(0, Math.min(1, ((b.x - s.x1) * ex + (b.y - s.y1) * ey) / (ex * ex + ey * ey)));
            touch(b, s.x1 + u * ex, s.y1 + u * ey, P.r + 7, 0.25);
          }
          for (const p of pegs) touch(b, p.x, p.y, P.r + 10, 0.6);
          if (b.x < L + P.r) { b.x = L + P.r; b.vx = Math.abs(b.vx) * 0.5; } if (b.x > R - P.r) { b.x = R - P.r; b.vx = -Math.abs(b.vx) * 0.5; }
          const sp = Math.hypot(b.vx, b.vy); if (sp > 11) { b.vx *= 11 / sp; b.vy *= 11 / sp; }
          if (b.y > finish + 120) { b.y = finish + 120; b.vy = 0; b.vx *= 0.9; }
        }
        for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) {
          const a = balls[i], b = balls[j], dx = b.x - a.x, dy = b.y - a.y, d = Math.hypot(dx, dy), min = 2 * P.r;
          if (d >= min || d === 0) continue;
          const nx = dx / d, ny = dy / d, push = (min - d) / 2, rel = (b.vx - a.vx) * nx + (b.vy - a.vy) * ny;
          a.x -= nx * push; a.y -= ny * push; b.x += nx * push; b.y += ny * push;
          if (rel < 0) { const k = rel * 0.8; a.vx += k * nx; a.vy += k * ny; b.vx -= k * nx; b.vy -= k * ny; }
        }
      }
      return {
        update() {
          f++; if (f > 40) for (let s = 0; s < 4; s++) step();
          const lead = balls.reduce((m, b) => (b.y > m.y ? b : m));
          cam += (Math.max(0, Math.min(finish - 1250, lead.y - 1000)) - cam) * 0.08;
          if (winner < 0 && lead.y >= finish) { winner = lead.t; winFrame = E.frame; E.sfx('win', 0); }
        },
        draw(ctx) {
          ctx.save(); ctx.beginPath(); ctx.rect(0, 360, W, 1130); ctx.clip(); ctx.translate(0, -cam); ctx.lineCap = 'round';
          ctx.strokeStyle = 'rgba(255,255,255,0.14)'; ctx.lineWidth = 4; [L - 4, R + 4].forEach(x => { ctx.beginPath(); ctx.moveTo(x, cam + 360); ctx.lineTo(x, cam + 1490); ctx.stroke(); });
          ctx.strokeStyle = '#d8e6ff'; ctx.lineWidth = 14; segs.forEach(s => { ctx.beginPath(); ctx.moveTo(s.x1, s.y1); ctx.lineTo(s.x2, s.y2); ctx.stroke(); });
          ctx.fillStyle = '#d8e6ff'; pegs.forEach(p => { ctx.beginPath(); ctx.arc(p.x, p.y, 10, 0, TAU); ctx.fill(); });
          for (let k = 0; k * 45 < R - L; k++) { ctx.fillStyle = k % 2 ? '#fff' : '#222'; ctx.fillRect(L + k * 45, finish, 45, 22); ctx.fillStyle = k % 2 ? '#222' : '#fff'; ctx.fillRect(L + k * 45, finish + 22, 45, 22); }
          balls.forEach(b => {
            const c = P.colors[b.t]; ctx.fillStyle = c; ctx.shadowBlur = 16; ctx.shadowColor = c; ctx.beginPath(); ctx.arc(b.x, b.y, P.r, 0, TAU); ctx.fill(); ctx.shadowBlur = 0;
            ctx.fillStyle = 'rgba(255,255,255,0.65)'; ctx.beginPath(); ctx.arc(b.x - P.r * 0.33, b.y - P.r * 0.33, P.r * 0.24, 0, TAU); ctx.fill();
          });
          ctx.restore();
          if (winner >= 0) theme.drawBanner(ctx, E, `${P.names[winner]} WINS`, 'DID YOU PICK IT?', Math.min((E.frame - winFrame) / 20, 1));
        },
        hud: () => {
          const lead = balls.reduce((m, b) => (b.y > m.y ? b : m));
          return { title: spec.title.toUpperCase(), accent: P.colors[winner >= 0 ? winner : lead.t], stat1: `${P.names[winner >= 0 ? winner : lead.t]} LEADS`, stat2: `${Math.min(100, Math.max(0, Math.round((lead.y - 600) / (finish - 600) * 100)))}% OF THE TRACK` };
        },
        debug: () => ({ f, lead: Math.round(Math.max(...balls.map(b => b.y))), finish, winner, winFrame, winSec: winFrame === null ? null : winFrame / 60, outside: balls.filter(b => b.x < L - 1 || b.x > R + 1).length, nan: balls.some(b => !isFinite(b.x + b.y)) })
      };
    }
  };
})();
