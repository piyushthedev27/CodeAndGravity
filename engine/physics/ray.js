// physics ray (old T08): a ball bounces inside ANY closed shape and paints a glowing hue-cycling trail.
// A shape is a polygon; collision uses its signed-distance field, so one rule covers circle, star, lens, ...
//   d(x,y) > 0 inside.  inward normal = ∇d.  reflect: v -= 2(v·n)n, then renormalise speed, then push out.
// spec.params: shape, size, cy, ballSpeed, ballR, maxHits, hudLabel  (+ rx/ry/w/h/inner per shape)
(function () {
  const E = window.Engine, W = E.W, H = E.H, CX = W / 2, TAU = Math.PI * 2;

  const ngon = (n, R, cx, cy, rot = -Math.PI / 2) =>
    Array.from({ length: n }, (_, i) => [cx + Math.cos(rot + i * TAU / n) * R, cy + Math.sin(rot + i * TAU / n) * R]);
  const ellipse = (rx, ry, cx, cy, n = 720) =>
    Array.from({ length: n }, (_, i) => [cx + Math.cos(i * TAU / n) * rx, cy + Math.sin(i * TAU / n) * ry]);

  // outline of a region defined by d>0 that is star-shaped around ref (used for lens / infinity / rounded rect)
  function radial(d, ref, n = 720) {
    return Array.from({ length: n }, (_, i) => {
      const c = Math.cos(i * TAU / n), s = Math.sin(i * TAU / n);
      let lo = 0, hi = 1400;
      for (let k = 0; k < 40; k++) { const m = (lo + hi) / 2; (d(ref[0] + c * m, ref[1] + s * m) > 0 ? lo = m : hi = m); }
      return [ref[0] + c * lo, ref[1] + s * lo];
    });
  }
  const circ = (cx, cy, r) => (x, y) => r - Math.hypot(x - cx, y - cy);

  // p = merged params; every shape returns an outline polygon
  const SHAPES = {
    circle:     p => ellipse(p.size, p.size, CX, p.cy),
    ellipse:    p => ellipse(p.rx || 420, p.ry || 640, CX, p.cy),
    triangle:   p => ngon(3, p.size, CX, p.cy),
    square:     p => ngon(4, p.size * 0.88 * Math.SQRT2, CX, p.cy, Math.PI / 4),
    diamond:    p => [[CX, p.cy - (p.h || 840) / 2], [CX + (p.w || 680) / 2, p.cy], [CX, p.cy + (p.h || 840) / 2], [CX - (p.w || 680) / 2, p.cy]],
    pentagon:   p => ngon(5, p.size, CX, p.cy),
    hexagon:    p => ngon(6, p.size, CX, p.cy),
    octagon:    p => ngon(8, p.size, CX, p.cy, Math.PI / 8),
    star5:      p => ngon(10, p.size, CX, p.cy).map(([x, y], i) => i % 2 ? [CX + (x - CX) * (p.inner || 200) / p.size, p.cy + (y - p.cy) * (p.inner || 200) / p.size] : [x, y]),
    semicircle: p => ellipse(p.size, p.size, CX, p.cy + 220, 360).filter(([, y]) => y <= p.cy + 220 + 0.001),   // dome: flat base closes the polygon
    arch: p => {                                       // semicircle roof + straight walls
      const r = p.size, cy = p.cy - 150, h = p.h || 500;
      return [[CX - r, cy + h], ...ellipse(r, r, CX, cy, 360).filter(([, y]) => y <= cy + 0.001).sort((a, b) => a[0] - b[0]), [CX + r, cy + h]];
    },
    parabola: p => {                                   // arch opening downward, vertex on top
      const hw = p.w || 420, ht = p.h || 700, base = p.cy + 350;
      return Array.from({ length: 121 }, (_, i) => { const t = -1 + i / 60; return [CX + t * hw, base - (1 - t * t) * ht]; });
    },
    lens: p => {                                       // intersection of two big circles
      const off = p.offset || 400, R = p.R || 800, a = circ(CX - off, p.cy, R), b = circ(CX + off, p.cy, R);
      return radial((x, y) => Math.min(a(x, y), b(x, y)), [CX, p.cy]);
    },
    rounded_rect: p => SHAPES.roundedrect(p),
    roundedrect: p => {
      const hw = (p.w || 800) / 2, hh = (p.h || 900) / 2, r = p.r || 120;
      return radial((x, y) => {
        const qx = Math.abs(x - CX) - (hw - r), qy = Math.abs(y - p.cy) - (hh - r);
        return -(Math.hypot(Math.max(qx, 0), Math.max(qy, 0)) + Math.min(Math.max(qx, qy), 0) - r);
      }, [CX, p.cy]);
    },
    infinity: p => {                                   // union of two overlapping circles
      const r = p.r || 260, off = p.offset || 240, a = circ(CX - off, p.cy, r), b = circ(CX + off, p.cy, r);
      return radial((x, y) => Math.max(a(x, y), b(x, y)), [CX, p.cy]);
    }
  };

  // signed distance to polygon (positive inside)
  function field(pts) {
    const n = pts.length;
    return (x, y) => {
      let best = Infinity, inside = false;
      for (let i = 0, j = n - 1; i < n; j = i++) {
        const x1 = pts[j][0], y1 = pts[j][1], x2 = pts[i][0], y2 = pts[i][1];
        if ((y1 > y) !== (y2 > y) && x < (x2 - x1) * (y - y1) / (y2 - y1) + x1) inside = !inside;
        const dx = x2 - x1, dy = y2 - y1, l2 = dx * dx + dy * dy;
        let t = l2 ? ((x - x1) * dx + (y - y1) * dy) / l2 : 0; t = t < 0 ? 0 : t > 1 ? 1 : t;
        const ex = x1 + t * dx - x, ey = y1 + t * dy - y, d2 = ex * ex + ey * ey;
        if (d2 < best) best = d2;
      }
      return (inside ? 1 : -1) * Math.sqrt(best);
    };
  }

  E.physics.ray = {
    create(spec, E) {
      const P = Object.assign({ shape: 'circle', size: 460, cy: H / 2 + 80, ballSpeed: 9, ballR: 20, maxHits: 200, hudLabel: 'HITS', growth: 1, maxBallR: 0, flip: false, gravity: 0.3, vmax: 20, multi: false, maxBalls: 30, accel: 1, maxSpeed: 0, transpose: 0, melody: null, banner: null }, spec.params);
      if (!SHAPES[P.shape]) throw new Error('unknown shape ' + P.shape);
      P.ballR0 = P.ballR; P.ballSpeed0 = P.ballSpeed;
      const rng = E.rng, theme = E.themes[spec.theme];
      const pts = SHAPES[P.shape](P), f = field(pts);
      const xs = pts.map(p => p[0]), ys = pts.map(p => p[1]);
      const bb = { x0: Math.min(...xs), x1: Math.max(...xs), y0: Math.min(...ys), y1: Math.max(...ys) };

      const clip = new Path2D();
      pts.forEach(([x, y], i) => i ? clip.lineTo(x, y) : clip.moveTo(x, y)); clip.closePath();

      const layer = document.createElement('canvas'); layer.width = W; layer.height = H;
      const lctx = layer.getContext('2d');
      const clearLayer = () => { lctx.fillStyle = '#000'; lctx.fillRect(0, 0, W, H); };
      clearLayer();

      let ball = { x: 0, y: 0, vx: 0, vy: 0 }, balls = [ball], gdir = 1, hue = E.hexToHue(spec.colors.c1);
      let winFrame = null, hits = 0, cycles = 0, outside = 0, state = 'draw', stateF = 0, fadeAlpha = 0;

      // melody: array of MIDI notes, or 'rise' = pentatonic climbing with each bounce
      const noteFor = h => P.transpose + (Array.isArray(P.melody) ? P.melody[(h - 1) % P.melody.length] : Math.min(52 + 12 * Math.floor((h - 1) / 5) + [0, 2, 4, 7, 9][(h - 1) % 5], 96));
      function initBall() {
        P.ballR = P.ballR0; P.ballSpeed = P.ballSpeed0;
        for (let k = 0; k < 2000; k++) {                       // random start well inside the shape
          ball.x = bb.x0 + rng() * (bb.x1 - bb.x0); ball.y = bb.y0 + rng() * (bb.y1 - bb.y0);
          if (f(ball.x, ball.y) > P.ballR * 3) break;
        }
        let a; do { a = rng() * TAU; } while (Math.abs(Math.sin(a)) < 0.18 || Math.abs(Math.cos(a)) < 0.18);  // no axis-locked starts
        ball.vx = Math.cos(a) * P.ballSpeed; ball.vy = Math.sin(a) * P.ballSpeed;
        hits = 0; ball.h = 0; balls = [ball]; gdir = 1;
      }

      function segment(x1, y1, x2, y2) {                       // 3-pass glow, drawn incrementally onto the persistent layer
        const hh = (hue + (ball.h || 0)) % 360, col = `hsl(${hh},100%,55%)`;
        [[9, 22, 0.35, col], [4.5, 10, 0.75, col], [1.8, 0, 1, `hsl(${hh},100%,82%)`]].forEach(([w, blur, al, c]) => {
          lctx.save(); lctx.shadowBlur = blur; lctx.shadowColor = col; lctx.strokeStyle = c;
          lctx.lineWidth = w; lctx.lineCap = 'round'; lctx.globalAlpha = al;
          lctx.beginPath(); lctx.moveTo(x1, y1); lctx.lineTo(x2, y2); lctx.stroke(); lctx.restore();
        });
      }

      function bounce(d) {
        const e = 1, gx = f(ball.x + e, ball.y) - f(ball.x - e, ball.y), gy = f(ball.x, ball.y + e) - f(ball.x, ball.y - e);
        const gl = Math.hypot(gx, gy) || 1, nx = gx / gl, ny = gy / gl, dot = ball.vx * nx + ball.vy * ny;
        if (dot >= 0) return;                                  // already leaving the wall
        ball.vx -= 2 * dot * nx; ball.vy -= 2 * dot * ny;
        const s = Math.hypot(ball.vx, ball.vy);                // RULE: renormalise speed after every bounce (flip mode: keep energy, cap at vmax)
        if (P.flip) { if (s > P.vmax) { ball.vx *= P.vmax / s; ball.vy *= P.vmax / s; } gdir = -gdir; } else { ball.vx = ball.vx / s * P.ballSpeed; ball.vy = ball.vy / s * P.ballSpeed; }
        ball.x += nx * (P.ballR - d + 1); ball.y += ny * (P.ballR - d + 1);
        hits++; if (P.multi && balls.length < P.maxBalls) { let a = rng() * TAU, ax = Math.cos(a), ay = Math.sin(a); if (ax * nx + ay * ny < 0) { ax = -ax; ay = -ay; } balls.push({ x: ball.x, y: ball.y, vx: ax * P.ballSpeed, vy: ay * P.ballSpeed, h: balls.length * 47 % 360 }); }
        if (P.melody) E.sfx('note', noteFor(hits)); else E.sfx('ping', hue);
        if (P.growth !== 1) P.ballR *= P.growth;                // growth video: every bounce makes the ball bigger
        if (P.accel !== 1) P.ballSpeed *= P.accel;              // speed-up video: every bounce makes it faster
        if (hits >= P.maxHits || (P.multi && balls.length >= P.maxBalls) || (P.maxBallR && P.ballR >= P.maxBallR) || (P.maxSpeed && P.ballSpeed >= P.maxSpeed)) { state = 'pause'; stateF = 0; if (winFrame === null) winFrame = E.frame; }
      }

      initBall();
      return {
        update() {
          if (state === 'draw') {
            hue = (hue + 0.8) % 360;                           // RULE: hue advances every frame, not per bounce
            for (const b of balls) {
              ball = b; const px = ball.x, py = ball.y;
              if (P.flip) ball.vy += P.gravity * gdir;
              ball.x += ball.vx; ball.y += ball.vy;
              const d = f(ball.x, ball.y);
              if (d < P.ballR) bounce(d);
              if (f(ball.x, ball.y) < 0) outside++;
              segment(px, py, ball.x, ball.y);
            }
            ball = balls[0];
            lctx.fillStyle = 'rgba(0,0,0,0.003)'; lctx.fillRect(0, 0, W, H);
          } else if (state === 'pause') {
            if (++stateF > 180) { state = 'fade'; fadeAlpha = 0; }          // 3 s
          } else {
            fadeAlpha = Math.min(fadeAlpha + 0.016, 1);
            if (fadeAlpha >= 1) { clearLayer(); initBall(); cycles++; state = 'draw'; }
          }
        },
        draw(ctx) {
          ctx.save(); ctx.clip(clip); ctx.drawImage(layer, 0, 0); ctx.restore();
          theme.drawFrame(ctx, pts, hue);
          if (state === 'fade') return; const HUE = hue;
          for (const b of balls) { const ball = b, hue = (HUE + (b.h || 0)) % 360;
          const R = P.ballR, col = `hsl(${hue},100%,60%)`;
          const g = ctx.createRadialGradient(ball.x, ball.y, 0, ball.x, ball.y, R * 4);
          g.addColorStop(0, `hsla(${hue},100%,70%,0.55)`); g.addColorStop(0.4, `hsla(${hue},100%,55%,0.2)`); g.addColorStop(1, `hsla(${hue},100%,40%,0)`);
          ctx.save(); ctx.fillStyle = g; ctx.beginPath(); ctx.arc(ball.x, ball.y, R * 4, 0, TAU); ctx.fill(); ctx.restore();
          ctx.save(); ctx.shadowBlur = 32; ctx.shadowColor = col; ctx.fillStyle = col; ctx.beginPath(); ctx.arc(ball.x, ball.y, R, 0, TAU); ctx.fill(); ctx.restore();
          ctx.save(); ctx.shadowBlur = 14; ctx.shadowColor = '#fff'; ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(ball.x, ball.y, R * 0.42, 0, TAU); ctx.fill(); ctx.restore();
          for (let i = 1; i <= 4; i++) {                       // ghost dots behind the ball
            const gx = ball.x - ball.vx * i * 1.3, gy = ball.y - ball.vy * i * 1.3;
            if (f(gx, gy) <= 5) continue;
            const gh = (hue - i * 8 + 360) % 360;
            ctx.save(); ctx.globalAlpha = 0.28 - i * 0.055; ctx.shadowBlur = 10; ctx.shadowColor = ctx.fillStyle = `hsl(${gh},100%,60%)`;
            ctx.beginPath(); ctx.arc(gx, gy, R * (1 - i * 0.18), 0, TAU); ctx.fill(); ctx.restore();
          }
          }
        },
        overlay(ctx) {
          if (state === 'fade') { ctx.fillStyle = `rgba(0,0,0,${fadeAlpha})`; ctx.fillRect(0, 0, W, H); }
          else if (state === 'pause' && P.banner && theme.drawBanner) theme.drawBanner(ctx, E, P.banner, P.multi ? `${balls.length} BALLS` : `${hits} BOUNCES`, Math.min(stateF / 10, 1));
        },
        hud: () => ({ hue, label: P.hudLabel, value: hits, max: P.maxHits, name: spec.title.toUpperCase(), state,
          title: spec.title.toUpperCase(), accent: `hsl(${hue},100%,65%)`,       // fields for theme loop
          stat1: P.maxBallR ? `SIZE ${Math.round(P.ballR / P.maxBallR * 100)}%` : P.maxSpeed ? `SPEED ${Math.min(Math.round(P.ballSpeed / P.maxSpeed * 100), 100)}%` : `${P.hudLabel} ${hits}`, stat2: P.flip ? `GRAVITY ${gdir > 0 ? 'DOWN' : 'UP'}  ·  ${hits} BOUNCES` : P.multi ? `${balls.length} BALLS  ·  ${hits} BOUNCES` : `${hits} BOUNCES` }),
        debug: () => ({ balls: balls.length, hits, cycles, state, outside, winSec: winFrame === null ? null : winFrame / 60, d: f(ball.x, ball.y), nan: !isFinite(ball.x + ball.y + ball.vx + ball.vy) })
      };
    }
  };
})();
