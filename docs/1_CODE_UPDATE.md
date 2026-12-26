# 1. Code update for CodeAndGravity

Written 26 Dec 2026, against commit `ec62bba`. Nothing in your GitHub repo has been changed: you apply this yourself.

**Safe for old videos:** the new look is off unless a spec says `"look": "clean"`. I compared frames of specs 01-92 before and after the update, and all 92 were identical.

## How to apply it

**Way A (fastest).** Save `code_update.patch` in the project folder, then:

```
git pull
git checkout -b clean-look
git apply --check code_update.patch
git apply code_update.patch
```

If `--check` prints an error, the files have changed since my copy. Use way B.

**Way B.** Give this file to Claude Code in your project and say: "Apply every change in this file, then run the checks at the end." Lines starting with `-` are removed and lines starting with `+` are added.

## Mistakes found in the code

| # | Problem | Where | Fix below |
|---|---|---|---|
| 1 | **The action is small.** Across 97 videos it fills a median of 44% of the screen height. Dominoes 95 fills 25%, because the code can shrink a chain but never enlarge it. | `dominoes.js`, `runtime.js` | A, B |
| 2 | **Nothing happens at the start.** In 30 of 97 videos under 0.5% of the screen changes in the first half second. Dominoes wait 40 frames. The title is also invisible on the first frame. | `dominoes.js`, `loop.js` | A, B |
| 3 | **Long dead ending.** After the payoff most videos hold for about 4 seconds. In 34 of 97 videos that is 20% or more of the length. | `winHold: 200`, `seed_search.py` | B, C, E |
| 4 | **The answer covers the payoff.** The big banner is drawn on top of the finished picture. | `drawBanner` in `loop.js` | A |
| 5 | **Flag videos are over too early.** Germany (84) is 95% complete at 5.2 s, then takes until 14.3 s to finish the last squares. | `paint.js` settings | C |
| 6 | **"BACK IN SYNC" appears 2.5 s before the pendulums line up.** | `pendulum.js` | B |
| 7 | **Too much text:** title, counter, second counter and series number, all the time. | `loop.js` | A |
| 8 | **Video 100 breaks the tools.** They read only the first two digits, so 100 is read as 10 and never gets its own upload entry. I reproduced this. | 5 files | E |
| 9 | **Wrong pinned question.** The pin tool would ask "Which song is this?" on flag, domino, team and pendulum videos. | `yt_pin_comment.py` | F |
| 10 | Videos render at 30 fps although the engine runs at 60. | `render.py` | E |

Mistakes 1-7 are design problems. I can prove they exist, but not that they cause the low views. The January test in file 3 checks that.

## A. Clean look and zoom

- `"look": "clean"`: one line of text, visible from the first frame. At the payoff the answer replaces it, so nothing covers the picture.
- `"number": true`: also shows the one moving number.
- `"view": {"zoom": 1.1, "x": 540, "y": 920, "toY": 960}`: enlarges the action in any format.

```diff
diff --git a/engine/runtime.js b/engine/runtime.js
index 02db457..eb9203d 100644
--- a/engine/runtime.js
+++ b/engine/runtime.js
@@ -169,5 +169,8 @@
     const ctx = E.ctx, spec = E.spec;
     E.theme.drawBg(ctx, E);
+    const v = spec.view;                                        // spec.view = {zoom, x, y, toY}: enlarge the action; sim point (x, y) lands on the screen centre line at toY
+    if (v) { ctx.save(); ctx.translate(W / 2, v.toY || 960); ctx.scale(v.zoom || 1, v.zoom || 1); ctx.translate(-(v.x || W / 2), -(v.y || H / 2)); }
     E.sim.draw(ctx, E);
+    if (v) ctx.restore();
     E.theme.drawHUD(ctx, E, E.sim.hud());
     if (E.sim.overlay) E.sim.overlay(ctx);
diff --git a/engine/themes/loop.js b/engine/themes/loop.js
index 653bf96..605f3c7 100644
--- a/engine/themes/loop.js
+++ b/engine/themes/loop.js
@@ -41,6 +41,20 @@
     },
 
+    // spec.look = "clean": one line of text at the top, readable on frame 1. At the payoff the answer REPLACES it (nothing covers the picture).
+    // spec.number = true also shows the one moving number under it. No progress bar, no series line, no second counter.
+    drawCleanHUD(ctx, E, info) {
+      const W = E.W, a = E._answer && E.frame - E._answer.frame <= 2 && E.frame >= E._answer.frame ? E._answer : null; ctx.save();
+      ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
+      let fs = a ? 104 : 84, lines; do { ctx.font = `900 ${fs}px ${FONT}`; lines = wrap(ctx, a ? a.text : info.title, W - 120); fs -= 4; } while (fs > 48 && (lines.length > 2 || lines.some(l => ctx.measureText(l).width > W - 120)));
+      const lh = fs * 1.12, y0 = 215 - (lines.length - 1) * lh / 2, pop = a ? 1 + 0.12 * (1 - a.alpha) : 1;
+      ctx.translate(W / 2, 215); ctx.scale(pop, pop); ctx.translate(-W / 2, -215);
+      lines.forEach((l, i) => { ctx.lineWidth = 18; ctx.strokeStyle = '#000'; ctx.strokeText(l, W / 2, y0 + i * lh); ctx.fillStyle = a ? '#FFD166' : '#fff'; ctx.fillText(l, W / 2, y0 + i * lh); });
+      if (E.spec.number && !a) { ctx.font = `900 60px ${FONT}`; ctx.fillStyle = info.accent; ctx.fillText(info.stat1, W / 2, y0 + lines.length * lh + 10, W - 80); }
+      ctx.restore();
+    },
+
     // info = { title, stat1, stat2, accent }
     drawHUD(ctx, E, info) {
+      if (E.spec.look === 'clean') return this.drawCleanHUD(ctx, E, info);
       const { W, H } = E, intro = Math.min(E.frame / 12, 1), ease = 1 - Math.pow(1 - intro, 3);
       ctx.save(); ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
@@ -81,4 +95,5 @@
 
     drawBanner(ctx, E, text, sub, alpha) {                    // big centre text for payoffs
+      if (E.spec.look === 'clean') { E._answer = { text, alpha, frame: E.frame }; return; }   // clean look: drawCleanHUD shows it at the top
       ctx.save(); ctx.globalAlpha = alpha; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
       let fs = 120; ctx.font = `900 ${fs}px ${FONT}`;
```

