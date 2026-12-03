// physics orbit: PLANETS LINE UP. Planet i goes round (n0 + n-1-i) times in one cycle (inner ones faster), so they scatter and all return to one line
// exactly at the end (the loop). A planet rings when it passes the top. spec.params: n, n0, cyc
(function () {
  const E = window.Engine, W = E.W, TAU = Math.PI * 2;
  E.physics.orbit = {
    create(spec, E) {
      const P = Object.assign({ n: 9, n0: 3, cyc: 32, r0: 90, r1: 480, cy: 940 }, spec.params);
      const theme = E.themes[spec.theme], n = P.n, cyc = P.cyc * 60, cx = W / 2;
      const turns = i => P.n0 + n - 1 - i, rad = i => P.r0 + (P.r1 - P.r0) * i / (n - 1), size = i => 15 + (i * 7) % 17;
      let f = 0, passes = 0, winFrame = null;
      const at = (i, fr) => { const a = -TAU / 4 + TAU * turns(i) * (fr % cyc) / cyc; return [cx + rad(i) * Math.cos(a), P.cy + rad(i) * Math.sin(a)]; };
      return {
        update() {
          f++;
          for (let i = 0; i < n; i++) if (Math.floor(turns(i) * f / cyc) > Math.floor(turns(i) * (f - 1) / cyc)) { passes++; E.sfx('note', 60 + i); }
          if (winFrame === null && f >= cyc - 120) { winFrame = E.frame; E.sfx('win', 0); }
        },
        draw(ctx) {
          ctx.save();
          ctx.strokeStyle = 'rgba(255,255,255,0.14)'; ctx.lineWidth = 2;
          for (let i = 0; i < n; i++) { ctx.beginPath(); ctx.arc(cx, P.cy, rad(i), 0, TAU); ctx.stroke(); }
          ctx.strokeStyle = 'rgba(255,255,255,0.3)'; ctx.setLineDash([10, 14]); ctx.beginPath(); ctx.moveTo(cx, P.cy); ctx.lineTo(cx, P.cy - P.r1 - 20); ctx.stroke(); ctx.setLineDash([]);
          ctx.fillStyle = '#FFD166'; ctx.shadowBlur = 60; ctx.shadowColor = '#FFB020'; ctx.beginPath(); ctx.arc(cx, P.cy, 48, 0, TAU); ctx.fill(); ctx.shadowBlur = 0;
          for (let i = 0; i < n; i++) {
            const c = `hsl(${(i / n) * 320},80%,64%)`;
            for (let k = 18; k > 0; k--) { const [x, y] = at(i, f - k + cyc); ctx.globalAlpha = 0.25 * (1 - k / 19); ctx.fillStyle = c; ctx.beginPath(); ctx.arc(x, y, size(i) * (1 - k / 30), 0, TAU); ctx.fill(); }
            const [x, y] = at(i, f); ctx.globalAlpha = 1; ctx.fillStyle = c; ctx.shadowBlur = 18; ctx.shadowColor = c; ctx.beginPath(); ctx.arc(x, y, size(i), 0, TAU); ctx.fill(); ctx.shadowBlur = 0;
          }
          ctx.restore();
          if (winFrame !== null) theme.drawBanner(ctx, E, 'ALL LINED UP', `${n} PLANETS`, Math.min((E.frame - winFrame) / 20, 1) * 0.9);
        },
        hud: () => ({ title: spec.title.toUpperCase(), accent: '#FFD166', stat1: `LINE UP IN ${Math.max(0, Math.ceil((cyc - f) / 60))}s`, stat2: `${n} PLANETS` }),
        debug: () => ({ f, passes, winFrame, winSec: winFrame === null ? null : winFrame / 60, outside: 0, nan: false })
      };
    }
  };
})();
