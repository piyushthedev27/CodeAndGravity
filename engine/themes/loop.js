// theme loop — "Loop Physics": deep navy, bold hook title, big readable counters, Shorts-safe layout
// (title in the top 330px, stats above the bottom 300px where the Shorts UI sits). Ends loop back to the first frame.
(function () {
  const E = window.Engine, TAU = Math.PI * 2;
  const FONT = `'Arial Black','Impact',sans-serif`;

  function wrap(ctx, text, maxW) {
    const lines = []; let line = '';
    text.split(' ').forEach(w => { const t = line ? line + ' ' + w : w; if (ctx.measureText(t).width > maxW && line) { lines.push(line); line = w; } else line = t; });
    return lines.concat(line);
  }

  E.themes.loop = {
    // soft, slow pad underneath the music-box notes (deterministic, replayable offline)
    bed(ac, dest, t0, dur) {
      [65.4, 98, 130.8].forEach((f, i) => {
        const o = ac.createOscillator(), g = ac.createGain(), lp = ac.createBiquadFilter();
        o.type = 'sine'; o.frequency.value = f; lp.type = 'lowpass'; lp.frequency.value = 400;
        o.connect(lp); lp.connect(g); g.connect(dest);
        g.gain.setValueAtTime(0, t0); g.gain.linearRampToValueAtTime(0.05 - i * 0.012, t0 + 1.5); o.start(t0); o.stop(t0 + dur);
      });
    },

    drawFrame(ctx, pts, hue) {                              // container outline for the ray physics
      ctx.save(); ctx.lineJoin = 'round'; ctx.strokeStyle = `hsl(${hue},85%,72%)`; ctx.lineWidth = 8; ctx.shadowBlur = 24; ctx.shadowColor = `hsl(${hue},90%,60%)`;
      ctx.beginPath(); pts.forEach(([x, y], i) => i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)); ctx.closePath(); ctx.stroke(); ctx.restore();
    },

    drawBg(ctx, E) {                                        // spec.bg = {top, bottom, style: grid|dots|stripes|rays|stars, tint}; absent = the original navy look
      const b = (E.spec && E.spec.bg) || {}, W = E.W, H = E.H, g = ctx.createLinearGradient(0, 0, 0, H);
      g.addColorStop(0, b.top || '#0e1530'); g.addColorStop(1, b.bottom || '#04060d');
      ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
      if (!b.style) return;
      ctx.save(); ctx.strokeStyle = ctx.fillStyle = b.tint || 'rgba(255,255,255,0.06)'; ctx.lineWidth = 2;
      if (b.style === 'grid') { for (let x = 0; x <= W; x += 60) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H); ctx.stroke(); } for (let y = 0; y <= H; y += 60) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke(); } }
      else if (b.style === 'dots') { for (let x = 30; x < W; x += 60) for (let y = 30; y < H; y += 60) { ctx.beginPath(); ctx.arc(x, y, 3, 0, 6.2832); ctx.fill(); } }
      else if (b.style === 'stripes') { ctx.lineWidth = 18; for (let k = -H; k < W; k += 90) { ctx.beginPath(); ctx.moveTo(k, 0); ctx.lineTo(k + H, H); ctx.stroke(); } }
      else if (b.style === 'rays') { for (let a = 0; a < 6.2832; a += 6.2832 / 24) { ctx.beginPath(); ctx.moveTo(W / 2, H / 2); ctx.lineTo(W / 2 + Math.cos(a) * 2400, H / 2 + Math.sin(a) * 2400); ctx.lineTo(W / 2 + Math.cos(a + 0.09) * 2400, H / 2 + Math.sin(a + 0.09) * 2400); ctx.closePath(); ctx.fill(); } }
      else if (b.style === 'stars') { for (let i = 0; i < 140; i++) { const x = (i * 7919) % W, y = (i * 104729) % H; ctx.globalAlpha = 0.25 + (i % 5) * 0.12; ctx.beginPath(); ctx.arc(x, y, 1 + (i % 3), 0, 6.2832); ctx.fill(); } }
      ctx.restore();
    },

    // spec.look = "clean": one line of text at the top, readable on frame 1. At the payoff the answer REPLACES it (nothing covers the picture).
    // spec.number = true also shows the one moving number under it. No progress bar, no series line, no second counter.
    drawCleanHUD(ctx, E, info) {
      if (info.none) return;                                  // wide tournament scenes draw their own text
      const W = E.W, a = E._answer && E.frame - E._answer.frame <= 2 && E.frame >= E._answer.frame ? E._answer : null; ctx.save();
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
      let fs = a ? 104 : 84, lines; do { ctx.font = `900 ${fs}px ${FONT}`; lines = wrap(ctx, a ? a.text : info.title, W - 120); fs -= 4; } while (fs > 48 && (lines.length > 2 || lines.some(l => ctx.measureText(l).width > W - 120)));
      const lh = fs * 1.12, y0 = 215 - (lines.length - 1) * lh / 2, pop = a ? 1 + 0.12 * (1 - a.alpha) : 1;
      ctx.translate(W / 2, 215); ctx.scale(pop, pop); ctx.translate(-W / 2, -215);
      lines.forEach((l, i) => { ctx.lineWidth = 18; ctx.strokeStyle = '#000'; ctx.strokeText(l, W / 2, y0 + i * lh); ctx.fillStyle = a ? '#FFD166' : '#fff'; ctx.fillText(l, W / 2, y0 + i * lh); });
      if (E.spec.number && !a) { ctx.font = `900 60px ${FONT}`; ctx.fillStyle = info.accent; ctx.fillText(info.stat1, W / 2, y0 + lines.length * lh + 10, W - 80); }
      ctx.restore();
    },

    // info = { title, stat1, stat2, accent }
    drawHUD(ctx, E, info) {
      if (E.spec.look === 'clean') return this.drawCleanHUD(ctx, E, info);
      const { W, H } = E, intro = Math.min(E.frame / 12, 1), ease = 1 - Math.pow(1 - intro, 3);
      ctx.save(); ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';

      ctx.font = `900 78px ${FONT}`;                          // hook title: pops in over the first 0.2 s
      const lines = wrap(ctx, info.title, W - 150), ly = 170;
      ctx.translate(W / 2, ly + (lines.length - 1) * 45); ctx.scale(0.85 + 0.15 * ease, 0.85 + 0.15 * ease); ctx.globalAlpha = ease;
      lines.forEach((l, i) => {
        const y = (i - (lines.length - 1) / 2) * 92;
        ctx.lineWidth = 16; ctx.strokeStyle = '#04060d'; ctx.strokeText(l, 0, y);
        ctx.fillStyle = '#fff'; ctx.fillText(l, 0, y);
      });
      ctx.restore();

      const spec = E.spec, t = E.frame / 60;
      if (spec.hook && t < 3) {                               // question hook for the first 3 s: pulses, then fades
        ctx.save(); ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
        ctx.globalAlpha = Math.min(1, (3 - t) * 2) * Math.min(1, t * 8 + 0.3);
        const s = 1 + 0.04 * Math.sin(t * 9); ctx.translate(W / 2, 400); ctx.scale(s, s);
        ctx.font = `900 56px ${FONT}`; ctx.lineWidth = 14; ctx.strokeStyle = '#04060d'; ctx.strokeText(spec.hook, 0, 0);
        ctx.fillStyle = info.accent; ctx.shadowBlur = 20; ctx.shadowColor = info.accent; ctx.fillText(spec.hook, 0, 0);
        ctx.restore();
      }
      if (spec.hook) {                                        // progress bar: gives a reason to wait for the payoff (new-format videos only)
        ctx.save(); ctx.fillStyle = 'rgba(255,255,255,0.15)'; ctx.fillRect(150, 345, W - 300, 6);
        ctx.fillStyle = info.accent; ctx.fillRect(150, 345, (W - 300) * Math.min(t / spec.duration, 1), 6); ctx.restore();
      }

      ctx.save(); ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.font = `900 64px ${FONT}`; ctx.shadowBlur = 24; ctx.shadowColor = info.accent; ctx.fillStyle = info.accent;
      ctx.fillText(info.stat1, W / 2, H - 400, W - 80);   // squeeze long team counters to fit
      ctx.shadowBlur = 0; ctx.font = `700 34px ${FONT}`; ctx.fillStyle = 'rgba(255,255,255,0.75)';
      ctx.fillText(info.stat2, W / 2, H - 335);
      if (spec.episode) { ctx.font = `900 30px ${FONT}`; ctx.fillStyle = 'rgba(255,255,255,0.7)'; ctx.fillText(`LOOP PHYSICS #${spec.episode}`, W / 2, H - 285); }   // numbered series (new videos only)
      else { ctx.font = `700 24px ${FONT}`; ctx.fillStyle = 'rgba(255,255,255,0.28)'; ctx.fillText('LOOP PHYSICS', W / 2, H - 290); }
      ctx.restore();
    },

    drawBanner(ctx, E, text, sub, alpha) {                    // big centre text for payoffs
      if (E.spec.look === 'clean') { E._answer = { text, alpha, frame: E.frame }; return; }   // clean look: drawCleanHUD shows it at the top
      ctx.save(); ctx.globalAlpha = alpha; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      let fs = 120; ctx.font = `900 ${fs}px ${FONT}`;
      while (ctx.measureText(text).width > E.W - 120 && fs > 40) { fs -= 4; ctx.font = `900 ${fs}px ${FONT}`; }          // shrink long titles to fit
      ctx.lineWidth = 20; ctx.lineJoin = 'round'; ctx.strokeStyle = '#04060d'; ctx.strokeText(text, E.W / 2, E.H / 2 - 30);
      ctx.fillStyle = '#fff'; ctx.shadowBlur = 40; ctx.shadowColor = '#7CFFCB'; ctx.fillText(text, E.W / 2, E.H / 2 - 30);
      ctx.shadowBlur = 0; ctx.font = `900 52px ${FONT}`; ctx.strokeText(sub, E.W / 2, E.H / 2 + 60); ctx.fillStyle = '#7CFFCB'; ctx.fillText(sub, E.W / 2, E.H / 2 + 60);
      ctx.restore();
    }
  };
})();