## B. Dominoes and pendulum

New settings: `fill` (half the width in pixels, 505 fills the screen), `done` (the answer text) and `early` (how many frames before the end the answer shows).

```diff
diff --git a/engine/physics/dominoes.js b/engine/physics/dominoes.js
index e4e3faf..28f59d1 100644
--- a/engine/physics/dominoes.js
+++ b/engine/physics/dominoes.js
@@ -19,5 +19,5 @@
         while (s > 0) { const a = sq && at(th), z = sq && at(th + 0.002), ds = sq ? Math.hypot(z[0] - a[0], z[1] - a[1]) : Math.hypot(P.b, P.b * th) * 0.002; s -= ds; th += 0.002; }
       }
-      const rmax = Math.max(...doms.map(d => (sq ? Math.max(Math.abs(d.x), Math.abs(d.y)) : Math.hypot(d.x, d.y)) + d.L / 2)), sc = Math.min(1, P.maxR / rmax);
+      const rmax = Math.max(...doms.map(d => (sq ? Math.max(Math.abs(d.x), Math.abs(d.y)) : Math.hypot(d.x, d.y)) + d.L / 2)), sc = P.fill ? P.fill / rmax : Math.min(1, P.maxR / rmax);   // fill: scale a short chain UP too (half width in px)
       doms.forEach(d => { d.x *= sc; d.y *= sc; d.L *= sc; d.Hh *= sc; d.thick *= sc; d.gap *= sc; });
       let f, state, stateF, fallen, winFrame = null, lastTick = -9;
@@ -53,5 +53,5 @@
           }
           ctx.restore();
-          if (state === 'win') theme.drawBanner(ctx, E, `${N} DOMINOES`, 'EACH ONE BIGGER', Math.min(stateF / 10, 1));
+          if (state === 'win') theme.drawBanner(ctx, E, P.done || `${N} DOMINOES`, 'EACH ONE BIGGER', Math.min(stateF / 10, 1));
         },
         hud: () => ({ title: spec.title.toUpperCase(), accent: `hsl(${(fallen / N) * 300},90%,65%)`, stat1: `${fallen} / ${N}`, stat2: 'DOMINOES FALLEN' }),
diff --git a/engine/physics/pendulum.js b/engine/physics/pendulum.js
index b3a997e..0dc75bf 100644
--- a/engine/physics/pendulum.js
+++ b/engine/physics/pendulum.js
@@ -6,5 +6,5 @@
   E.physics.pendulum = {
     create(spec, E) {
-      const P = Object.assign({ n: 21, n0: 10, cyc: 36, amp: 500, dotR: 17, trail: 26, cy: H / 2 - 40, margin: 80 }, spec.params);
+      const P = Object.assign({ n: 21, n0: 10, cyc: 36, amp: 500, dotR: 17, trail: 26, cy: H / 2 - 40, margin: 80, early: 150 }, spec.params);
       const theme = E.themes[spec.theme], n = P.n, cyc = P.cyc * 60, xs = i => P.margin + (W - 2 * P.margin) * i / (n - 1);
       let f = 0, winFrame = null, prev = new Array(n).fill(P.amp), hist = Array.from({ length: n }, () => []), lastTick = -9, crossings = 0;
@@ -18,5 +18,5 @@
             prev[i] = y;
           }
-          if (winFrame === null && f >= cyc - 150) { winFrame = E.frame; E.sfx('win', 0); }
+          if (winFrame === null && f >= cyc - P.early) { winFrame = E.frame; E.sfx('win', 0); }
         },
         draw(ctx) {
@@ -31,5 +31,5 @@
           }
           ctx.restore();
-          if (f > cyc - 150) theme.drawBanner(ctx, E, 'BACK IN SYNC', `${n} PENDULUMS`, Math.min((f - (cyc - 150)) / 20, 1));
+          if (f > cyc - P.early) theme.drawBanner(ctx, E, 'BACK IN SYNC', `${n} PENDULUMS`, Math.min((f - (cyc - P.early)) / 20, 1));
         },
         hud: () => ({ title: spec.title.toUpperCase(), accent: `hsl(${(f / cyc) * 300},90%,65%)`, stat1: `${n} PENDULUMS`, stat2: `${Math.floor((f % cyc) / 60)}s / ${P.cyc}s` }),
```

