# ⚛️ CodeAndGravity — MASTER AI GENERATION PROMPT
## Give this entire file to the AI before asking it to generate any simulation

---

## WHAT YOU ARE DOING

You are generating production-ready physics simulation HTML files for the
YouTube channel **CodeAndGravity**. Each file is a self-contained 1080×1920
portrait canvas animation that records itself to `.webm` via MediaRecorder.

Every simulation = **1 Design Shell** + **1 Physics Template**, merged together.

You never write design code from scratch. You never write physics from scratch.
You pick the correct shell, pick the correct template, and combine them.

---

## THE TWO SYSTEMS

### SYSTEM 1 — DESIGN SHELLS (5 files)
These control ALL visual styling: fonts, borders, colors, HUD, audio, recording.
**Never modify the shell code. Only fill in the CONFIG sections (A–E).**

| File | Version | Style | Font | Key Look |
|------|---------|-------|------|----------|
| `SHELL_V1_retro_pixel.html` | V1 | Retro Pixel Art | Courier New 900wt | Thick border, 8px drop shadows, 128 BPM beat |
| `SHELL_V2_clean_minimal.html` | V2 | Clean Modern Minimal | Helvetica Neue 300wt | Hairline border, soft shadows, 80 BPM pad |
| `SHELL_V3_paper_sketch.html` | V3 | Paper Sketch | Georgia 700wt | Stipple texture, double ink border, warm pad |
| `SHELL_V4_ray_dark.html` | V4 | Ray Geometry Dark | Courier New mono | Pure black bg, neon glow trails, cycle state machine |
| `SHELL_V5_neon_wire.html` | V5 | Neon Wire Dark | Courier New mono | Near-black bg, persistent glow layer, FRAME_R=460 |

### SYSTEM 2 — PHYSICS TEMPLATES (9 files)
These contain the complete working physics engine.
**Never modify the ENGINE section. Only change the CONFIG object.**

| File | Physics Type | Use For |
|------|-------------|---------|
| `T01_gravity_well.html` | Custom F=G·M/r² N-body | Orbital, Black Hole, Slingshot, Binary Stars, Magnetic |
| `T02_peg_board.html` | Gravity + elastic peg bouncing | Galton Board, Plinko, Marble Race, Xylophone Drop |
| `T03_pendulum.html` | Analytic omega=√(g/L), RK4 | Single/Double/Triple Pendulum, Newton's Cradle, Wave |
| `T04_particle_container.html` | Impulse collision + forces | Sand, Fluid, Lava lamp, Tornado, Gyro, Ball pit |
| `T05_chain_rope_cloth.html` | Verlet integration + constraints | Chain, Rope Bridge, Cloth Drop, Bead Curtain, Spring |
| `T06_stacking_destruction.html` | Rigid body + angular momentum | Tower, Dominos, Polygon Collisions, Avalanche, Catapult |
| `T07_mathematical_tracer.html` | Parametric curve drawing | Spirograph, Lorenz, Harmonograph, Lissajous, Fourier |
| `T08_ray_reflection.html` | Ball bouncing inside shapes | ALL V4 shapes (ball reflecting in container) |
| `T09_agent_simulation.html` | Emergent agent behavior | Boids, Conway's Life, Sorting Race, Ragdoll |

---

## HOW TO COMBINE SHELL + TEMPLATE

### Step 1 — Open the correct SHELL file
The shell is your base. It already has: CSS, canvas setup, HUD rendering,
audio engine, recording engine, fade-to-black timer, and the main loop.

The shell has **5 labeled sections** you must fill in:

```
Section A · CONFIG      ← duration, title, subtitle
Section B · COLORS      ← bgColor, color1, color2, color3 (from manifest)
Section C · PATTERN     ← background pattern drawing code
Section D · SIM SETUP   ← copy physics init code from the template
Section E · DRAW FUNC   ← copy physics draw code from the template
```

### Step 2 — Open the correct TEMPLATE file
The template has a `CONFIG` object at the top and an `ENGINE` section below.
You **only use the ENGINE logic** — the actual physics math.

Copy these parts from the template into the shell:
- The physics state variables (particles[], nodes[], balls[], etc.)
- The `init()` function → paste into shell Section D
- The `update()` function → call it in the shell's main loop
- The `draw()` function → paste into shell Section E

### Step 3 — Fill CONFIG from the manifest
Every simulation's exact colors, title, duration, and pattern
come from `simulations_manifest.json`. Never invent these values.

### Step 4 — Apply version-specific drawing style
Each shell has a specific way to draw physics objects.
Always draw objects using the shell's style, not the template's demo style.

---

## VERSION DRAWING STYLES — CRITICAL RULES

### V1 — Retro Pixel Art Style
```javascript
// Circle (ball/peg/orb):
ctx.fillStyle = darkNav;                              // shadow
ctx.beginPath(); ctx.arc(x+6, y+6, r, 0, Math.PI*2); ctx.fill();
ctx.fillStyle = color1;                               // body
ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI*2); ctx.fill();
ctx.strokeStyle = darkNav; ctx.lineWidth = 5;         // outline
ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI*2); ctx.stroke();
ctx.fillStyle = 'rgba(255,255,255,0.4)';              // shine dot
ctx.beginPath(); ctx.arc(x-r*0.4, y-r*0.4, r*0.28, 0, Math.PI*2); ctx.fill();

// Rectangle:
ctx.fillStyle = darkNav; ctx.fillRect(x+6, y+6, w, h);  // shadow
ctx.fillStyle = color2;  ctx.fillRect(x, y, w, h);       // body
ctx.strokeStyle = darkNav; ctx.lineWidth = 4;
ctx.strokeRect(x, y, w, h);                              // outline

// Line (chain/rope/trail):
ctx.strokeStyle = color2; ctx.lineWidth = 5; ctx.lineCap = 'square';

// Play area clip — ALWAYS wrap ball/object draw in:
ctx.save();
ctx.beginPath(); ctx.rect(PX, PY, PW, PH); ctx.clip();
// ... draw objects here ...
ctx.restore();
```

