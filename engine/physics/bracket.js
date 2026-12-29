// physics bracket: tournament board for long 16:9 videos. No simulation: it shows who meets whom, who is out, and the champion.
// spec.params: flags [{name, image, legend}], rounds [[flag index...], [winners of round 1...], ...], reveal (round number that pops in, -1 = none), next [a, b] (flag indexes that play next)
(function () {
  const E = window.Engine, W = E.W, H = E.H, FONT = "'Arial Black',Arial,sans-serif";
  E.physics.bracket = {
    create(spec, E) {
      const P = Object.assign({ reveal: -1, next: [], top: 190, bottom: 1030 }, spec.params), N = P.flags.length, R = Math.log2(N);
      const pics = P.flags.map(F => { const c = document.createElement('canvas'); c.width = F.image[0].length * 8; c.height = F.image.length * 8; const g = c.getContext('2d'); F.image.forEach((r, j) => [...r].forEach((ch, i) => { g.fillStyle = F.legend[ch]; g.fillRect(i * 8, j * 8, 8, 8); })); return c; });
      const step = (P.bottom - P.top) / (N / 2), fh = Math.min(118, step * 0.7), col = (W / 2 - 330) / Math.max(R - 1, 1), champ = P.rounds[R] && P.rounds[R][0] !== undefined;
      const pos = (r, i) => { const half = N / 2 ** (r + 1), side = i < half ? 0 : 1, k = i % half, y = P.top + step * 2 ** r * (k + 0.5), x = 150 + r * col; return [side ? W - x : x, y]; };
      let f = 0, dinged = false;
      const alive = i => { let last = 0; P.rounds.forEach((q, r) => { if (q.includes(i)) last = r; }); return last === P.rounds.length - 1 || P.next.includes(i) || P.rounds.every((q, r) => r === 0 || !q.length); };
      return {
        update() { f++; if (P.reveal >= 0 && f === 24 && !dinged) { dinged = true; E.sfx(champ ? 'win' : 'note', 72); } },
        draw(ctx) {
          ctx.save(); ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
          const pop = Math.min(Math.max((f - 12) / 18, 0), 1), ease = 1 - (1 - pop) ** 3, fw = fh * 28 / 18;
          ctx.strokeStyle = 'rgba(255,255,255,0.3)'; ctx.lineWidth = 5;
          for (let r = 0; r < R - 1; r++) for (let i = 0; i < N / 2 ** r; i++) { const [x, y] = pos(r, i), [x2, y2] = pos(r + 1, i >> 1), m = (x + x2) / 2; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(m, y); ctx.lineTo(m, y2); ctx.lineTo(x2, y2); ctx.stroke(); }
          for (let r = 0; r < R; r++) for (let i = 0; i < N / 2 ** r; i++) {
            const [x, y] = pos(r, i), id = (P.rounds[r] || [])[i], show = id !== undefined && (r !== P.reveal || pop > 0), s = r === P.reveal ? 0.6 + 0.4 * ease : 1, w = fw * s, h = fh * s;
            ctx.fillStyle = '#10131c'; ctx.fillRect(x - fw / 2, y - fh / 2, fw, fh); ctx.lineWidth = 3; ctx.strokeStyle = 'rgba(255,255,255,0.35)'; ctx.strokeRect(x - fw / 2, y - fh / 2, fw, fh);
            if (!show) continue;
            const lost = champ ? id !== P.rounds[R][0] : !alive(id), nx = P.next.includes(id) && !(P.rounds[r + 1] || []).includes(id);
            ctx.globalAlpha = lost ? 0.28 : 1; ctx.drawImage(pics[id], x - w / 2, y - h / 2, w, h); ctx.globalAlpha = 1;
            if (nx) { ctx.lineWidth = 8 + 3 * Math.sin(f / 9); ctx.strokeStyle = '#FFD166'; ctx.strokeRect(x - w / 2, y - h / 2, w, h); }
          }
          if (champ) { const id = P.rounds[R][0], w = 560 * (0.6 + 0.4 * ease), h = w * 18 / 28; ctx.shadowBlur = 80; ctx.shadowColor = '#FFD166'; ctx.drawImage(pics[id], W / 2 - w / 2, H / 2 + 40 - h / 2, w, h); ctx.shadowBlur = 0; ctx.lineWidth = 12; ctx.strokeStyle = '#FFD166'; ctx.strokeRect(W / 2 - w / 2, H / 2 + 40 - h / 2, w, h); }
          ctx.font = `900 80px ${FONT}`; ctx.lineWidth = 16; ctx.strokeStyle = '#000'; ctx.strokeText(spec.title.toUpperCase(), W / 2, 95, W - 160); ctx.fillStyle = champ ? '#FFD166' : '#fff'; ctx.fillText(spec.title.toUpperCase(), W / 2, 95, W - 160);
          ctx.restore();
        },
        hud: () => ({ none: true }), debug: () => ({ winSec: null, outside: 0, nan: false })
      };
    }
  };
})();