## C. January videos 93-97

All five now use the clean look and stop within 0.8 s of the payoff.

| Video | Length before | Length now |
|---|---|---|
| 93 basketball | 13.0 s | 11.7 s |
| 94 red vs blue | 17.1 s | 11.6 s |
| 95 dominoes | 15.8 s | 10.4 s |
| 96 doors | 14.6 s | 11.4 s |
| 97 pendulum | 14.0 s | 14.0 s |

```diff
diff --git a/specs/v1/93_short_basket.json b/specs/v1/93_short_basket.json
index b71ac92..60cfbe4 100644
--- a/specs/v1/93_short_basket.json
+++ b/specs/v1/93_short_basket.json
@@ -4,5 +4,5 @@
   "physics": "basket",
   "seed": 1,
-  "duration": 13,
+  "duration": 11.7,
   "end": "loop",
   "colors": {
@@ -50,5 +50,6 @@
         2
       ]
-    ]
+    ],
+    "winHold": 45
   },
   "qa": {
@@ -91,8 +92,8 @@
   "episode": 93,
   "bg": {
-    "top": "#2a0d1f",
-    "bottom": "#0b0309",
-    "style": "rays",
-    "tint": "rgba(255,140,200,0.05)"
-  }
+    "top": "#07080d",
+    "bottom": "#000000"
+  },
+  "look": "clean",
+  "number": true
 }
\ No newline at end of file
diff --git a/specs/v1/94_short_underdog.json b/specs/v1/94_short_underdog.json
index 1caa753..0da0c5b 100644
--- a/specs/v1/94_short_underdog.json
+++ b/specs/v1/94_short_underdog.json
@@ -4,5 +4,5 @@
   "physics": "teams",
   "seed": 14,
-  "duration": 17.08,
+  "duration": 11.6,
   "end": "loop",
   "colors": {
@@ -23,5 +23,7 @@
     ],
     "sure": true,
-    "sub": "INFECTED EVERYONE"
+    "sub": "INFECTED EVERYONE",
+    "winHold": 45,
+    "cy": 990
   },
   "qa": {
@@ -64,8 +66,8 @@
   "episode": 94,
   "bg": {
-    "top": "#2b0f12",
-    "bottom": "#0c0405",
-    "style": "grid",
-    "tint": "rgba(255,150,150,0.045)"
-  }
+    "top": "#07080d",
+    "bottom": "#000000"
+  },
+  "look": "clean",
+  "number": true
 }
\ No newline at end of file
diff --git a/specs/v1/95_short_dominoes.json b/specs/v1/95_short_dominoes.json
index ed05211..a4611cd 100644
--- a/specs/v1/95_short_dominoes.json
+++ b/specs/v1/95_short_dominoes.json
@@ -1,8 +1,8 @@
 {
-  "title": "1 domino knocks 60",
+  "title": "Will the last one fall?",
   "theme": "loop",
   "physics": "dominoes",
   "seed": 1,
-  "duration": 15.75,
+  "duration": 10.35,
   "end": "loop",
   "colors": {
@@ -18,6 +18,12 @@
   "params": {
     "n": 60,
-    "fall0": 10,
-    "fallK": 0.17
+    "fall0": 8,
+    "fallK": 0.17,
+    "tip": 1,
+    "fill": 505,
+    "cy": 960,
+    "winHold": 45,
+    "resetFrames": 1,
+    "done": "ALL 60 FELL"
   },
   "qa": {
@@ -60,8 +66,8 @@
   "episode": 95,
   "bg": {
-    "top": "#0d2a1f",
-    "bottom": "#030c08",
-    "style": "stripes",
-    "tint": "rgba(140,255,200,0.04)"
-  }
+    "top": "#07080d",
+    "bottom": "#000000"
+  },
+  "look": "clean",
+  "number": true
 }
\ No newline at end of file
diff --git a/specs/v1/96_short_doors.json b/specs/v1/96_short_doors.json
index 676cec2..7d562b0 100644
--- a/specs/v1/96_short_doors.json
+++ b/specs/v1/96_short_doors.json
@@ -1,8 +1,8 @@
 {
-  "title": "Which door wins? A, B or C",
+  "title": "Which door catches 5 first?",
   "theme": "loop",
   "physics": "doors",
   "seed": 53,
-  "duration": 14.55,
+  "duration": 11.4,
   "end": "loop",
   "colors": {
@@ -18,5 +18,6 @@
   "params": {
     "goal": 5,
-    "dropEvery": 30
+    "dropEvery": 30,
+    "winHold": 45
   },
   "qa": {
@@ -59,8 +60,8 @@
   "episode": 96,
   "bg": {
-    "top": "#0d1f3a",
-    "bottom": "#02060e",
-    "style": "dots",
-    "tint": "rgba(140,190,255,0.06)"
-  }
+    "top": "#07080d",
+    "bottom": "#000000"
+  },
+  "look": "clean",
+  "number": true
 }
\ No newline at end of file
diff --git a/specs/v1/97_short_pendulum.json b/specs/v1/97_short_pendulum.json
index 38993a1..3e4cd2a 100644
--- a/specs/v1/97_short_pendulum.json
+++ b/specs/v1/97_short_pendulum.json
@@ -19,10 +19,14 @@
     "n": 9,
     "n0": 6,
-    "cyc": 14
+    "cyc": 14,
+    "early": 30,
+    "dotR": 26,
+    "trail": 34,
+    "cy": 920
   },
   "qa": {
     "winSec": [
       10,
-      14
+      14.5
     ]
   },
@@ -60,8 +64,13 @@
   "episode": 97,
   "bg": {
-    "top": "#1f1a0d",
-    "bottom": "#0a0803",
-    "style": "grid",
-    "tint": "rgba(255,230,140,0.045)"
+    "top": "#07080d",
+    "bottom": "#000000"
+  },
+  "look": "clean",
+  "view": {
+    "zoom": 1.1,
+    "x": 540,
+    "y": 920,
+    "toY": 960
   }
 }
\ No newline at end of file
```