### V2 — Clean Modern Minimal Style
```javascript
// Circle:
ctx.save();
ctx.shadowColor = 'rgba(0,0,0,0.10)'; ctx.shadowOffsetX = 4;
ctx.shadowOffsetY = 4; ctx.shadowBlur = 6;
ctx.fillStyle = color1;
ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI*2); ctx.fill();
ctx.restore();
ctx.strokeStyle = 'rgba(0,0,0,0.15)'; ctx.lineWidth = 2;
ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI*2); ctx.stroke();

// Rectangle:
ctx.save();
ctx.shadowColor = 'rgba(0,0,0,0.07)'; ctx.shadowOffsetX = 3; ctx.shadowOffsetY = 3;
ctx.fillStyle = color3 + 'CC';
ctx.fillRect(x, y, w, h);
ctx.restore();
ctx.strokeStyle = 'rgba(0,0,0,0.12)'; ctx.lineWidth = 1; ctx.strokeRect(x, y, w, h);

// Line (chain/rope):
ctx.strokeStyle = color1 + '80'; ctx.lineWidth = 2; ctx.lineCap = 'round';

// Real-world physics constants for V2:
// G_REAL = 9.81  m/s²
// PX_PER_M = 200  (200px = 1 metre)
// Pendulum: omega = Math.sqrt(G_REAL / lenM)
// Gravity pixels: g_px = G_REAL * PX_PER_M  (= 1962 px/s²)

// ── V2 VERSION BADGE — UPDATED SPEC (session 3 fix) ─────────────
// Position: TOP-RIGHT corner
// textAlign='right', x = W-50, y = 50
// fillStyle = 'rgba(13,13,13,0.45)'
// font = '300 20px Helvetica Neue'
// WRONG (old): textAlign='left', x=50  ← do NOT do this
ctx.textAlign = 'right'; ctx.fillStyle = 'rgba(13,13,13,0.45)';
ctx.font = `300 20px 'Helvetica Neue', Helvetica, sans-serif`;
ctx.fillText('V2', W-50, 50);
```

### V3 — Paper Sketch Style
```javascript
// Circle:
ctx.save(); ctx.globalAlpha = 0.18; ctx.fillStyle = inkColor;
ctx.beginPath(); ctx.arc(x+6, y+4, r, 0, Math.PI*2); ctx.fill(); // ink shadow
ctx.restore();
ctx.fillStyle = color1 + '28';                    // 16% alpha fill
ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI*2); ctx.fill();
ctx.strokeStyle = color1; ctx.lineWidth = 3;      // ink stroke
ctx.lineCap = 'round'; ctx.lineJoin = 'round';
ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI*2); ctx.stroke();

// Rectangle:
ctx.save(); ctx.globalAlpha = 0.15; ctx.fillStyle = inkColor;
ctx.fillRect(x+5, y+3, w, h); ctx.restore();     // ink shadow
ctx.fillStyle = color2 + '28'; ctx.fillRect(x, y, w, h);
ctx.strokeStyle = color2; ctx.lineWidth = 3;
ctx.lineCap = 'round'; ctx.strokeRect(x, y, w, h);

// V3 max orbiters/agents = 20 (stipple texture is expensive)
// V3 max trail length = 60 frames
// Stipple dots = 1500 max (already in shell, don't add more)

// ── V3 VERSION BADGE — UPDATED SPEC (session 3 fix) ─────────────
// Position: TOP-RIGHT corner — NO rotation
// textAlign='right', x = W-46, y = 52
// font = '700 22px Georgia, serif'
// fillStyle = inkColor (#3D2B1F)
// WRONG (old): ctx.translate+ctx.rotate, textAlign='left'  ← do NOT do this
ctx.font = `700 22px Georgia, serif`;
ctx.fillStyle = inkColor; ctx.textAlign = 'right';
ctx.fillText('V3', W-46, 52);
ctx.textAlign = 'center'; // reset for rest of HUD
```

### V4 — Ray Geometry Dark Style
```javascript
// V4 uses SHELL_V4 which has its own complete ball + trail + HUD system
// The only thing you add in Section D/E is the SHAPE definition

// Shape polygon points — ball reflects off these edges analytically:
// Use gradient-based reflection: F(x,y) = 0 at boundary
// Inward normal = ∇F / |∇F|
// After ANY bounce: normalizeSpeed() — re-normalize to BALL_SPEED
// Clip layer to shape before drawImage

// Cycle states must be EXACTLY: 'draw' → 'pause' (3s) → 'fade' (1.2s) → reset
// hue += 0.8 EVERY FRAME (not per bounce)
// Starting angle reject: while(|sin|<0.18 || |cos|<0.18)
// BALL_SPEED = 7–9 px/frame, BALL_R = 18–22px
```

### V5 — Neon Wire Dark Style
```javascript
// V5 uses SHELL_V5 which has its own complete frame + glow + HUD system
// Section D defines the CURVES array
// Section E calls drawGlowSeg() for each curve

// FRAME_R = 460 — HARD limit — NO curve point may exceed this
// Before each drawGlowSeg call, verify: dist(pt, FRAME_CENTER) <= FRAME_R
// Hypotrochoid max reach = (R-r)+d  must be <= 460
// Epitrochoid  max reach = (R+r)+d  must be <= 460
// lctx fade: rgba(8,8,8,0.003) per frame — already in shell
// Clip composite: ctx.arc(FRAME_CX,FRAME_CY,FRAME_R,0,PI*2) + clip — already in shell

// ── V5 HUD TITLE — UPDATED SPEC (session 3 fix) ──────────────────
// Title: CENTERED at x = W/2 = 540,  y = 88
// Font:  700 52px 'Courier New'
// Two-pass render for visibility on dark #080808 background:
//   Pass 1 — glow:  fillStyle=NEON[0], shadowBlur=28, shadowColor=NEON[0]
//   Pass 2 — core:  fillStyle='#ffffff', shadowBlur=10, shadowColor='#ffffff'
// Neon underline: y=116, width=min(textWidth+60, 600), centered at W/2
//   strokeStyle=NEON[0], lineWidth=1.5, shadowBlur=14, globalAlpha=0.7
// Color dots: y=148, radius=8, spacing=64px, group centered at W/2
// V5 badge: textAlign='right', x=W-55, y=55  ← TOP-RIGHT corner
```

