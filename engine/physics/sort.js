// physics sort: SORT RACE. The same shuffled bars are sorted by three methods side by side at the same speed (one compare or write per step).
// The note follows the height of the bar being written. spec.params: n, winSec (second at which the last method finishes)
(function () {
  const E = window.Engine, W = E.W;
  // each returns the list of steps: [i, j] = look at two bars, [i, j, k, v, ...] = look, then write value v at k
  function record(kind, src) {
    const a = src.slice(), ops = [], n = a.length;
    const look = (i, j) => ops.push([i, j]), set = (k, v) => { a[k] = v; ops.push([k, k, k, v]); };
    const swap = (i, j) => { const x = a[i], y = a[j]; set(i, y); set(j, x); };
    if (kind === 'QUICK') {
      (function q(lo, hi) {
        if (lo >= hi) return;
        swap((lo + hi) >> 1, hi); let p = lo;
        for (let i = lo; i < hi; i++) { look(i, hi); if (a[i] < a[hi]) { if (i !== p) swap(i, p); p++; } }
        swap(p, hi); q(lo, p - 1); q(p + 1, hi);
      })(0, n - 1);
    } else if (kind === 'HEAP') {
      const sink = (i, end) => { for (;;) { let c = 2 * i + 1; if (c >= end) return; if (c + 1 < end) { look(c, c + 1); if (a[c + 1] > a[c]) c++; } look(i, c); if (a[i] >= a[c]) return; swap(i, c); i = c; } };
      for (let i = (n >> 1) - 1; i >= 0; i--) sink(i, n);
      for (let end = n - 1; end > 0; end--) { swap(0, end); sink(0, end); }
    } else {
      (function m(lo, hi) {
        if (hi - lo < 2) return;
        const mid = (lo + hi) >> 1; m(lo, mid); m(mid, hi);
        const l = a.slice(lo, mid), r = a.slice(mid, hi); let i = 0, j = 0;
        for (let k = lo; k < hi; k++) { look(lo + i, mid + j); set(k, j >= r.length || (i < l.length && l[i] <= r[j]) ? l[i++] : r[j++]); }
      })(0, n);
    }
    return ops;
  }
  E.physics.sort = {
    create(spec, E) {
      const P = Object.assign({ n: 56, winSec: 22, top: 470, panelH: 270, gap: 50 }, spec.params);
      const theme = E.themes[spec.theme], rng = E.rng, n = P.n, x0 = 90, bw = (W - 2 * x0) / n;
      const src = Array.from({ length: n }, (_, i) => i + 1);
      for (let i = n - 1; i > 0; i--) { const j = Math.floor(rng() * (i + 1)); [src[i], src[j]] = [src[j], src[i]]; }
      const lanes = ['MERGE', 'QUICK', 'HEAP'].map(name => ({ name, ops: record(name, src), a: src.slice(), at: 0, hot: [], done: null }));
      const rate = Math.max(...lanes.map(l => l.ops.length)) / (P.winSec * 60);
      let f = 0, winFrame = null, order = [], lastTick = -9;
      return {
        update() {
          f++;
          lanes.forEach((l, li) => {
            if (l.done !== null) return;
            const upto = Math.min(l.ops.length, Math.floor(f * rate));
            for (; l.at < upto; l.at++) {
              const [i, j, k, v] = l.ops[l.at]; l.hot = [i, j];
              if (k !== undefined) { l.a[k] = v; if (f - lastTick >= 6) { lastTick = f; E.sfx('note', 55 + Math.round(24 * v / n)); } }
            }
            if (l.at >= l.ops.length) { l.done = f; l.hot = []; order.push(li); E.sfx('shatter', 0); }
          });
          if (winFrame === null && order.length === lanes.length) { winFrame = E.frame; E.sfx('win', 0); }
        },
        draw(ctx) {
          lanes.forEach((l, li) => {
            const base = P.top + li * (P.panelH + P.gap) + P.panelH;
            l.a.forEach((v, i) => {
              const h = (P.panelH - 50) * v / n;
              ctx.fillStyle = l.hot.includes(i) ? '#ffffff' : `hsl(${(v / n) * 290},88%,${l.done === null ? 58 : 66}%)`;
              ctx.fillRect(x0 + i * bw + 1, base - h, bw - 2, h);
            });
            ctx.fillStyle = '#fff'; ctx.textAlign = 'left'; ctx.textBaseline = 'top'; ctx.font = "900 40px 'Arial Black',sans-serif";
            const place = order.indexOf(li);
            ctx.fillText(`${l.name} SORT${place >= 0 ? `  #${place + 1}` : ''}`, x0, base - P.panelH);
          });
          if (winFrame !== null) theme.drawBanner(ctx, E, `${lanes[order[0]].name} WINS`, 'DID YOU PICK IT?', Math.min((E.frame - winFrame) / 20, 1));
        },
        hud: () => ({ title: spec.title.toUpperCase(), accent: '#FFD166', stat1: `${order.length} / 3 SORTED`, stat2: `${n} BARS, SAME SPEED` }),
        debug: () => ({ f, order: order.map(i => lanes[i].name), done: lanes.map(l => l.done), sorted: lanes.every(l => l.done === null || l.a.every((v, i) => v === i + 1)), winFrame, winSec: winFrame === null ? null : winFrame / 60, outside: 0, nan: lanes.some(l => l.done !== null && l.a.some((v, i) => v !== i + 1)) })
      };
    }
  };
})();