**For any new "Which flag is it?" video,** put these in `params`: `"balls": 7, "home": 0.6, "homeAfter": 0.4, "winHold": 45`. In my test Germany finished at 9.6 s and Mexico at 8.3 s, with squares filling until the end. Also add `"look": "clean"`.

## D. New format: flag race

Two flags, one ball each. Every 45 lit squares add another ball, so both flags speed up. The first full flag wins.

**New file `engine/physics/flagrace.js`:**

```js
// physics flagrace: TWO FLAGS, WHICH FILLS FIRST? One ball starts in each flag. A ball lights every cell it touches, and every `every` cells add one more ball,
// so both boards speed up. The first full flag wins. Win -> the winner pulses, the loser goes dark, then a hard cut back to the start.
// spec.params: flags [{name, image, legend}] x2, cell, every, speed, ballR, gravity, pull, pullAfter, top, gap, ghost, winHold
(function () {
  const E = window.Engine, W = E.W, TAU = Math.PI * 2, PENTA = [0, 2, 4, 7, 9];
  E.physics.flagrace = {
    create(spec, E) {
      const P = Object.assign({ cell: 34, every: 45, speed: 12, ballR: 19, gravity: 0.16, pull: 0.3, pullAfter: 0.5, top: 330, gap: 44, ghost: 0.14, winHold: 50 }, spec.params);
      const rng = E.rng, theme = E.themes[spec.theme];
      const boards = P.flags.map((F, k) => {
        const rows = F.image.length, cols = F.image[0].length, w = cols * P.cell, h = rows * P.cell, x0 = (W - w) / 2, y0 = P.top + k * (h + P.gap);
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
      reset();
      return {
        update() {
          if (state === 'play') {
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
          if (state === 'win') theme.drawBanner(ctx, E, `${boards[winner].name} WINS`, '', Math.min(stateF / 6, 1));
        },
        hud: () => ({ title: spec.title.toUpperCase(), accent: '#FFD166', stat1: boards.map(b => `${b.name} ${Math.floor(100 * b.lit / b.cells.length)}%`).join('   '), stat2: 'FIRST FULL FLAG WINS' }),
        debug: () => ({ lit: boards.map(b => b.lit), balls: boards.map(b => b.balls.length), winner, leadChanges, margin, state, winFrame, winSec: winFrame === null ? null : winFrame / 60, outside: 0, nan: boards.some(b => b.balls.some(o => !isFinite(o.x + o.y))) })
      };
    }
  };
})();
```

**New file `tools/flagrace_make.py`** makes a race from two flag videos you already have. It tries 100 races and keeps the closest one, never a tie.