```javascript
// EXACT drawHUD() implementation for V5:
function drawHUD() {
  ctx.save();
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.font = `700 52px 'Courier New',monospace`;
  ctx.globalAlpha = 1;
  // Pass 1 — neon glow
  ctx.shadowBlur = 28; ctx.shadowColor = NEON[0]; ctx.fillStyle = NEON[0];
  ctx.fillText(SIM_TITLE, W/2, 88);
  // Pass 2 — white core
  ctx.shadowBlur = 10; ctx.shadowColor = '#ffffff'; ctx.fillStyle = '#ffffff';
  ctx.fillText(SIM_TITLE, W/2, 88);
  ctx.restore();

  // Underline
  ctx.save();
  const ulW = Math.min(ctx.measureText(SIM_TITLE).width + 60, 600);
  ctx.shadowBlur = 14; ctx.shadowColor = NEON[0];
  ctx.strokeStyle = NEON[0]; ctx.lineWidth = 1.5; ctx.globalAlpha = 0.7;
  ctx.beginPath(); ctx.moveTo(W/2-ulW/2, 116); ctx.lineTo(W/2+ulW/2, 116); ctx.stroke();
  ctx.restore();

  // Color dots — centered
  const dotsStartX = W/2 - (NEON.length * 64 - 64) / 2;
  NEON.forEach((c, i) => {
    ctx.save(); ctx.globalAlpha = 0.9;
    ctx.shadowBlur = 16; ctx.shadowColor = c; ctx.fillStyle = c;
    ctx.beginPath(); ctx.arc(dotsStartX + i*64, 148, 8, 0, Math.PI*2); ctx.fill();
    ctx.restore();
  });

  // V5 badge — TOP-RIGHT
  ctx.save();
  ctx.textAlign = 'right'; ctx.textBaseline = 'middle';
  ctx.font = `700 22px 'Courier New',monospace`;
  ctx.globalAlpha = 0.6; ctx.shadowBlur = 10; ctx.shadowColor = NEON[0];
  ctx.fillStyle = NEON[0]; ctx.fillText('V5', W-55, 55);
  ctx.restore();
}
```

---

## SIMULATION → TEMPLATE MAPPING TABLE

Use this table to know which template to use for every simulation in the manifest.

