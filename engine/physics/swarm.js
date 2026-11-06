// physics swarm: balls bounce (and collide) inside ONE ring with a rotating gap. Every ball that escapes is replaced by 2 new
// balls ("every escape spawns 2 more"), so the count snowballs. Win = `target` balls inside -> payoff, then re-form for the loop.
// spec.params: ringR, thick, gapDeg, spin, gravity, ballR, target, spawn, cy
// Optional modes (off by default, existing videos are unchanged): split:true = closed ring (use gapDeg 0), every ball-ball touch spawns one ball (cooldown frames per ball),
// 2 balls at the start (on a collision course), win at `target`; race:N = N coloured balls, the first one through the gap wins (names: colour words for the banner).
(function () {
  const E = window.Engine, W = E.W, H = E.H, TAU = Math.PI * 2;
  const wrap = a => { a %= TAU; if (a > Math.PI) a -= TAU; if (a < -Math.PI) a += TAU; return a; };
  const PENTA = [0, 2, 4, 7, 9];

  E.physics.swarm = {
    create(spec, E) {
      const P = Object.assign({ ringR: 420, thick: 10, gapDeg: 50, spin: 0.012, gravity: 0.25, ballR: 14, target: 40, spawn: 2, cy: H / 2 - 40, maxSpeed: 13, winHold: 180, resetFrames: 60, split: false, cooldown: 36, race: 0, names: ['GREEN', 'BLUE', 'PURPLE', 'PINK', 'YELLOW'] }, spec.params);
      const cx = W / 2, cy = P.cy, rng = E.rng, theme = E.themes[spec.theme], pal = spec.colors.rings, gapHalf = P.gapDeg * Math.PI / 360, ang0 = rng() * TAU;
      let balls, gone, parts, tr, escaped, state, stateF, winFrame = null, winTime = 0, outside = 0, gen0 = 0, splits = 0, winner = null;

      const spawn = gen => ({ x: cx + (rng() - 0.5) * 120, y: cy + (rng() - 0.5) * 80, vx: (rng() - 0.5) * 9, vy: (rng() - 0.5) * 6, gen, c: pal[gen % pal.length] });
      function reset() { balls = P.race ? Array.from({ length: P.race }, (_, i) => spawn(i)) : P.split ? [{ x: cx - 150, y: cy, vx: 6, vy: -0.4, gen: 0, c: pal[0], cd: 0 }, { x: cx + 150, y: cy, vx: -6, vy: 0.4, gen: 1, c: pal[1], cd: 0 }] : [spawn(0)]; gone = []; parts = []; tr = 0; escaped = 0; splits = 0; winner = null; state = 'play'; stateF = 0; }
      const gapAt = () => ang0 + P.spin * tr;
      const burst = (x, y, n, sp, c, life) => { for (let i = 0; i < n; i++) { const a = rng() * TAU, v = sp * (0.4 + rng() * 0.6); parts.push({ x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v, life, max: life, c, s: 3 + rng() * 4 }); } };

      function step() {
        const wall = P.ringR - P.thick / 2, g = gapAt(), keep = [];
        balls.forEach(b => {
          b.vy += P.gravity / 3; b.x += b.vx / 3; b.y += b.vy / 3;
          const dx = b.x - cx, dy = b.y - cy, d = Math.hypot(dx, dy);
          if (d + P.ballR > wall) {
            const inGap = Math.abs(wrap(Math.atan2(dy, dx) - g)) < gapHalf - P.ballR / P.ringR;
            if (inGap) {
              if (d - P.ballR > P.ringR + P.thick / 2) {            // escaped: this ball leaves, 2 new ones appear inside
                if (P.race) { winner = b; gone.push({ x: b.x, y: b.y, vx: b.vx, vy: b.vy, c: b.c, life: 60 }); burst(b.x, b.y, 14, 4, b.c, 24); return; }
                gone.push({ x: b.x, y: b.y, vx: b.vx, vy: b.vy, c: b.c, life: 60 }); escaped++;
                E.sfx('note', Math.min(55 + 12 * Math.floor(escaped / 5) + PENTA[escaped % 5], 100));
                burst(b.x, b.y, 14, 4, b.c, 24);
                for (let i = 0; i < P.spawn; i++) keep.push(spawn(b.gen + 1));
                return;
              }
            } else {
              const nx = dx / d, ny = dy / d, vn = b.vx * nx + b.vy * ny;
              if (vn > 0) { b.vx -= 2 * vn * nx; b.vy -= 2 * vn * ny; }
              b.x = cx + nx * (wall - P.ballR); b.y = cy + ny * (wall - P.ballR);
            }
          }
          keep.push(b);
        });
        balls = keep;
        const born = []; if (P.split) balls.forEach(b => { if (b.cd > 0) b.cd--; });
        for (let i = 0; i < balls.length; i++) for (let j = i + 1; j < balls.length; j++) {       // equal-mass elastic ball-ball
          const a = balls[i], b = balls[j], dx = b.x - a.x, dy = b.y - a.y, d = Math.hypot(dx, dy), min = 2 * P.ballR;
          if (d >= min || d === 0) continue;
          const nx = dx / d, ny = dy / d, rel = (b.vx - a.vx) * nx + (b.vy - a.vy) * ny, push = (min - d) / 2;
          a.x -= nx * push; a.y -= ny * push; b.x += nx * push; b.y += ny * push;
          if (rel < 0) { a.vx += rel * nx; a.vy += rel * ny; b.vx -= rel * nx; b.vy -= rel * ny; }
          if (P.split && !(a.cd > 0) && !(b.cd > 0) && balls.length + born.length < P.target) {
            a.cd = b.cd = P.cooldown; splits++; E.sfx('note', Math.min(55 + 12 * Math.floor(splits / 10) + PENTA[splits % 5], 100));
            born.push({ x: (a.x + b.x) / 2, y: (a.y + b.y) / 2, vx: (rng() - 0.5) * 9, vy: (rng() - 0.5) * 6, gen: Math.max(a.gen, b.gen) + 1, c: pal[(a.gen + b.gen + 1) % pal.length], cd: P.cooldown });
            burst((a.x + b.x) / 2, (a.y + b.y) / 2, 6, 3, a.c, 16);
          }
        }
        if (born.length) balls.push(...born);
      }

      reset();
      return {
        update() {
          if (state === 'play') {
            tr++; for (let s = 0; s < 3; s++) step();
            balls.forEach(b => { const sp = Math.hypot(b.vx, b.vy); if (sp > P.maxSpeed) { b.vx *= P.maxSpeed / sp; b.vy *= P.maxSpeed / sp; } if (Math.hypot(b.x - cx, b.y - cy) > P.ringR + 60) outside++; });
            if (P.race ? winner : balls.length >= P.target) { state = 'win'; stateF = 0; winTime = tr / 60; if (winFrame === null) winFrame = E.frame; E.sfx('win', 0); burst(cx, cy, 140, 12, pal, 90); }
          } else if (state === 'win') { if (++stateF > P.winHold) { reset(); state = 'reform'; } }
          else if (++stateF >= P.resetFrames) state = 'play';
          gone.forEach(b => { b.vy += P.gravity; b.x += b.vx; b.y += b.vy; b.life--; }); gone = gone.filter(b => b.life > 0);
          parts.forEach(p => { p.x += p.vx; p.y += p.vy; p.vy += 0.12; p.life--; }); parts = parts.filter(p => p.life > 0);
        },
        draw(ctx) {
          const fade = state === 'reform' ? stateF / P.resetFrames : 1, g = gapAt();
          ctx.save(); ctx.globalAlpha = fade; ctx.lineCap = 'round'; ctx.strokeStyle = '#7CFFCB'; ctx.lineWidth = P.thick; ctx.shadowBlur = 26; ctx.shadowColor = '#7CFFCB';
          ctx.beginPath(); ctx.arc(cx, cy, P.ringR, g + gapHalf, g + TAU - gapHalf); ctx.stroke(); ctx.restore();
          const dot = (b, a = 1) => { ctx.save(); ctx.globalAlpha = a; ctx.shadowBlur = 16; ctx.shadowColor = b.c; ctx.fillStyle = b.c; ctx.beginPath(); ctx.arc(b.x, b.y, P.ballR, 0, TAU); ctx.fill();
            ctx.fillStyle = 'rgba(255,255,255,0.7)'; ctx.beginPath(); ctx.arc(b.x - P.ballR * 0.3, b.y - P.ballR * 0.3, P.ballR * 0.3, 0, TAU); ctx.fill(); ctx.restore(); };
          gone.forEach(b => dot(b, b.life / 60)); balls.forEach(b => dot(b, fade));
          parts.forEach(p => { ctx.globalAlpha = Math.max(p.life / p.max, 0); ctx.fillStyle = p.c; ctx.fillRect(p.x - p.s / 2, p.y - p.s / 2, p.s, p.s); }); ctx.globalAlpha = 1;
          if (state === 'win') theme.drawBanner(ctx, E, P.race ? `${P.names[winner.gen % P.names.length]} WINS!` : `${balls.length} BALLS!`, P.race ? `FIRST OUT OF ${P.race} IN ${Math.floor(winTime)}s` : `FROM ${P.split ? 2 : 1} BALL${P.split ? 'S' : ''} IN ${Math.floor(winTime)}s`, Math.min(stateF / 10, 1));
        },
        hud: () => ({ title: spec.title.toUpperCase(), accent: pal[escaped % pal.length], stat1: P.race ? `${P.race} BALLS` : `${balls.length} BALL${balls.length === 1 ? '' : 'S'}`, stat2: `${P.race ? 'FIRST OUT WINS' : P.split ? splits + ' SPLITS' : escaped + ' ESCAPES'}  ·  ${String(Math.floor(tr / 60)).padStart(2, '0')}s` }),
        debug: () => ({ inside: balls.length, escaped, splits, state, winFrame, winSec: winFrame === null ? null : winFrame / 60, outside, nan: balls.some(b => !isFinite(b.x + b.y)) })
      };
    }
  };
})();