```python
"""Make a flag-race spec from two flag videos that already exist, and pick the closest race.
   python tools/flagrace_make.py 98 65 74            # video 98 = flag of video 65 vs flag of video 74
   python tools/flagrace_make.py 99 76 78 --seeds 120
Then: python tools/qa.py v1/98 --frames 600   and   python tools/render.py v1/<the name it prints>"""
import argparse, json, random, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(Path(__file__).parent))
import qa

ROOT = Path(__file__).resolve().parent.parent; SPECS = ROOT / "specs" / "v1"
ap = argparse.ArgumentParser(); ap.add_argument("num", type=int); ap.add_argument("a"); ap.add_argument("b"); ap.add_argument("--seeds", type=int, default=100); a = ap.parse_args()

def flag(n):
    p = json.loads(next(SPECS.glob(f"{n}_*.json")).read_text(encoding="utf-8"))["params"]
    return {"name": p["done"], "image": p["image"], "legend": p["legend"]}
MUSIC = [("music-box", "A", "minor", ["Am", "F", "C", "G"], 110), ("guitar", "D", "major", ["D", "Bm", "G", "A"], 104), ("keys", "E", "minor", ["Em", "C", "G", "D"], 98),
         ("pulse", "C", "minor", ["Cm", "Ab", "Eb", "Bb"], 112), ("strings", "G", "major", ["G", "Em", "C", "D"], 100)]   # different sound per video
style, key, mode, prog, bpm = MUSIC[a.num % len(MUSIC)]
A, B = flag(a.a), flag(a.b); x, y = A["name"].title(), B["name"].title()
name = f"{a.num}_flagrace_{x}_{y}".lower().replace(" ", "_"); path = SPECS / f"{name}.json"
spec = {"title": f"{x} or {y}: who fills first?", "theme": "loop", "physics": "flagrace", "seed": 1, "duration": 9, "end": "loop", "look": "clean",
        "colors": {"bg": "#000000", "rings": ["#7CFFCB", "#4CC9F0"]}, "bg": {"top": "#07080d", "bottom": "#000000"},
        "params": {"flags": [A, B]}, "qa": {"winSec": [5, 13]},
        "music": {"bpm": bpm, "key": key, "mode": mode, "prog": prog, "drums": "soft", "arp": False, "style": style},
        "meta": {"title": f"{x} or {y}? Pick one", "description": f"{x} and {y} start with one ball each. More lit squares means more balls. The first full flag wins.\n\nWho did you pick?",
                 "tags": ["flag race", x.lower(), y.lower(), "guess the winner", "simulation"], "hashtags": ["#flags", "#shorts", "#satisfying"]}, "episode": a.num}
save = lambda: path.write_text(json.dumps(spec, indent=2, ensure_ascii=False), encoding="utf-8")
save(); qa.serve(8796); res = []
RUN = "()=>{let d;for(let i=0;i<1500;i++){Engine.sim.update();Engine.frame++;d=Engine.sim.debug();if(d.winFrame!==null)break}return d}"
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page()
    # the race does not depend on the colours, so every video number searches its own seeds: otherwise all pairs would play the same race
    for seed in range(a.num * 1000 + 1, a.num * 1000 + 1 + a.seeds):
        pg.goto(f"http://127.0.0.1:8796/player.html?spec=v1/{name}&manual=1&seed={seed}"); pg.wait_for_function("window.Engine && (Engine.ready || Engine.error)")
        if pg.evaluate("Engine.error"): raise SystemExit(pg.evaluate("Engine.error"))
        d = pg.evaluate(RUN)
        if d["winSec"] and d["margin"] >= 1: res.append((d["margin"], -d["leadChanges"], seed, d["winSec"], d["winner"]))
    b.close()
side = random.Random(a.num).randint(0, 1)                       # top or bottom flag wins: mixed per video, so viewers cannot learn a pattern
res = sorted(r for r in res if r[4] == side)                  # closest finish first (never a tie), then most changes of the lead
for r in res[:5]: print(f"  seed {r[2]}: {[x, y][r[4]]} wins at {r[3]:.1f}s, {r[0]} squares ahead, lead changed {-r[1]} times")
spec["seed"] = res[0][2]; spec["duration"] = round(res[0][3] + 0.85, 2); save()
print(f"wrote specs/v1/{name}.json  seed {spec['seed']}  {spec['duration']}s")
```

Register the format in the sound list:

```diff
diff --git a/engine/music.js b/engine/music.js
index 61afd32..541e4b4 100644
--- a/engine/music.js
+++ b/engine/music.js
@@ -154,5 +154,5 @@
   // video, so the hits form a tune. The instrument follows what is on screen (spec.music.voice overrides). Song videos
   // (snap: false) keep every melody note. No noise burst.
-  const VOICE = { basket: 'bounce', dominoes: 'wood', plinko: 'wood', breaker: 'wood', paint: 'bubble', split: 'bubble', swarm: 'bubble', teams: 'bubble', sort: 'wood', doors: 'wood', marble: 'glass', orbit: 'bell' };   // others: 'soft' (chime)
+  const VOICE = { basket: 'bounce', dominoes: 'wood', plinko: 'wood', breaker: 'wood', paint: 'bubble', flagrace: 'bubble', split: 'bubble', swarm: 'bubble', teams: 'bubble', sort: 'wood', doors: 'wood', marble: 'glass', orbit: 'bell' };   // others: 'soft' (chime)
   function softEvents(events, spec) {
     const M = spec.music, grid = 60 / M.bpm / 4, prog = M.prog.map(parse), voice = M.voice || VOICE[spec.physics] || 'soft', out = [];
```

Make the first three races (the patch already contains these specs):

```
python tools/flagrace_make.py 98 65 74
python tools/flagrace_make.py 99 76 78
python tools/flagrace_make.py 100 84 89
```

## E. Rendering and video numbers above 99

`seed_search.py` also gets `--tail 0.8`, which sets how long the video continues after the payoff. Use it with `"winHold": 45`. Rendering at 60 fps takes about twice as long; `--fps 30` still works.