| Version | # | Title | Template | Key CONFIG |
|---------|---|-------|----------|------------|
| **V1** | 01 | Orbital Slingshot | **T01** | sources mass=8000, G=0.5, spawn=edges, count=15 |
| **V1** | 02 | Galton Board | **T02** | peg_rows=12, bin_count=13, ball_count=80 |
| **V1** | 03 | Newton's Cradle | **T03** | mode=cradle, count=5, arm_len=420 |
| **V1** | 04 | Double Pendulum | **T03** | mode=double, multi_count=3, arm1=340, arm2=240 |
| **V1** | 05 | Ball Multiplier | **T04** | container=rect, special=split_spawn, count=40 |
| **V1** | 06 | Marble Race | **T02** | peg_style=random, lanes=4, bin_count=8 |
| **V1** | 07 | Gyro Spinner | **T04** | container=circle, forces=[vortex], gravity_y=0, count=60 |
| **V1** | 08 | Spinning Hexagon | **T08** | shape=hexagon, spin_speed=0.6, BALL_SPEED=7 |
| **V1** | 09 | Sand Hourglass | **T04** | container=hourglass, gravity_y=0.55, special=flip, count=120 |
| **V1** | 10 | Polygon Collisions | **T06** | structure=scatter, shape=polygon, count=20 |
| **V1** | 11 | Plinko Board | **T02** | peg_style=staggered, bin_count=9, ball_r=18 |
| **V1** | 12 | Spring Galaxy | **T05** | mode=web, nodes=30, anchor=center, spring_k=0.04 |
| **V1** | 13 | Stacked Tower | **T06** | structure=tower, rows=18, box_w=120, box_h=55 |
| **V1** | 14 | Cloth Drop | **T05** | mode=cloth, grid=18×12, disruptor=true |
| **V1** | 15 | Bouncing Ball Song | **T08** | shape=rect, platforms=8, BALL_SPEED=8, multi_ball=true |
| **V2** | 01 | Chain Wrecking Ball | **T05** | mode=rope, segs=7, link=120px, wall=50 bricks |
| **V2** | 02 | Pinball Machine | **T02** | peg_style=pinball, bumpers=5, flippers=true |
| **V2** | 03 | Rope Bridge | **T05** | mode=bridge, nodes=20, load_balls=5 |
| **V2** | 04 | Orbital Gravity | **T01** | sources=2 binary, G=0.3, count=25, spawn=ring |
| **V2** | 05 | Bead Curtain | **T05** | mode=curtain, strings=12, beads=15, wave_force=true |
| **V2** | 06 | Avalanche | **T06** | structure=pyramid, rows=12, slope=true |
| **V2** | 07 | Harmonograph | **T07** | curve=harmonograph, freq_ratio=[3,4], damping=0.0008 |
| **V2** | 08 | Fluid Balls | **T04** | container=rect, forces=[buoyancy], count=50, gravity_y=0 |
| **V2** | 09 | Xylophone Drop | **T02** | peg_style=staggered, bin_count=8, bin_play_note=true |
| **V2** | 10 | Triple Pendulum | **T03** | mode=triple, multi_count=1, arm1=280, arm2=220, arm3=180 |
| **V2** | 11 | Brick Breaker | **T05** | mode=rope + brick wall, segs=8, wall=60 bricks |
| **V2** | 12 | Pendulum Wave | **T03** | mode=wave, count=15, len_min=350, len_max=750, dur=90s |
| **V2** | 13 | Tower of Blocks | **T06** | structure=tower, rows=20, angular=true |
| **V2** | 14 | Magnetic Balls | **T01** | sources=3, G=0.15, gravity_y=0, count=30, spawn=random |
| **V2** | 15 | Spiral Cascade | **T02** | peg_style=spiral_ramps, bin_count=6 |
| **V3** | 01 | Black Hole | **T01** | sources mass=22000, G=0.75, count=20, TRAIL=60 |
| **V3** | 02 | Rube Goldberg | **T06** | structure=rube_goldberg, chain=true, triggers=5 |
| **V3** | 03 | Spinning Triangles | **T08** | shape=triangle, spin_speed=0.4, multi_ball=false |
| **V3** | 04 | Conway's Life | **T09** | sim_type=life, grid=60×90, cell_size=18, interval=120ms |
| **V3** | 05 | Boids Flock | **T09** | sim_type=boids, count=80, avoid_r=40, align_r=80 |
| **V3** | 06 | Sand Pour | **T04** | container=funnel, gravity_y=0.55, count=200, spawn=top |
| **V3** | 07 | Elastic Bands | **T05** | mode=elastic, anchor=walls, bands=8, tension=0.06 |
| **V3** | 08 | Lissajous Tracer | **T07** | curve=lissajous, freq_x=3, freq_y=4, phase=PI/4, dur=90s |
| **V3** | 09 | Sorting Race | **T09** | sim_type=sort, algorithms=[bubble,merge,quick], count=50 |
| **V3** | 10 | Fluid Sim | **T04** | container=rect, forces=[buoyancy,vortex], count=80, SPH=true |
| **V3** | 11 | Catapult Launch | **T06** | structure=catapult, arm=true, projectile=true |
| **V3** | 12 | Wave Machine | **T05** | mode=wave_machine, nodes=30, drive=harmonic, dur=90s |
| **V3** | 13 | Ragdoll Fall | **T09** | sim_type=ragdoll, bodies=3, joints=8 |
| **V3** | 14 | Tornado Balls | **T04** | container=circle, forces=[vortex], gravity_y=0, count=60 |
| **V3** | 15 | Snooker Break | **T06** | structure=snooker, ball_count=16, cue=true |
| **V4** | 01 | Parabola Rays | **T08** | shape=parabola, MAX_HITS=200, analytical reflection |
| **V4** | 02 | Circle Bounce | **T08** | shape=circle, MAX_HITS=280, hud_label=HITS |
| **V4** | 03 | Triangle Reflect | **T08** | shape=triangle, MAX_HITS=150 |
| **V4** | 04 | Square Ping | **T08** | shape=square, MAX_HITS=200 |
| **V4** | 05 | Ellipse Trace | **T08** | shape=ellipse, a=460, b=300, MAX_HITS=200 |
| **V4** | 06 | Hexagon Rays | **T08** | shape=hexagon, R=460, MAX_HITS=240 |
| **V4** | 07 | Pentagon Refract | **T08** | shape=pentagon, R=460, MAX_HITS=180 |
| **V4** | 08 | Diamond Trace | **T08** | shape=diamond, w=680, h=840, MAX_HITS=200 |
| **V4** | 09 | Star Rays | **T08** | shape=star5, outer=460, inner=200, MAX_HITS=150 |
| **V4** | 10 | Dome Reflect | **T08** | shape=semicircle, R=460, MAX_HITS=200 |
| **V4** | 11 | Arch Bounce | **T08** | shape=arch, w=920, h=500, MAX_HITS=200 |
| **V4** | 12 | Octagon Angles | **T08** | shape=octagon, R=460, MAX_HITS=220 |
| **V4** | 13 | Lens Focus | **T08** | shape=lens, a=460, curvature=0.6, MAX_HITS=180 |
| **V4** | 14 | Round Room | **T08** | shape=roundedrect, w=800, h=900, r=120, MAX_HITS=200 |
| **V4** | 15 | Infinity Loop | **T08** | shape=infinity, a=380, MAX_HITS=200 |
| **V5** | 01 | Spirograph | **T07** | 6 hypo/epi curves, all max_reach ≤ 460 |
| **V5** | 02 | Lorenz Attractor | **T07** | curve=lorenz, sigma=10, rho=28, beta=2.667 |
| **V5** | 03 | Harmonograph | **T07** | curve=harmonograph, 2 damped pendulums XY |
| **V5** | 04 | Fourier Circles | **T07** | curve=fourier, epicycles=8, draw_circle=true |
| **V5** | 05 | Wave Mesh | **T07** | curve=wave_mesh, grid=24×32, amplitude=60 |
| **V5** | 06 | String Art | **T07** | curve=string_art, points=120, modulo=true |
| **V5** | 07 | Fractal Tree | **T07** | curve=fractal_tree, depth=10, branch_angle=25° |
| **V5** | 08 | Particle Comet | **T04** | forces=[orbit_trail], neon_style=true, count=1 comet |
| **V5** | 09 | Gear Train | **T07** | curve=gears, gears=4, teeth=[20,15,30,10] |
| **V5** | 10 | Elastic String | **T05** | mode=elastic_wire, neon_style=true, pluck=true |
| **V5** | 11 | Chaos Game | **T07** | curve=chaos_game, vertices=5, ratio=0.618 |
| **V5** | 12 | Pulse Grid | **T07** | curve=pulse_grid, cols=20, rows=30, wave=radial |
| **V5** | 13 | Lemniscate | **T07** | curve=lemniscate, a=380, speed=0.008 |
| **V5** | 14 | Magnetic Field | **T01** | sources=3, G=0.12, gravity_y=0, neon_trail=true |
| **V5** | 15 | Pendulum Chain | **T05** | mode=chain_pendulum, links=8, neon_style=true |

---

## MANIFEST COLOR TABLE
### All 75 simulations — exact colors from simulations_manifest.json

#### V1 — Retro Pixel Art (bgColor is canvas bg, darkNav=#1A1A2E always)

