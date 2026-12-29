// physics planetrace: PLANET RACE for long 16:9 videos. 4 worlds run along 4 lanes. Each one has the same average speed but its own random gusts, so any of them can win.
// The scene ends when the first `adv`+1 worlds have crossed the line (heat: top `adv` advance; final: adv = 1). `board` instead shows a title card with the worlds that are still in.
// spec.params: bodies [{name, color, size, ring}], adv, T (nominal seconds), gust, hold (frames), top, bottom, board {ids, champ}
(function () {
  const E = window.Engine, W = E.W, H = E.H, TAU = Math.PI * 2, FONT = "'Arial Black',Arial,sans-serif";
  E.physics.planetrace = {
    create(spec, E) {
      const P = Object.assign({ adv: 1, T: 15, gust: 0.55, hold: 0, top: 210, bottom: 1010, x0: 470, x1: 1760, board: null, titleY: 100, ts: 1, labelAbove: 0 }, spec.params), B = P.bodies, n = B.length, rng = E.rng;
      const text = (ctx, s, x, y, size, color, max) => { ctx.font = `900 ${size}px ${FONT}`; ctx.lineWidth = size / 5; ctx.lineJoin = 'round'; ctx.strokeStyle = '#000'; ctx.strokeText(s, x, y, max); ctx.fillStyle = color; ctx.fillText(s, x, y, max); };
      const stars = Array.from({ length: 90 }, () => [rng() * W, rng() * H, 0.5 + rng() * 1.6, rng() * TAU]);
      const body = (ctx, b, x, y, r, a = 1) => {
        ctx.save(); ctx.globalAlpha = a; ctx.shadowBlur = 26; ctx.shadowColor = b.color; ctx.fillStyle = b.color; ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.fill(); ctx.shadowBlur = 0;
        const g = ctx.createRadialGradient(x - r * 0.35, y - r * 0.35, r * 0.1, x, y, r * 1.05); g.addColorStop(0, 'rgba(255,255,255,0.22)'); g.addColorStop(1, 'rgba(0,0,0,0.4)'); ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.fill();
        if (b.ring) { ctx.strokeStyle = 'rgba(240,220,170,0.85)'; ctx.lineWidth = r * 0.16; ctx.beginPath(); ctx.ellipse(x, y, r * 1.85, r * 0.5, -0.35, 0, TAU); ctx.stroke(); }
        ctx.restore();
      };
      const sky = (ctx) => { stars.forEach(s => { ctx.globalAlpha = 0.35 + 0.3 * Math.sin(E.frame / 40 + s[3]); ctx.fillStyle = '#fff'; ctx.fillRect(s[0], s[1], s[2], s[2]); }); ctx.globalAlpha = 1; };
      const hb = P.board;
      if (hb) return {
        update() { if (E.frame === 24) E.sfx(hb.champ ? 'win' : 'note', 72); },
        draw(ctx) {
          ctx.save(); ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; sky(ctx);
          const ease = 1 - (1 - Math.min(E.frame / 24, 1)) ** 3;
          if (hb.champ) { const b = B[hb.ids[0]]; body(ctx, b, W / 2, H / 2 + 60, 190 * (0.6 + 0.4 * ease) * b.size); text(ctx, spec.title.toUpperCase(), W / 2, 110, 82, '#fff', W - 160); }
          else {
            text(ctx, spec.title.toUpperCase(), W / 2, 110, 82, '#fff', W - 160);
            const k = hb.ids.length, cols = k > 8 ? 8 : k, rows = Math.ceil(k / cols), cw = (W - 200) / cols, ch = 340;
            hb.ids.forEach((id, i) => { const x = 100 + cw * ((i % cols) + 0.5), y = 540 + (Math.floor(i / cols) - (rows - 1) / 2) * ch, b = B[id]; body(ctx, b, x, y - 30, 54 * b.size * (b.ring ? 0.75 : 1) * ease); text(ctx, b.name, x, y + 90, 40, '#fff', cw - 20); });
          }
          ctx.restore();
        },
        hud: () => ({ none: true }), debug: () => ({ winSec: null, outside: 0, nan: false })
      };
      // each world: progress p (0..1), speed = 1/T * (1 + gust * noise), where noise = three slow waves + two short bursts, all drawn from the seed
      const W3 = B.map(() => [0, 1, 2].map(() => ({ w: 0.25 + rng() * 0.9, ph: rng() * TAU, a: [0.5, 0.3, 0.2][0] })));
      W3.forEach(w => w.forEach((c, i) => c.a = [0.5, 0.3, 0.2][i]));
      const bursts = B.map(() => [0, 1].map(() => ({ t: 2 + rng() * (P.T - 4), up: rng() < 0.5 ? 1 : -1 })));
      const p = B.map(() => 0), done = B.map(() => -1), order = [];
      let f = 0, winFrame = null, lead = -1, leadChanges = 0, gap = 0;
      const speed = (i, t) => { let g = 0; W3[i].forEach(c => g += c.a * Math.sin(c.w * t + c.ph)); bursts[i].forEach(u => { const d = t - u.t; if (d > 0 && d < 1.2) g += 1.1 * u.up * Math.sin(d / 1.2 * Math.PI); }); return Math.max(0.15, 1 + P.gust * g) / P.T; };
      const lane = i => P.top + (P.bottom - P.top) * (i + 0.5) / n, X = q => P.x0 + (P.x1 - P.x0) * q, R = i => 46 * B[i].size;
      const place = i => order.indexOf(i) + 1;
      return {
        update() {
          if (E.frame < P.hold) return;
          f++; const t = f / 60;
          for (let i = 0; i < n; i++) if (done[i] < 0) {
            p[i] = Math.min(1, p[i] + speed(i, t) / 60);
            if (p[i] >= 1) { done[i] = f; order.push(i); E.sfx('note', 60 + 4 * order.length); }
          }
          const l = p.indexOf(Math.max(...p)); if (l !== lead && order.length === 0) { if (lead >= 0) leadChanges++; lead = l; }
          if (winFrame === null && order.length >= P.adv + 1) { winFrame = E.frame; gap = done[order[P.adv]] - done[order[P.adv - 1]]; E.sfx('win', 0); }
        },
        draw(ctx) {
          ctx.save(); ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; sky(ctx);
          const won = winFrame !== null, ahead = Math.max(...p);
          text(ctx, won ? (P.adv === 1 ? `${B[order[0]].name} WINS` : `${B[order[0]].name} AND ${B[order[1]].name} GO THROUGH`) : spec.title.toUpperCase(), W / 2, P.titleY, (won ? 92 : 82) * P.ts, won ? '#FFD166' : '#fff', W - 120);
          for (let i = 0; i < n; i++) {
            const y = lane(i), pl = place(i), out = won && (pl === 0 || pl > P.adv), on = !won ? p[i] === ahead && ahead > 0 : pl > 0 && pl <= P.adv;
            ctx.strokeStyle = 'rgba(255,255,255,0.12)'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(P.x0 - 40, y); ctx.lineTo(P.x1 + 60, y); ctx.stroke();
            if (P.labelAbove) { ctx.textAlign = 'left'; text(ctx, B[i].name, P.x0 - 40, y - R(i) - 38, 46, on ? '#FFD166' : '#fff', P.x1 - P.x0); } else { ctx.textAlign = 'right'; text(ctx, B[i].name, P.x0 - 100, y, 46, on ? '#FFD166' : '#fff', 350); } ctx.textAlign = 'center';
            ctx.globalAlpha = out ? 0.35 : 1;
            for (let k = 14; k > 0; k--) { ctx.globalAlpha = (out ? 0.35 : 1) * 0.16 * (1 - k / 15); ctx.fillStyle = B[i].color; ctx.beginPath(); ctx.arc(X(Math.max(0, p[i] - k * 0.004)), y, R(i) * (1 - k / 22), 0, TAU); ctx.fill(); }
            ctx.globalAlpha = out ? 0.35 : 1; body(ctx, B[i], X(p[i]), y, R(i));
            if (pl > 0) text(ctx, ['1st', '2nd', '3rd', '4th'][pl - 1], X(1) + 100, y, 44, pl <= P.adv ? '#FFD166' : '#aaa', 120);
            ctx.globalAlpha = 1;
          }
          for (let r = 0; r < 16; r++) for (let c = 0; c < 2; c++) { ctx.fillStyle = (r + c) % 2 ? '#fff' : '#111'; ctx.fillRect(P.x1 + 12 + c * 14, P.top + (P.bottom - P.top) * r / 16, 14, (P.bottom - P.top) / 16); }
          ctx.restore();
        },
        hud: () => ({ none: true }),
        debug: () => ({ f, winFrame, winSec: winFrame === null ? null : (winFrame - P.hold) / 60, order: order.slice(), gap, leadChanges, outside: 0, nan: p.some(Number.isNaN) })
      };
    }
  };
})();