```diff
diff --git a/tools/build.py b/tools/build.py
index 6460477..6a87de9 100644
--- a/tools/build.py
+++ b/tools/build.py
@@ -8,5 +8,5 @@ groups = {}
 for p in sorted((ROOT / "specs").rglob("*.json")):
     spec = json.loads(p.read_text(encoding="utf-8"))
-    groups.setdefault(p.parent.name, []).append({"name": f"{p.parent.name}/{p.stem}", "title": spec["title"], "num": p.stem[:2]})
+    groups.setdefault(p.parent.name, []).append({"name": f"{p.parent.name}/{p.stem}", "title": spec["title"], "num": p.stem.split("_")[0]})
 
 sections = "".join(
diff --git a/tools/bulk_make.py b/tools/bulk_make.py
index e2b9b69..21cb0e9 100644
--- a/tools/bulk_make.py
+++ b/tools/bulk_make.py
@@ -26,5 +26,5 @@ def run(*cmd):
 
 def next_number():
-    return max([int(p.stem[:2]) for p in SPECS.glob("*.json")] + [0]) + 1
+    return max([int(p.stem.split("_")[0]) for p in SPECS.glob("*.json")] + [0]) + 1
 
 def merge(base, item):
@@ -38,6 +38,6 @@ def merge(base, item):
 results = []
 for item in batch["items"]:
-    same = sorted(SPECS.glob(f"??_{item['name']}.json"))                         # re-running a batch reuses the number of an item it already made
-    num = int(item.get("num") or (same[0].stem[:2] if same else next_number()))
+    same = sorted((p for p in SPECS.glob("*.json") if p.stem.split("_", 1)[1] == item["name"]))                         # re-running a batch reuses the number of an item it already made
+    num = int(item.get("num") or (same[0].stem.split("_")[0] if same else next_number()))
     if a.only and str(num) not in [str(int(x)) for x in a.only] and f"{num:02d}" not in a.only: continue
     stem = f"{num:02d}_{item['name']}"; row = {"num": f"{num:02d}", "stem": stem, "title": item.get("title", "?")}
diff --git a/tools/music_check.py b/tools/music_check.py
index 629f8a1..7eda8ce 100644
--- a/tools/music_check.py
+++ b/tools/music_check.py
@@ -4,6 +4,6 @@ import glob, json, os, sys
 first = int(sys.argv[1]) if len(sys.argv) > 1 else 27
 rows = []
-for f in sorted(glob.glob("specs/v1/*.json")):
-    n = int(os.path.basename(f)[:2]); s = json.load(open(f, encoding="utf-8")); m = s.get("music", {})
+for f in sorted(glob.glob("specs/v1/*.json"), key=lambda p: int(os.path.basename(p).split("_")[0])):
+    n = int(os.path.basename(f).split("_")[0]); s = json.load(open(f, encoding="utf-8")); m = s.get("music", {})
     if n >= first and not (s["physics"] == "ray" and "growth" not in s.get("params", {}) and "accel" not in s.get("params", {})): rows.append((n, (m.get("key"), m.get("mode"), tuple(m.get("prog", [])), m.get("bpm"), m.get("style"))))
 bad = [(a[0], b[0]) for i, a in enumerate(rows) for b in rows[i + 1:i + 4] if a[1] == b[1]]
diff --git a/tools/publish_prep.py b/tools/publish_prep.py
index 85497e5..d23e370 100644
--- a/tools/publish_prep.py
+++ b/tools/publish_prep.py
@@ -12,5 +12,5 @@ BASE_TAGS = ["shorts", "physics", "satisfying", "simulation", "codeandgravity"]
 
 for p in sorted((ROOT / "specs" / ver).glob("*.json")):
-    spec = json.loads(p.read_text(encoding="utf-8")); num = p.stem[:2]; meta = spec.get("meta", {})
+    spec = json.loads(p.read_text(encoding="utf-8")); num = p.stem.split("_")[0]; meta = spec.get("meta", {})
     video = ROOT / "exports" / f"{ver}_{p.stem}.mp4"
     tags = list(dict.fromkeys(meta.get("tags", []) + BASE_TAGS))
diff --git a/tools/render.py b/tools/render.py
index 594da3d..264e5f8 100644
--- a/tools/render.py
+++ b/tools/render.py
@@ -14,5 +14,5 @@ ROOT = Path(__file__).resolve().parent.parent
 FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
 
-def render(name, fps=30, seconds=None, out=None, crf=18):
+def render(name, fps=60, seconds=None, out=None, crf=18):
     spec = json.loads((ROOT / "specs" / f"{name}.json").read_text(encoding="utf-8"))
     dur = seconds or spec["duration"]; step = 60 // fps; n = int(round(dur * 60 / step))
@@ -42,5 +42,5 @@ def render(name, fps=30, seconds=None, out=None, crf=18):
 
 if __name__ == "__main__":
-    ap = argparse.ArgumentParser(); ap.add_argument("spec"); ap.add_argument("--fps", type=int, default=30)
+    ap = argparse.ArgumentParser(); ap.add_argument("spec"); ap.add_argument("--fps", type=int, default=60)
     ap.add_argument("--seconds", type=float); ap.add_argument("--out"); a = ap.parse_args()
     render(a.spec, a.fps, a.seconds, a.out)
diff --git a/tools/seed_search.py b/tools/seed_search.py
index d95d8fc..5cb775b 100644
--- a/tools/seed_search.py
+++ b/tools/seed_search.py
@@ -9,5 +9,5 @@ import qa
 
 ap = argparse.ArgumentParser(); ap.add_argument("spec"); ap.add_argument("--target", type=float, default=28)
-ap.add_argument("--seeds", type=int, default=100); ap.add_argument("--max-sec", type=float, default=60); ap.add_argument("--write", action="store_true")
+ap.add_argument("--seeds", type=int, default=100); ap.add_argument("--max-sec", type=float, default=60); ap.add_argument("--write", action="store_true"); ap.add_argument("--tail", type=float, default=4)
 a = ap.parse_args()
 qa.serve(8798)
@@ -30,4 +30,4 @@ if a.write and res:
     _, seed, win, _ = res[0]
     p = Path(__file__).resolve().parent.parent / "specs" / f"{a.spec}.json"
-    spec = json.loads(p.read_text(encoding="utf-8")); spec["seed"] = seed; spec["duration"] = round(win + 4, 2)
+    spec = json.loads(p.read_text(encoding="utf-8")); spec["seed"] = seed; spec["duration"] = round(win + a.tail, 2)
     p.write_text(json.dumps(spec, indent=2), encoding="utf-8"); print(f"wrote seed={seed} duration={spec['duration']}s to {p.name}")
```