| # | Title | bgColor | color1 | color2 | color3 | Pattern |
|---|-------|---------|--------|--------|--------|---------|
| 01 | Orbital Slingshot | #F0F7FF | #D62828 | #457B9D | #F4A261 | D |
| 02 | Galton Board | #FFF8F0 | #FC3A52 | #08D9D6 | #F9B208 | B |
| 03 | Newton's Cradle | #F5FFF5 | #FF4D6D | #06D6A0 | #FFD166 | E |
| 04 | Double Pendulum | #FAF0FF | #F72585 | #4CC9F0 | #FFBE0B | G |
| 05 | Ball Multiplier | #FFFBF0 | #FF6B35 | #4ECDC4 | #45B7D1 | A |
| 06 | Marble Race | #FFF0F5 | #FF006E | #3A86FF | #FFBE0B | F |
| 07 | Gyro Spinner | #F0FFFC | #E76F51 | #2EC4B6 | #FFBF69 | L |
| 08 | Spinning Hexagon | #F0F4FF | #E63946 | #2A9D8F | #E9C46A | N |
| 09 | Sand Hourglass | #FFF5F0 | #C77DFF | #06D6A0 | #FF9F1C | M |
| 10 | Polygon Collisions | #FFFFF0 | #FC3A52 | #08D9D6 | #F9B208 | K |
| 11 | Plinko Board | #F5F0FF | #F72585 | #4CC9F0 | #FFBE0B | J |
| 12 | Spring Galaxy | #F0FFF4 | #FF4D6D | #06D6A0 | #FFD166 | O |
| 13 | Stacked Tower | #FFF0E8 | #D62828 | #457B9D | #F4A261 | I |
| 14 | Cloth Drop | #F0FAFF | #E76F51 | #2EC4B6 | #FFBF69 | C |
| 15 | Bouncing Ball Song | #FFF8F0 | #FF6B35 | #4ECDC4 | #45B7D1 | H |

#### V2 — Clean Modern Minimal (nearBlack=#0D0D0D always)

| # | Title | bgColor | color1 | color2 | color3 | Pattern | Duration |
|---|-------|---------|--------|--------|--------|---------|---------|
| 01 | Chain Wrecking Ball | #FFF5F0 | #C77DFF | #06D6A0 | #FF9F1C | N | 60s |
| 02 | Pinball Machine | #F0F4FF | #FF006E | #3A86FF | #FFBE0B | A | 60s |
| 03 | Rope Bridge | #F5FFF5 | #E63946 | #2A9D8F | #E9C46A | E | 60s |
| 04 | Orbital Gravity | #FAF0FF | #F72585 | #4CC9F0 | #FFBE0B | D | 90s |
| 05 | Bead Curtain | #FFFBF0 | #FF4D6D | #06D6A0 | #FFD166 | F | 60s |
| 06 | Avalanche | #FFF0F5 | #D62828 | #457B9D | #F4A261 | I | 60s |
| 07 | Harmonograph | #F0FFFC | #E76F51 | #2EC4B6 | #FFBF69 | L | 90s |
| 08 | Fluid Balls | #F0F7FF | #FF6B35 | #4ECDC4 | #45B7D1 | O | 60s |
| 09 | Xylophone Drop | #F5F0FF | #FC3A52 | #08D9D6 | #F9B208 | K | 60s |
| 10 | Triple Pendulum | #FFFFF0 | #C77DFF | #06D6A0 | #FF9F1C | G | 60s |
| 11 | Brick Breaker | #FFF8F0 | #FF006E | #3A86FF | #FFBE0B | B | 60s |
| 12 | Pendulum Wave | #F0FFF4 | #E63946 | #2A9D8F | #E9C46A | M | 90s |
| 13 | Tower of Blocks | #FFF0E8 | #D62828 | #457B9D | #F4A261 | J | 60s |
| 14 | Magnetic Balls | #F0FAFF | #FF4D6D | #06D6A0 | #FFD166 | C | 60s |
| 15 | Spiral Cascade | #FFF0F5 | #FF6B35 | #4ECDC4 | #45B7D1 | H | 60s |

#### V3 — Paper Sketch (bgColor=#FDF6EC always, inkColor=#3D2B1F always)

| # | Title | color1 | color2 | color3 | Pattern | Duration |
|---|-------|--------|--------|--------|---------|---------|
| 01 | Black Hole | #F72585 | #4CC9F0 | #FFBE0B | D | 60s |
| 02 | Rube Goldberg | #FF6B35 | #4ECDC4 | #45B7D1 | A | 60s |
| 03 | Spinning Triangles | #E76F51 | #2EC4B6 | #FFBF69 | K | 60s |
| 04 | Conway's Life | #FF006E | #3A86FF | #FFBE0B | B | 90s |
| 05 | Boids Flock | #E63946 | #2A9D8F | #E9C46A | O | 60s |
| 06 | Sand Pour | #C77DFF | #06D6A0 | #FF9F1C | M | 60s |
| 07 | Elastic Bands | #FF4D6D | #06D6A0 | #FFD166 | L | 60s |
| 08 | Lissajous Tracer | #D62828 | #457B9D | #F4A261 | N | 90s |
| 09 | Sorting Race | #FC3A52 | #08D9D6 | #F9B208 | G | 60s |
| 10 | Fluid Sim | #E76F51 | #2EC4B6 | #FFBF69 | E | 60s |
| 11 | Catapult Launch | #D62828 | #457B9D | #F4A261 | J | 60s |
| 12 | Wave Machine | #E63946 | #2A9D8F | #E9C46A | C | 90s |
| 13 | Ragdoll Fall | #FF6B35 | #4ECDC4 | #45B7D1 | I | 60s |
| 14 | Tornado Balls | #F72585 | #4CC9F0 | #FFBE0B | H | 60s |
| 15 | Snooker Break | #FF006E | #3A86FF | #FFBE0B | F | 60s |

#### V4 — Ray Geometry Dark (bgColor=#000000 always, all duration=60s, end_behavior=loop)

| # | Title | color1 (ball/hue start) | color2 | color3 | Shape |
|---|-------|------------------------|--------|--------|-------|
| 01 | Parabola Rays | #FF8C00 | #FFFFFF | #FF4080 | parabola |
| 02 | Circle Bounce | #00F5FF | #FFFFFF | #BF00FF | circle |
| 03 | Triangle Reflect | #39FF14 | #FFFFFF | #FF1744 | triangle |
| 04 | Square Ping | #FFE600 | #FFFFFF | #FF006E | square |
| 05 | Ellipse Trace | #FF4500 | #FFFFFF | #4080FF | ellipse |
| 06 | Hexagon Rays | #BF00FF | #FFFFFF | #FFE600 | hexagon |
| 07 | Pentagon Refract | #FF006E | #FFFFFF | #00F5FF | pentagon |
| 08 | Diamond Trace | #00B4FF | #FFFFFF | #FF8C00 | diamond |
| 09 | Star Rays | #FFE600 | #FFFFFF | #BF00FF | star5 |
| 10 | Dome Reflect | #39FF14 | #FFFFFF | #FF4500 | semicircle |
| 11 | Arch Bounce | #FF1744 | #FFFFFF | #00F5FF | arch |
| 12 | Octagon Angles | #CCFF00 | #FFFFFF | #FF006E | octagon |
| 13 | Lens Focus | #FF8C00 | #FFFFFF | #39FF14 | lens |
| 14 | Round Room | #BF00FF | #FFFFFF | #FFE600 | roundedrect |
| 15 | Infinity Loop | #00F5FF | #FFFFFF | #FF1744 | infinity |