## F. Pinned questions, playlists and reports

`config/status.v1.json` shows only 9 videos with a pinned comment (01-04 and 06-10). Pin only the newest videos: running it on `all` would post on about 80 old ones.

```diff
diff --git a/tools/analytics_report.py b/tools/analytics_report.py
index fec565a..c3b5948 100644
--- a/tools/analytics_report.py
+++ b/tools/analytics_report.py
@@ -29,5 +29,5 @@ def fmt_of(num):
     if ph == "plinko": return "multiplier plinko" if "gates" in p else "plinko bell curve"
     if ph == "breaker": return "break the core"
-    if ph != "ray": return {"paint": "paint the picture", "teams": "teams / infection", "split": "split to dust", "dominoes": "dominoes", "pendulum": "pendulum wave"}.get(ph, ph)
+    if ph != "ray": return {"paint": "paint the picture", "teams": "teams / infection", "flagrace": "flag race", "split": "split to dust", "dominoes": "dominoes", "pendulum": "pendulum wave"}.get(ph, ph)
     if p.get("flip"): return "gravity flip"
     if p.get("multi"): return "spawn on hit"
diff --git a/tools/yt_pin_comment.py b/tools/yt_pin_comment.py
index f8fdaff..efc06a3 100644
--- a/tools/yt_pin_comment.py
+++ b/tools/yt_pin_comment.py
@@ -28,4 +28,15 @@ Q = {"song": "Which song is this? Drop your guess below. The answer is on codean
      "growth": "Does it fill the shape before bounce 30 or after? Comment BEFORE or AFTER.",
      "speed": "Will the ball get faster than it looks right now? Comment YES or NO, then watch the speed number.",
+     "flagrace": "Which flag did you pick? Which two countries should race next?",
+     "picture": "How early did you get it? Tell me which flag or picture to do next.",
+     "teams": "Which colour did you pick, and did it win?",
+     "dominoes": "What shape should the next domino chain have?",
+     "pendulum": "Did you expect them to line up again? Comment YES or NO.",
+     "basket": "How many did you think would miss?",
+     "doors": "Which door did you pick: A, B or C?",
+     "marble": "Which colour did you pick, and did it win?",
+     "focus": "Did you expect all of them to hit one spot? Comment YES or NO.",
+     "sort": "Which sorting method did you pick?",
+     "orbit": "Did you expect them to line up again? Comment YES or NO.",
      "breaker": "Attempt 5 or attempt 10: when does it break through? Comment 5 or 10."}
 
@@ -35,4 +46,8 @@ def kind(spec):
     if ph == "swarm": return "race" if p.get("race") else "split" if p.get("split") else "swarm"
     if ph == "breaker": return ph
+    if ph == "paint": return "picture"
+    if ph != "plinko" and ph != "ray":
+        if ph in Q: return ph
+        raise SystemExit(f"no pinned question for '{ph}': add one to Q in tools/yt_pin_comment.py")   # never fall through to the song question
     if ph == "plinko": return "multiplier" if "gates" in p else "plinko"
     return "growth" if "growth" in p else "speed" if "accel" in p else "song"
diff --git a/tools/yt_playlists.py b/tools/yt_playlists.py
index c887e2b..8e019fa 100644
--- a/tools/yt_playlists.py
+++ b/tools/yt_playlists.py
@@ -32,5 +32,5 @@ GROUPS = {
 }
 
-BY_PHYSICS = {"rings": "escape", "swarm": "escape", "breaker": "breaker", "plinko": "plinko", "paint": "picture", "teams": "battle", "split": "chain",
+BY_PHYSICS = {"rings": "escape", "swarm": "escape", "breaker": "breaker", "plinko": "plinko", "paint": "picture", "teams": "battle", "flagrace": "battle", "split": "chain",
               "dominoes": "chain", "pendulum": "waves", "focus": "waves", "basket": "waves", "orbit": "waves", "sort": "race", "doors": "race", "marble": "race"}
 def group_of(spec):
```

## G. Website

Without this the website build stops on the new format, and video 100 gets the wrong page.