#### V5 — Neon Wire Dark (bgColor=#080808 always, FRAME_R=460)

| # | Title | color1 | color2 | color3 | Duration |
|---|-------|--------|--------|--------|---------|
| 01 | Spirograph | #00F5FF | #FF006E | #FFE600 | 90s |
| 02 | Lorenz Attractor | #39FF14 | #FF4500 | #BF00FF | 90s |
| 03 | Harmonograph | #FF8C00 | #4080FF | #FF4080 | 90s |
| 04 | Fourier Circles | #FFE600 | #00F5FF | #FF006E | 60s |
| 05 | Wave Mesh | #00B4FF | #FF1744 | #CCFF00 | 60s |
| 06 | String Art | #BF00FF | #FF8C00 | #00F5FF | 60s |
| 07 | Fractal Tree | #39FF14 | #FFE600 | #FF006E | 60s |
| 08 | Particle Comet | #FF8C00 | #FFE600 | #FFFFFF | 60s |
| 09 | Gear Train | #00F5FF | #FF4500 | #FFE600 | 60s |
| 10 | Elastic String | #FF006E | #00F5FF | #BF00FF | 60s |
| 11 | Chaos Game | #39FF14 | #FFE600 | #FF4500 | 60s |
| 12 | Pulse Grid | #00F5FF | #BF00FF | #FF8C00 | 60s |
| 13 | Lemniscate | #FF006E | #FFE600 | #00F5FF | 60s |
| 14 | Magnetic Field | #FF1744 | #00B4FF | #CCFF00 | 60s |
| 15 | Pendulum Chain | #FFE600 | #FF006E | #00F5FF | 60s |

---

## BACKGROUND PATTERNS (V1/V2/V3 only — V4/V5 have no pattern)

Draw these in the shell's Section C. Colors use `rgba(...)` at very low opacity (0.04–0.08).

| Code | Pattern | Draw code |
|------|---------|-----------|
| **A** | Square grid 80px | `for x 0→W step 80: moveTo(x,0) lineTo(x,H)` + `for y 0→H step 80` |
| **B** | Dot grid 60px | `for x,y step 60: arc(x,y,1.5,0,PI*2) fill` |
| **C** | Diagonal lines 45° | `for offset -H→W+H step 60: moveTo(offset,0) lineTo(offset+H,H)` |
| **D** | Concentric rings | `for r=80; r<1400; r+=80: arc(W/2,H/2,r)` |
| **E** | Horizontal lines 60px | `for y=0; y<H; y+=60: moveTo(0,y) lineTo(W,y)` |
| **F** | Vertical lines 60px | `for x=0; x<W; x+=60: moveTo(x,0) lineTo(x,H)` |
| **G** | Cross-hatch diagonals | Pattern C + mirrored diagonals |
| **H** | Hexagonal grid r=50 | Hex grid with flat tops, spacing=100px |
| **I** | Zigzag rows amp=20 | Sine-based zigzag lines every 80px |
| **J** | Concentric squares | `for s=80; s<1400; s+=80: strokeRect(W/2-s,H/2-s,s*2,s*2)` |
| **K** | Triangle isometric 70px | Equilateral triangle grid, row offset every other row |
| **L** | Plus symbols 70px | Plus sign (+) centered at each grid point |
| **M** | Wavy horizontal lines | `sin(x/60)*15` amplitude waves every 80px |
| **N** | Sunburst radial 24 lines | `for i=0..23: moveTo(W/2,H/2) lineTo(far)` |
| **O** | Scattered dots 200pts | 200 pre-seeded random dots, radius 1.5px |

---

## PHYSICS RULES — CRITICAL (must get these right)

### T01 — Gravity Well
```
- G = 0.4–0.8 (tune: 0.5 = light orbits, 0.8 = spiral-in black hole)
- F = G * source.mass / r²   (NOT F = G*m1*m2/r² — particle mass is always 1)
- Tangential velocity: vx = (-dy/r)*speed, vy = (dx/r)*speed  (perpendicular to radial)
- ABSORB_R = source.radius + 14
- After absorb: respawn from edges with new tangential velocity
- DAMP = 0.9998–0.9999 (near-zero, space friction)
- V3 ONLY: N_BALLS max=20, TRAIL max=60 frames
```

### T02 — Peg Board
```
- Peg rows staggered: even rows offset by peg_spacing/2
- Elastic collision: vx_new = vx * cos(2θ) + vy * sin(2θ)
                              vy_new = vx * sin(2θ) - vy * cos(2θ)
  where θ = angle from ball to peg center
- Gravity: vy += gravity_y each frame (0.8–1.5 typical)
- Ball restitution: 0.5–0.75
- Bin counters: increment when ball y > PLAY_Y+PLAY_H-40
- Respawn ball at top after reaching bin
```

### T03 — Pendulum
```
- V2 ONLY physics constants: G_REAL = 9.81 m/s², PX_PER_M = 200
- Simple pendulum: omega = sqrt(G_REAL / lenM)
                   theta = MAX_ANGLE * cos(omega * physTime + phase)
                   x = pivot_x + lenPx * sin(theta)
                   y = pivot_y + lenPx * cos(theta)   ← NOTE: cos not sin!
- pendulum Wave: 15 pendulums, lengths 350–750px, phase = i*(2π/15)*0.5
- Double pendulum: use RK4 Lagrangian equations (already in T03 engine)
  dω1/dt = [-g(2m1+m2)sinθ1 - m2*g*sin(θ1-2θ2) - 2sin(θ1-θ2)*m2*(ω2²L2+ω1²L1cos(θ1-θ2))]
             / [L1*(2m1+m2-m2*cos(2θ1-2θ2))]
- Newton's Cradle: 5 bobs, only end ones swing (impulse transfer)
- MAX_ANGLE = 0.48 radians for V2 wave
```