```diff
diff --git a/web/lib/content.ts b/web/lib/content.ts
index cc11a39..96146d6 100644
--- a/web/lib/content.ts
+++ b/web/lib/content.ts
@@ -95,4 +95,13 @@ export function copyFor(v: Video): Copy {
     }
     case 'battle': {
+      const flags = p.flags as unknown as { name: string }[] | undefined;
+      if (flags) {
+        const [a, b] = flags.map(f => pretty(f.name));
+        return {
+          answer: `${a} and ${b} each start with one bouncing ball. Which flag is filled with colour first?`,
+          how: `Every square a ball touches lights up. Every 45 lit squares add one more ball to that flag, so both flags fill faster and faster. The first full flag wins.`,
+          faq: [{ q: 'Is the winner decided in advance?', a: 'Both flags follow the same rules. The maker picks a seed that gives a close race, and that seed makes the run repeat exactly.' }, ...COMMON],
+        };
+      }
       const start = (p.start as unknown as number[]) ?? [60, 60], names = (p.names as unknown as string[]) ?? ['RED', 'BLUE'], sure = Boolean(p.sure);
       const sides = list(start.map((n, i) => `${n} ${(names[i] ?? 'other').toLowerCase()}`)), total = start.reduce((a, b) => a + b, 0);
diff --git a/web/lib/videos.ts b/web/lib/videos.ts
index 7d8988d..05afc77 100644
--- a/web/lib/videos.ts
+++ b/web/lib/videos.ts
@@ -29,5 +29,5 @@ export const topicOf = (v: Video) => TOPICS.find(t => t.kinds.includes(v.kind))!
 export const playable = (v: Video) => !['dominoes', 'pendulum', 'basket', 'mirror', 'orbit'].includes(v.kind);
 
-const KIND: Record<string, Kind> = { rings: 'escape', swarm: 'swarm', breaker: 'breaker', paint: 'picture', teams: 'battle', split: 'split', dominoes: 'dominoes', pendulum: 'pendulum', basket: 'basket', focus: 'mirror', sort: 'sort', doors: 'doors', marble: 'marble', orbit: 'orbit' };
+const KIND: Record<string, Kind> = { rings: 'escape', swarm: 'swarm', breaker: 'breaker', paint: 'picture', teams: 'battle', flagrace: 'battle', split: 'split', dominoes: 'dominoes', pendulum: 'pendulum', basket: 'basket', focus: 'mirror', sort: 'sort', doors: 'doors', marble: 'marble', orbit: 'orbit' };
 function kindOf(physics: string, p: Video['params']): Kind {
   if (physics === 'plinko') return 'gates' in p ? 'multiplier' : 'plinko';
@@ -41,9 +41,9 @@ export function getVideos(): Video[] {
   const status = JSON.parse(readFileSync(join(ROOT, 'config/status.v1.json'), 'utf-8')) as Record<string, { yt_id?: string; scheduled_at?: string }>;
   const live = (id: string) => { const at = status[id]?.scheduled_at; return !!status[id]?.yt_id && !!at && new Date(at.replace(' ', 'T') + ':00+05:30') <= new Date(Number(process.env.BUILD_TIME)); };
-  const videos: Video[] = readdirSync(join(ROOT, 'specs/v1')).filter(f => f.endsWith('.json') && live(f.slice(0, 2))).sort().map(f => {
-    const s = JSON.parse(readFileSync(join(ROOT, 'specs/v1', f), 'utf-8')), id = f.slice(0, 2), name = f.replace('.json', ''), kind = kindOf(s.physics, s.params ?? {});
+  const videos: Video[] = readdirSync(join(ROOT, 'specs/v1')).filter(f => f.endsWith('.json') && live(f.split('_')[0])).sort().map(f => {
+    const s = JSON.parse(readFileSync(join(ROOT, 'specs/v1', f), 'utf-8')), id = f.split('_')[0], name = f.replace('.json', ''), kind = kindOf(s.physics, s.params ?? {});
     const at = status[id]?.scheduled_at, ytId = status[id]?.yt_id;
     // picture pages must not give the answer away in the address (the spec file is named after it)
-    const slug = kind === 'picture' ? `mystery-${/flag/i.test(s.meta?.title ?? s.title) ? 'flag' : 'picture'}-${id}` : name.slice(3).replace(/_/g, '-');
+    const slug = kind === 'picture' ? `mystery-${/flag/i.test(s.meta?.title ?? s.title) ? 'flag' : 'picture'}-${id}` : name.slice(id.length + 1).replace(/_/g, '-');
     return { slug, id, title: s.title, kind, duration: s.duration,
       seoTitle: cleanTitle(s.meta?.title ?? s.title), description: s.meta?.description?.split('\n')[0] ?? '', ytId,
```

## Checks after applying

```
python tools/qa.py v1/93_ --frames 660
python tools/qa.py v1/94_ --frames 660
python tools/qa.py v1/95_ --frames 600
python tools/qa.py v1/96_ --frames 660
python tools/qa.py v1/97_ --frames 840
python tools/qa.py v1/98_ --frames 600
python tools/music_check.py 93
python tools/render.py v1/98_flagrace_brazil_mexico
python tools/publish_prep.py v1
```

Use these frame counts: a longer run reaches the second loop, and a shorter one stops before the payoff. All of these videos passed QA in my copy. The website passed a type check, but I did not run a full website build.

Watch each mp4 once with sound before uploading. I cannot hear the sound, so your ear decides.