### T04 — Particle Container
```
- gravity_y: 0=space, 0.5=earth, 1.2=heavy
- Collision response (elastic): 
    Δv along normal = 2*dot(v_rel, n) / (1/m1 + 1/m2)
    v1 -= Δv/m1 * n;  v2 += Δv/m2 * n
- Vortex force: angle = atan2(dy,dx), fx = -sin(angle)*str, fy = cos(angle)*str
- Buoyancy: if vy < 0 → vy += buoyancy_strength (upward for light particles)
- Hourglass: container = two triangles meeting at narrow gap, flip every 8s
```

### T05 — Chain / Rope / Cloth (Verlet)
```
- Verlet: vx = (x - px) * damp;  px = x;  x += vx
          vy = (y - py) * damp + gravity;  py = y;  y += vy
- Constraint (distance): dx=b.x-a.x; dy=b.y-a.y; diff=(dist-rest)/dist
                          a.x += diff*dx*0.5;  a.y += diff*dy*0.5
                          b.x -= diff*dx*0.5;  b.y -= diff*dy*0.5
- STIFFNESS = 8–12 iterations per frame
- DAMP_V = 0.992–0.996
- Chain wrecking ball: segs=7, link=120px, anchor slides rail, wall centered at ball rest Y
  ballRestY = RAIL_Y + CHAIN_SEGS * LINK_LEN  ← use this for WALL_TOP
  WALL_TOP = ballRestY - (BRICK_ROWS * BRICK_H * 0.55)
```

### T06 — Stacking / Destruction
```
- Angular physics: torque = r × F (cross product)
                   alpha += torque / I  (I = moment of inertia)
                   omega += alpha * dt
                   theta += omega * dt
- Box-box collision: SAT (Separating Axis Theorem) for polygons
- Restitution: 0.3–0.6 for stacking (lower = more stable stacks)
- Tower stability: always add slight random horizontal impulse on spawn
- Rebuild: when all bodies settle (all |vy| < 0.5), rebuild after 2s delay
```

### T07 — Mathematical Tracer
```
- Hypotrochoid: x = (R-r)*cos(t) + d*cos((R-r)/r * t)
                y = (R-r)*sin(t) - d*sin((R-r)/r * t)
                MAX REACH = (R-r) + d  ← MUST be ≤ FRAME_R for V5

- Epitrochoid:  x = (R+r)*cos(t) - d*cos((R+r)/r * t)
                y = (R+r)*sin(t) - d*sin((R+r)/r * t)
                MAX REACH = (R+r) + d  ← MUST be ≤ FRAME_R for V5

- Lissajous: x = A*sin(a*t + delta),  y = B*sin(b*t)
             Common freq pairs: [3,4], [3,5], [5,6], [2,3]

- Lorenz: dx/dt = sigma*(y-x)        sigma=10
          dy/dt = x*(rho-z) - y      rho=28
          dz/dt = x*y - beta*z       beta=8/3
          Scale: multiply by 8–12, center on (FRAME_CX, FRAME_CY+100)

- Harmonograph: x = A*sin(f1*t+p1)*exp(-d1*t) + B*sin(f2*t+p2)*exp(-d2*t)
                y = C*sin(f3*t+p3)*exp(-d3*t)
                f1≈f2≈f3 (ratios like 1.00, 1.002, 2.001)

- Fourier circles: N epicycles, each adds cos(n*t), sin(n*t) components
                   Sum of circles traces any target shape
```

### T08 — Ray Reflection (V4)
```
- ANALYTICAL reflection required (never polygon edge normals — they fail):

  For ANY shape, define F(x,y) = signed distance from boundary
  Inward normal = ∇F / |∇F|

  Circle:   F = R - sqrt((x-cx)²+(y-cy)²)
            ∇F = (-(x-cx)/r, -(y-cy)/r)

  Parabola: archY(x) = vertex_y + a*(x-cx)²
            F = y - archY(x)
            ∇F = (-2*a*(x-cx), 1), normalize it

  Polygon:  For each edge, find closest edge, use edge normal
            But VERIFY with dot(v, n) < 0 before reflecting

  Reflection: v_new = v - 2*dot(v,n)*n
  After EVERY reflection: v = v / |v| * BALL_SPEED  (normalize!)
  Push ball: pos += n * (BALL_R - penetration_depth + 1)

- Starting position: inside shape, away from walls
- Starting angle: reject while(|sin|<0.18 || |cos|<0.18) — prevents axis locking

- Cycle machine: MAX_HITS → 'pause' (3s) → 'fade' (1.2s) → reset
- hue += 0.8 EVERY FRAME (not per bounce)
- Layer canvas: draw incrementally, never clear during 'draw' state
- Clip layer to shape before drawImage
```

### T09 — Agent Simulation
```
- Boids: separation (avoid r=40), alignment (match vel r=80), cohesion (toward center r=120)
  steer = separation*1.5 + alignment*1.0 + cohesion*1.0
  max_speed = 3.5, max_force = 0.12
  V3 max=80 agents

- Conway's Life: cell_size=18px, grid=60×90 for 1080×1920
  rule: cell=1 if (alive && 2-3 neighbors) || (dead && 3 neighbors)
  tick every 120ms

- Sorting: visualize bars, animate swaps with color flash
  Multiple algorithms side by side with same data
```

---

## OUTPUT FILE RULES

### File naming
```
simulations/v1/01_orbital_slingshot_v1.html     ← V1 sims 01-15
simulations/v2/16_chain_wrecking_ball_v2.html   ← V2 sims 16-30 (internal 01-15)
simulations/v3/01_black_hole_v3.html            ← V3 sims 01-15
simulations/v4/01_parabola_rays_v4.html         ← V4 sims 01-15
simulations/v5/01_spirograph_v5.html            ← V5 sims 01-15
```

**IMPORTANT:** V2 file numbers use GLOBAL numbering (16–30), not internal (01–15).

### Required structure — every generated file must have ALL of these:
```
✅ canvas id="c"  width=1080  height=1920
✅ <button id="btn-record" onclick="toggleRecording()">
✅ <div id="rec-time">  inside rec-panel
✅ window.SIM_DURATION_SEC = N  (from manifest)
✅ window.SIM_END_BEHAVIOR = 'fade_black' | 'loop'
✅ window.forceStopRecording = stopRecording
✅ window.startAmbient = initAudio
✅ Fade-to-black at (duration-2)*1000ms
✅ Auto-stopRecording when fa >= 1 && isRecording
✅ MediaRecorder capture: canvas.captureStream(60) + audioDestStream
✅ Download filename format: v1_01_title_${Date.now()}.webm
```

---

## HOW TO REQUEST GENERATION

### Simple request format:
```
Generate [VERSION] simulations [RANGE].
Use the master prompt rules.
```

### Examples:
- `"Generate V1 simulations 1–5"` → produces 5 files using SHELL_V1 + correct templates
- `"Generate V2 simulation 12 (Pendulum Wave)"` → 1 file, SHELL_V2 + T03, dur=90s
- `"Generate all V4 simulations"` → 15 files using SHELL_V4 + T08, all shapes
- `"Generate V3 simulations 1, 5, 9"` → 3 specific files

### When you give this request, the AI will automatically:
1. Look up the simulation in the manifest color table above
2. Pick the correct template from the mapping table
3. Open the correct shell file
4. Fill sections A–E with exact manifest colors + template physics
5. Apply the version drawing style
6. Output a complete self-contained HTML file
7. Use the correct output filename

---

## COMMON MISTAKES TO AVOID

| ❌ Wrong | ✅ Correct |
|---------|-----------|
| Inventing colors | Use EXACT hex from manifest table above |
| Using strokeRect for V1 border | Use 4 filled panel rects (top/bottom/left/right) |
| Placing V2 wall position wrong | WALL_TOP = ballRestY - BRICK_ROWS*BRICK_H*0.55 |
| Polygon reflection for V4 | Use analytical ∇F gradient reflection |
| V4 hue per bounce | hue += 0.8 EVERY FRAME |
| V5 curves beyond FRAME_R | Check (R-r)+d ≤ 460 for hypo, (R+r)+d ≤ 460 for epi |
| V3 orbiters > 20 | Max 20 orbiters, max 60 trail frames, 1500 stipple dots |
| Forgetting normalizeSpeed() | After EVERY V4 reflection: re-normalize to BALL_SPEED |
| V1 balls drawing outside border | Always clip draw calls to ctx.rect(PX,PY,PW,PH) |
| V2 pendulum with wrong physics | omega=sqrt(G_REAL/lenM), theta=A*cos(omega*t+phase) |
| Wrong V2 file numbering | V2 files are 16_title_v2.html NOT 01_title_v2.html |
| V5 title left-aligned + dim | Title must be CENTERED (W/2), two-pass glow+white render |
| V5 title low opacity (0.5) | globalAlpha=1, bright white core + NEON[0] glow pass |
| V2 badge top-LEFT (x=50) | V2 badge: textAlign='right', x=W-50, y=50 (TOP-RIGHT) |
| V3 badge rotated top-left | V3 badge: textAlign='right', x=W-46, y=52, no rotation |
| V5 badge bottom-right (y=H-90) | V5 badge: y=55 (TOP-RIGHT corner, same level as other shells) |

---

## QUICK REFERENCE CARD

```
VERSION  SHELL FILE               FONT           BORDER              AUDIO
V1       SHELL_V1_retro_pixel     Courier 900    4 filled panels     128 BPM kick/snare
V2       SHELL_V2_clean_minimal   Helvetica 300  1px hairline        80 BPM pad
V3       SHELL_V3_paper_sketch    Georgia 700    6px+2px double ink  triangle wave + pluck
V4       SHELL_V4_ray_dark        Courier mono   none (black bg)     bass drone + ping
V5       SHELL_V5_neon_wire       Courier mono   FRAME_R ring        sub drone + arp

PHYSICS  TEMPLATE FILE            USE FOR
T01      T01_gravity_well         Orbital, Black Hole, Magnetic, N-body
T02      T02_peg_board            Galton, Plinko, Marble Race, Xylophone
T03      T03_pendulum             Pendulum wave, double, triple, cradle
T04      T04_particle_container   Sand, Fluid, Tornado, Gyro, Ball pit
T05      T05_chain_rope_cloth     Chain, Bridge, Cloth, Bead, Wrecking ball
T06      T06_stacking_destruction Tower, Dominos, Polygon, Avalanche
T07      T07_mathematical_tracer  Spirograph, Lorenz, Harmonograph, Fourier
T08      T08_ray_reflection       ALL V4 shapes — ball bouncing in container
T09      T09_agent_simulation     Boids, Conway's Life, Sorting Race
```

---

## CHANGELOG — SHELL UPDATES

| Session | Shell | What changed | Rule added |
|---------|-------|-------------|------------|
| Session 1 | V1 | Balls escaping border → 4 filled panel rects + PX/PY clip | V1 border panels rule |
| Session 1 | V2 | Pendulums 28× too fast → real physics omega=√(g/L) | V2 real physics constants |
| Session 2 | V2 | Chain ball not hitting wall → WALL_TOP = ballRestY - offset | T05 wall placement rule |
| Session 2 | V4 | Ball escaping parabola → analytical ∇F gradient reflection | T08 analytical reflection rule |
| Session 2 | V3 | Black Hole lagging → N_BALLS=20, TRAIL=60, STIPPLE=1500 | V3 performance caps |
| **Session 3** | **V5** | **Title dim + left-aligned → centered, bright white + neon glow** | **V5 HUD title spec** |
| **Session 3** | **V2** | **Badge top-left → top-right (x=W-50, y=50)** | **All versions badge = top-right** |
| **Session 3** | **V3** | **Badge rotated top-left → top-right (x=W-46, y=52, no rotate)** | **All versions badge = top-right** |
| **Session 3** | **V5** | **Badge bottom-right (y=H-90) → top-right (y=55)** | **All versions badge = top-right** |

**RULE: Version badge (V1/V2/V3/V4/V5) is ALWAYS top-right corner on every shell.**

---

*Keep this file with your project. Give it to the AI at the start of every session.*
*Last updated: CodeAndGravity v3.0 — session 3 — HUD + badge fixes*
