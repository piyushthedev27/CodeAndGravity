# ⚛️ Automated Physics — Complete Project Documentation

> **CodeAndGravity** · End-to-end pipeline for automated physics simulation videos
> HTML Canvas → Browser Recording → YouTube Shorts

---

## Table of Contents

1. [What This Project Is](#1-what-this-project-is)
2. [How the Full Pipeline Works](#2-how-the-full-pipeline-works)
3. [Project Folder Structure](#3-project-folder-structure)
4. [The Manifest — simulations_manifest.json](#4-the-manifest--simulations_manifestjson)
5. [The 5 Versions Explained](#5-the-5-versions-explained)
6. [generate_all.py — How Simulations Are Built](#6-generate_allpy--how-simulations-are-built)
7. [How Each HTML Simulation Works](#7-how-each-html-simulation-works)
8. [ambient.js — The Shared Engine](#8-ambientjs--the-shared-engine)
9. [Duration Control System](#9-duration-control-system)
10. [record_playwright.py — Automated Recording](#10-record_playwrightpy--automated-recording)
11. [uploader_auto.py — YouTube Upload](#11-uploader_autopy--youtube-upload)
12. [make_compilation.py — Compilation Builder](#12-make_compilationpy--compilation-builder)
13. [generate_ideas.py — AI Idea Generator](#13-generate_ideaspy--ai-idea-generator)
14. [Status Tracking System](#14-status-tracking-system)
15. [Upload Schedule System](#15-upload-schedule-system)
16. [index.html — Dashboard](#16-indexhtml--dashboard)
17. [Complete Quick-Start Guide](#17-complete-quick-start-guide)
18. [Common Errors & Fixes](#18-common-errors--fixes)
19. [Future Roadmap](#19-future-roadmap)
20. [Demo Simulation Review — Session Changelog](#20-demo-simulation-review--session-changelog)

---

## 1. What This Project Is

**Automated Physics** is a fully automated content production pipeline for the YouTube channel **CodeAndGravity**. It takes physics and math simulations from idea all the way to a scheduled YouTube Shorts video — with almost no manual work.

### What it produces

- **75 physics/math simulations** across 5 visual styles (versions)
- Each video: `1080 × 1920` portrait format (YouTube Shorts)
- Each video: `60–90 seconds` long with synchronized audio
- Output format: `.webm` (VP9 video + Opus audio)

### The core idea

Instead of recording screen captures manually, the simulations run inside a browser tab and record themselves. The browser's own `MediaRecorder` API captures both the canvas animation and the Web Audio output into a single `.webm` file — no screen capture software needed.

---

## 2. How the Full Pipeline Works

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         FULL PIPELINE                                    │
└─────────────────────────────────────────────────────────────────────────┘

  STEP 1: PLAN
  ┌─────────────────────┐
  │  generate_ideas.py  │  ← AI generates new simulation ideas
  │  (optional)         │    and writes them into the manifest JSON
  └──────────┬──────────┘
             │
             ▼
  STEP 2: BUILD
  ┌────────────────────────────────────────┐
  │  simulations_manifest.json             │  ← Master database of all
  │  (75 simulation specs)                 │    simulations (colors, physics,
  └──────────────────┬─────────────────────┘    durations, styles)
                     │
                     ▼
  ┌────────────────────────────────────────┐
  │  generate_all.py                       │  ← Reads JSON → writes 75 HTML
  │                                        │    files + regenerates index.html
  └──────────────────┬─────────────────────┘
                     │
                     ▼
  ┌──────────────────────────────────────────────────────────┐
  │  simulations/                                            │
  │    v1/  (15 files)  ← Retro Pixel Art                   │
  │    v2/  (15 files)  ← Clean Modern Minimal              │
  │    v3/  (15 files)  ← Paper Sketch                      │
  │    v4/  (15 files)  ← Ray Geometry Dark (new)           │
  │    v5/  (15 files)  ← Neon Wire Dark (new)              │
  └──────────────────┬───────────────────────────────────────┘
                     │
                     ▼
  STEP 3: RECORD
  ┌─────────────────────────────────────────────────────────┐
  │  record_playwright.py                                   │
  │                                                         │
  │  Playwright launches headless Chromium →                │
  │  Opens each HTML file → clicks "Start Rec" button →    │
  │  Waits duration_sec seconds →                           │
  │  Calls forceStopRecording() →                           │
  │  Downloads .webm file to exports/v1/ (or v2/v3/v4/v5)  │
  └──────────────────┬──────────────────────────────────────┘
                     │
                     ▼
  STEP 4: (OPTIONAL) COMPILE
  ┌─────────────────────────────────────────────────────────┐
  │  make_compilation.py                                    │
  │                                                         │
  │  Takes multiple recorded .webm files →                  │
  │  Generates animated title cards with Pillow →           │
  │  Converts portrait to landscape with ffmpeg →           │
  │  Outputs a single YouTube compilation .mp4              │
  └──────────────────┬──────────────────────────────────────┘
                     │
                     ▼
  STEP 5: UPLOAD
  ┌─────────────────────────────────────────────────────────┐
  │  uploader_auto.py                                       │
  │                                                         │
  │  Selenium opens Chrome with saved YouTube login →       │
  │  Uploads .webm files one by one →                       │
  │  Sets title, description, hashtags →                    │
  │  Schedules according to schedule.json →                 │
  │  Updates status.json with "uploaded: true"              │
  └─────────────────────────────────────────────────────────┘
```

---

## 3. Project Folder Structure

```
Automated Physics/
│
├── config/
│   ├── simulations_manifest.json   ← MASTER DATABASE (all 75 sim specs)
│   ├── schedule.json               ← YouTube upload time slots
│   ├── status.json                 ← Legacy status (all versions)
│   ├── status.v1.json              ← Recording/upload state for v1
│   ├── status.v2.json              ← Recording/upload state for v2
│   ├── status.v3.json              ← Recording/upload state for v3
│   ├── status.v4.json              ← Recording/upload state for v4
│   └── status.v5.json              ← Recording/upload state for v5
│
├── simulations/
│   ├── ambient.js                  ← Shared engine (audio + recording)
│   ├── bg.js                       ← Background drawing stub
│   ├── hud.js                      ← HUD (heads-up display) stub
│   ├── v1/  (15 HTML files)        ← Retro Pixel Art simulations
│   ├── v2/  (15 HTML files)        ← Clean Modern simulations
│   ├── v3/  (15 HTML files)        ← Paper Sketch simulations
│   ├── v4/  (15 HTML files)        ← Ray Geometry Dark simulations
│   └── v5/  (15 HTML files)        ← Neon Wire Dark simulations
│
├── exports/
│   ├── v1/   ← Recorded .webm files for version 1
│   ├── v2/   ← Recorded .webm files for version 2
│   ├── v3/   ← Recorded .webm files for version 3
│   ├── v4/   ← Recorded .webm files for version 4
│   └── v5/   ← Recorded .webm files for version 5
│
├── generate_all.py         ← Builds all HTML files from the manifest
├── generate_ideas.py       ← AI-powered idea generator (OpenAI/Claude/Gemini)
├── record_playwright.py    ← Automated browser recorder (Playwright)
├── uploader_auto.py        ← Automated YouTube uploader (Selenium)
├── make_compilation.py     ← Compilation video builder (ffmpeg + Pillow)
├── rebuild_v3_clean.py     ← Utility to rebuild v3 files cleanly
├── index.html              ← Dashboard - click to preview any simulation
├── template_generator.html ← HTML template playground
└── README.md               ← This documentation
```

---

## 4. The Manifest — simulations_manifest.json

This is the **single source of truth** for every simulation. It is a JSON object with 5 keys (`v1` through `v5`), each containing an array of 15 simulation entries.

### Full field reference

```json
{
  "v1": [
    {
      "num": "01",
      "title": "Orbital Slingshot",
      "file": "simulations/v1/01_orbital_slingshot_v1.html",
      "mood": "epic",

      "bgColor": "#F0F7FF",
      "pattern": "D",
      "pattern_name": "Concentric rings from center",
      "accent_set": "Set G",

      "color1": "#D62828",
      "color2": "#457B9D",
      "color3": "#F4A261",

      "physics_setup": "Massive central static sun. Smaller comet balls...",
      "special_mechanic": "Comets slingshot around the sun leaving bright trails...",
      "tone_mood": "epic",
      "matter_bodies": "15 dynamic comet balls + 1 static central sun",

      "duration_sec": 60,
      "end_behavior": "fade_black",
      "loop_content": true
    }
  ]
}
```

### Field-by-field explanation

| Field | Type | What it does |
|---|---|---|
| `num` | string | Two-digit number `"01"` to `"15"` within the version |
| `title` | string | Display name of the simulation |
| `file` | string | Relative path to the generated HTML file |
| `mood` | string | Emotional tone — `epic`, `bouncy`, `relaxed`, `chaos`, `minimal` |
| `bgColor` | hex string | Background fill color of the canvas |
| `pattern` | string | Letter A–O selecting which background pattern to draw |
| `pattern_name` | string | Human-readable description of the pattern |
| `accent_set` | string | Named group identifier for the color combination |
| `color1` | hex string | Primary accent — used for main physics objects and HUD title |
| `color2` | hex string | Secondary accent — used for secondary objects, constraints |
| `color3` | hex string | Highlight accent — used for impacts, counters, particles |
| `physics_setup` | string | Prompt/spec describing the physics bodies and layout |
| `special_mechanic` | string | Description of the unique behavior or event |
| `tone_mood` | string | Duplicate of `mood` (kept for compatibility) |
| `matter_bodies` | string | Lists which bodies use Matter.js vs pure math |
| `duration_sec` | integer | How long the simulation runs before stopping |
| `end_behavior` | string | `"fade_black"` (default), `"loop"`, or `"freeze"` |
| `loop_content` | boolean | Whether the simulation resets and loops internally |

### V4-specific extra fields

```json
{
  "shape": "circle",
  "hud_label": "HITS",
  "max_rays": 280,
  "source_count": 1
}
```

> **Note:** `hud_label` is simulation-specific — `"HITS"` for the Circle Mirror trail ball, `"RAY"` for all ray casting shapes. `max_rays` is also per-simulation (e.g. `280` for Circle Mirror, `200` for Parabola, `100` for Star). See Section 5 for the distinction between V4 archetypes.

### Background patterns (A–O)

| Code | Pattern |
|---|---|
| A | Square grid, 80px spacing |
| B | Dot grid, every 60px |
| C | Diagonal lines at 45° |
| D | Concentric rings from center |
| E | Horizontal lines, 60px spacing |
| F | Vertical lines, 60px spacing |
| G | Cross-hatch (both diagonals) |
| H | Hexagonal grid, radius 50px |
| I | Zigzag rows, amplitude 20px |
| J | Concentric squares from center |
| K | Triangle isometric grid, 70px |
| L | Plus symbols, 70px spacing |
| M | Wavy horizontal lines |
| N | Sunburst radial, 24 lines |
| O | Scattered fixed dots, 200 points |

---

## 5. The 5 Versions Explained

### Version 1 — Retro Pixel Art (v1)

- **Style:** Bold, chunky, retro arcade feel
- **Typography:** Courier New, 900 weight, 72px
- **Stroke width:** 5px
- **Shadow:** Solid 8×8px offset in dark navy `#1A1A2E`
- **Border:** Drawn as 4 solid filled panel rectangles (top, bottom, left, right) covering each canvas edge — not a single `strokeRect`. This means even if a physics body clips the edge, the panel covers it visually.
- **Colors:** Saturated, high-contrast block colors
- **HUD title:** Stacked 4-layer text (shadow → outline → color fill → highlight offset)
- **Play area system:** `PX`, `PY`, `PW`, `PH` constants define a strict inner play area aligned to the visual border. All physics bodies (walls, pegs, bins, spawn points) are placed using these offsets. Ball rendering is clipped to this rect with `ctx.save() / ctx.clip() / ctx.restore()` so nothing ever visually crosses the border.
- **Physics walls:** 4 invisible static Matter.js rectangle bodies (`wallT = 80px` thick) are aligned exactly to the play area edges so fast-moving balls cannot tunnel through.
- **Simulations 01–15:** Classic physics (pendulums, galton board, marble race, etc.)

### Version 2 — Clean Modern Minimal (v2)

- **Style:** Surgical, clean, Swiss design influence
- **Typography:** Helvetica Neue, 300 weight (light), 56px
- **Stroke width:** 2px
- **Shadow:** Soft `rgba(0,0,0,0.10)` 4px offset
- **Border:** 1px hairline inner border
- **Colors:** Restrained, minimal palettes
- **HUD title:** Just the title, thin weight, slight offset
- **Physics accuracy:** Pendulum simulations use real-world constants — `G_REAL = 9.81` m/s², `PX_PER_M = 200` (200px = 1 metre), giving natural periods of ~1.9s–3.1s. `omega = Math.sqrt(G_REAL / lenM)` — the correct small-angle physics formula. Theta is solved with the exact analytic formula `theta = MAX_ANGLE × introScale × cos(omega × physTime + phase)` rather than numeric velocity accumulation, so pendulums never drift, speed up, or slow down. `physTime` accumulates in real seconds (`dt = dtMs / 1000`).
- **Swing angle:** `MAX_ANGLE = 0.48` radians (~27.5°) — visible swing without significantly breaking the small-angle approximation.
- **Phase stagger:** Each pendulum starts at a different phase so the wave pattern is visible from the very first frame: `phase = i × (π × 2 / NUM_PENDS) × 0.5`
- **GSAP intro:** Each bob animates in with `back.out(1.5)` easing, staggered `delay: i × 0.08s`. The `introScale` multiplier is applied to both theta amplitude and length simultaneously, so bobs grow outward from zero length naturally rather than appearing at full length and then starting to swing.
- **Simulations 16–30 (01–15 internally):** Same physics concepts, reimagined aesthetically

### Version 3 — Paper Sketch (v3)

- **Style:** Hand-drawn, organic, paper texture feel
- **Typography:** Georgia serif, 700 weight, 64px
- **Stroke width:** 3px with round lineCap and lineJoin
- **Shadow:** Organic `rgba(61,43,31,0.18)` offset at 6×4px
- **Border:** Double border (6px outer + 2px inner) in dark brown `#3D2B1F`
- **Special:** `addSketchTexture()` adds stippled dots inside shapes to simulate pencil texture
- **HUD title:** Title + hand-drawn underline stroke using color2
- **Simulations 01–15:** Unique concepts — Black Hole, Boids Flock, Conway's Life, Fluid Sim, etc.

### Version 4 — Ray Geometry Dark (v4) ⭐ New

- **Style:** Dark minimal, mathematical, laser-room aesthetic
- **Background:** Pure black `#000000`, no pattern
- **Physics engine:** None — pure Canvas 2D math
- **Two simulation archetypes exist in V4:**

**Archetype A — Ray Casting** (14 of the 15 shapes):
  - ONE large geometric shape as 3px white outline (no fill)
  - 1–3 tiny colored source dots (6px radius) cast rays that reflect off walls
  - Rays are thin 1.5px lines, color shifts amber→purple→cyan as count grows
  - HUD: `"RAY : N"` in bold monospace white — no box
  - Loop: rays accumulate → fill shape → pause 2s → reset → repeat

**Archetype B — Trail Ball** (Circle Mirror simulation):
  - A single ball bounces continuously inside the circle, starting at a **random position** inside the circle (not the centre)
  - Every frame, a trail segment is drawn from previous to current position onto a persistent off-screen `layer` canvas — `MAX_TRAIL = 4000` points stored
  - `hue` advances `+0.8` per frame (not per bounce) — smooth continuous color change matching the ball exactly; on bounce, hue continues uninterrupted
  - Trail is rendered in 3 glow passes: `lineWidth [9, 4.5, 1.8]`, `shadowBlur [22, 10, 0]`, `globalAlpha [0.35, 0.75, 1.0]`
  - Ball rendered in 3 layers: aura radial gradient (radius × 4) → coloured body (`shadowBlur: 32`) → white hot core (radius × 0.42); 4 ghost dots trail behind
  - After every bounce, velocity is **re-normalised to `BALL_SPEED`** to prevent floating-point drift causing single-axis locking
  - Ball is pushed strictly to `CX + nx × (R − BALL_R − 3)` after reflection to prevent tunnelling through the wall
  - **Cycle state machine** — three explicit states:
    - `'draw'` → ball moves, trail accumulates until `MAX_HITS = 280`
    - `'pause'` → ball stops, pattern stays visible for 3 seconds
    - `'fade'` → overlay fades to black over ~1.2s → layer canvas cleared → ball re-initialised with new random angle → cycle repeats
  - HUD label: `"HITS"`, counter color and progress bar gradient match current hue live; V4 version badge also matches hue
  - Starting angle rejects near-axis directions (`|sin| < 0.18 || |cos| < 0.18`) to prevent single-axis locking
  - `FRAME_R = 460px` — same radius as the V5 containment system

- **15 shapes:** Parabola, Circle, Triangle, Square, Ellipse, Hexagon, Pentagon, Diamond, Star, Semicircle, Arch, Octagon, Lens, Rounded Rect, Infinity ∞

### Version 5 — Neon Wire Dark (v5) ⭐ New

- **Style:** Dark background with glowing neon line art
- **Background:** Near-black `#080808`
- **Physics engine:** Mostly pure math (no Matter.js), some custom spring physics
- **Visual:** Thin glowing colored lines, no fills, no solid shapes
- **Typography:** Monospace, 48px, 0.5 opacity white (subtle)
- **Containment system:** All simulations use `FRAME_R = 460` as a circular boundary. `FRAME_CX = W/2`, `FRAME_CY = H/2 + 60` (shifted down 60px to leave room for the HUD title above). Curves are mathematically constrained so their maximum reach ≤ `FRAME_R`. At runtime, both endpoints of each drawn segment are checked before drawing — `dist = √((x−CX)² + (y−CY)²) ≤ FRAME_R` — segments outside are skipped. The layer canvas is then clipped with `ctx.arc() + ctx.clip()` before compositing, making overflow impossible even from floating-point rounding. A slow per-frame fade `rgba(0,0,0,0.003)` prevents the layer from saturating to solid white over time.
- **Decorative frame ring:** A `rgba(255,255,255,0.3)` circle drawn at `FRAME_R + 8`. 72 tick marks around it — every 6th tick is a major coloured tick, the rest are minor white ticks. A centre dot marks `(FRAME_CX, FRAME_CY)`.
- **Spirograph curve parameters** — 6 layered curves, all mathematically constrained to `FRAME_R = 460`:

| Curve | Type | Formula | Max reach |
|---|---|---|---|
| 1 | hypotrochoid | (R−r)+d = (300−113)+150 | 337px ✓ |
| 2 | epitrochoid  | (R+r)+d = (200+60)+90  | 350px ✓ |
| 3 | hypotrochoid | (R−r)+d = (260−80)+200 | 380px ✓ |
| 4 | hypotrochoid | (R−r)+d = (350−150)+110| 310px ✓ |
| 5 | epitrochoid  | (R+r)+d = (160+40)+70  | 270px ✓ |
| 6 | hypotrochoid | (R−r)+d = (220−88)+130 | 262px ✓ |

- **15 simulations:** Spirograph, Lorenz Attractor, Harmonograph, Fourier Circles, Wave Mesh, String Art, Fractal Tree, Particle Comet, Gear Train, Elastic String, Chaos Game, Pulse Grid, Lemniscate, Magnetic Field, Pendulum Chain

---

## 6. generate_all.py — How Simulations Are Built

This is the **code generator**. It reads `simulations_manifest.json` and creates or updates the HTML simulation files.

### What it generates

1. **75 HTML simulation files** (one per manifest entry)
2. **index.html** — the visual dashboard

### How it works

```python
# Pseudocode of the generation loop
for version in ['v1', 'v2', 'v3', 'v4', 'v5']:
    for sim in manifest[version]:
        pattern_code  = get_pattern_code(sim['pattern'], version)
        shape_code    = SHAPES[version]        # drawing functions
        hud_code      = HUD[version]           # title rendering
        
        html = TEMPLATE.format(
            title       = sim['title'],
            bgColor     = sim['bgColor'],
            color1      = sim['color1'],
            color2      = sim['color2'],
            color3      = sim['color3'],
            version     = version,
            duration_sec= sim['duration_sec'],
            end_behavior= sim['end_behavior'],
            ...
        )
        
        write_file(sim['file'], html)

generate_index_html(all_sims)
```

### Important behaviour

- **Does NOT overwrite v4 and v5** — these have hand-crafted simulation code, so the generator skips them if the file already exists
- **Does overwrite v1/v2/v3** — these are template-generated boilerplate stubs (the actual physics code is added manually or by AI separately)
- **Always regenerates `index.html`** — the dashboard is fully rebuilt every run

### V4 hand-crafted implementation reference

Because the generator skips existing V4 files, new V4 simulations must be written manually. The following rules apply to all V4 files, derived from the approved Circle Mirror implementation:

- Use `trailPoints[]` array (not a pre-traced rays array). `MAX_TRAIL = 4000` points maximum.
- `hue += 0.8` every frame — not per bounce, not per event.
- 3-pass glow trail: `lineWidth [9, 4.5, 1.8]`, `shadowBlur [22, 10, 0]`, `globalAlpha [0.35, 0.75, 1.0]`.
- Ball radius minimum 18–20px. Render in 3 layers: aura gradient → coloured body → white hot core.
- After reflection: re-normalise velocity to `BALL_SPEED` every single bounce.
- Clip layer canvas to the container shape before `drawImage` — overflow must be impossible.
- Starting angle rejection: `while (|sin(angle)| < 0.18 || |cos(angle)| < 0.18)`.
- Cycle states named `'draw'`, `'pause'`, `'fade'` — use a `state` variable, not booleans.

### V3 approval status

V3 (Paper Sketch) simulations were reviewed and **approved without changes**. No template modifications are needed for V3.

### Running it

```bash
cd "Automated Physics"
python generate_all.py
```

---

## 7. How Each HTML Simulation Works

Every simulation HTML file follows this exact structure:

```html
<!DOCTYPE html>
<html>
<head>
  <style>
    /* Canvas fills viewport, centered */
    /* body.rotated canvas { transform: rotate(90deg); } */
  </style>
</head>
<body>
  <canvas id="c"></canvas>

  <!-- External dependencies -->
  <script src="https://cdnjs.cloudflare.com/.../anime.min.js"></script>
  <script src="https://cdnjs.cloudflare.com/.../gsap.min.js"></script>
  <script src="../ambient.js"></script>   <!-- audio + recording engine -->
  <script src="../bg.js"></script>        <!-- background stub -->
  <script src="../hud.js"></script>       <!-- HUD stub -->
  <script src="https://cdnjs.cloudflare.com/.../matter.min.js"></script>

  <script>
    // 1. Duration control
    window.SIM_DURATION_SEC = 60;
    window.SIM_END_BEHAVIOR = "fade_black";

    // 2. Canvas setup (1080×1920, DPR-aware)
    const W = 1080, H = 1920;
    const DPR = Math.min(window.devicePixelRatio || 1, 2);
    const canvas = document.getElementById('c');
    const ctx = canvas.getContext('2d');
    canvas.width = W * DPR;
    canvas.height = H * DPR;
    ctx.scale(DPR, DPR);

    // 3. Style constants
    const VERSION = 'v1';
    const STYLE = { v1: { strokeW: 5, ... }, v2: { strokeW: 2, ... }, ... }[VERSION];
    const color1 = "#D62828";
    const color2 = "#457B9D";
    const color3 = "#F4A261";
    const bgColor = "#F0F7FF";

    // 4. Matter.js engine (if physics needed)
    const engine = Engine.create();

    // 5. Shape drawing functions (drawFlatRect, drawFlatCircle)
    function drawFlatRect(x, y, w, h, col) { ... }
    function drawFlatCircle(x, y, r, col) { ... }

    // 6. Background function
    function drawRetroBg() {
      ctx.fillStyle = bgColor;
      ctx.fillRect(0, 0, W, H);
      // draw pattern (concentric rings / dots / lines etc)
      // draw border
    }

    // 7. HUD title renderer
    window.hudDraw = function(ctx, width, height) {
      // draws simulation title at top of canvas
    };

    // 8. Simulation logic
    function init() { /* spawn physics bodies */ }

    // 9. Main animation loop
    function loop() {
      drawRetroBg();
      // draw all physics bodies
      Engine.update(engine, 1000 / 60);
      if (window.hudDraw) window.hudDraw(ctx, W, H);
      requestAnimationFrame(loop);
    }

    init();
    if (window.HUD) window.HUD.init('01', 'Orbital Slingshot');
    if (window.initRecordingStudio) window.initRecordingStudio(canvas);
  </script>
</body>
</html>
```

### Canvas resolution

The canvas is always `1080 × 1920` logical pixels. On high-DPI (Retina) screens, `DPR = 2` so the actual canvas bitmap is `2160 × 3840` — but during Playwright recording, `devicePixelRatio` is forced to `1` to keep it at exactly 1080×1920 and reduce encoding work.

### URL parameters

Each simulation accepts query string parameters:

| Parameter | Values | Effect |
|---|---|---|
| `?rotate=true` | true/false | Rotates canvas 90° (for landscape preview) |
| `?record=true` | true/false | Auto-starts recording immediately |
| `?duration=60` | integer | Auto-stops recording after N seconds |

---

## 8. ambient.js — The Shared Engine

`ambient.js` is the heart of the project. Every simulation loads it. It provides:

### 8.1 Web Audio Engine

```javascript
// Creates the audio context and master gain
const actx = new AudioContext();
const masterGain = actx.createGain();
masterGain.connect(actx.destination);

// Exposed functions:
window.startAmbient()     // starts background music
window.playNote(freq, duration, type)  // plays a single tone
window.playChord([f1, f2, f3])         // plays multiple tones together
```

**Music system:**
- 128 BPM electronic beat (kick, snare, hi-hat, bass, arp synth)
- Web Audio API only — no audio files needed
- Captured directly into the recording via `createMediaStreamDestination()`

### 8.2 Recording Studio UI

`ambient.js` automatically injects a small control panel into every simulation page:

```
[ 🔄 Rotate 90° ]  [ ⏺ Start Rec ]
```

When recording is active it shows:
```
● RECORDING
⏱ Time    00:30
🎥 Codec   VP9+Opus
📊 Size    42 frames
🎞 FPS     60
```

### 8.3 Recording Engine (dual-mode)

The recorder tries **WebCodecs first** (modern, high-quality), falls back to **MediaRecorder** (widely supported):

**Mode 1 — WebCodecs (VP9 + Opus):**
```
VideoEncoder → VP9 @ 8 Mbps, 60fps
AudioEncoder → Opus @ 128 kbps
WebMMuxer → combines into .webm
```

**Mode 2 — MediaRecorder fallback:**
```
canvas.captureStream(60) + mediaDest stream
→ MediaRecorder (VP8 or VP9 + Opus)
→ .webm chunks collected → Blob download
```

### 8.4 Duration Fade Manager

When `window.SIM_DURATION_SEC` is set, `ambient.js` automatically runs a fade-to-black overlay:

```javascript
// Injected by ambient.js at page load:
(function() {
  const dur = window.SIM_DURATION_SEC;
  const fadeStart = (dur - 2) * 1000;  // 2 seconds before end
  const fadeEnd   = dur * 1000;

  // At fadeStart: begins overlaying black with increasing alpha
  // At fadeEnd:   full black, animation context preserved
})();
```

This means every simulation fades cleanly to black exactly 2 seconds before the recording stops — no abrupt cuts.

### 8.5 Exposed global functions

| Function | Called by | What it does |
|---|---|---|
| `window.startAmbient()` | `record_playwright.py` | Starts the audio engine |
| `window.forceStopRecording()` | `record_playwright.py` | Stops recording and triggers download |
| `window.initRecordingStudio(canvas)` | Each HTML sim | Attaches recording UI to a specific canvas |

### 8.6 Standard Implementation Patterns

These patterns are used consistently across all simulation files and are the reference implementation for any new simulations.

**MediaRecorder capture setup:**
```javascript
const vs = canvas.captureStream(60);
const combined = new MediaStream([...vs.getTracks()]);
if (audioDestStream) audioDestStream.getTracks().forEach(t => combined.addTrack(t));
const opts = MediaRecorder.isTypeSupported('video/webm;codecs=vp9,opus')
  ? { mimeType: 'video/webm;codecs=vp9,opus', videoBitsPerSecond: 8_000_000 }
  : { mimeType: 'video/webm', videoBitsPerSecond: 6_000_000 };
```

**Fade to black + auto-stop pattern** (used inside each simulation's animation loop):
```javascript
const dur       = window.SIM_DURATION_SEC * 1000;
const fadeStart = (window.SIM_DURATION_SEC - 2) * 1000;

if (elapsed >= fadeStart) {
  const fa = Math.min((elapsed - fadeStart) / 2000, 1);
  ctx.fillStyle = `rgba(0,0,0,${fa})`;
  ctx.fillRect(0, 0, W, H);
  if (fa >= 1 && isRecording) stopRecording();
}
```

**Audio destination stream setup** (dual routing — speakers AND recording):
```javascript
const dest = actx.createMediaStreamDestination();
masterGain.connect(actx.destination); // → speakers
masterGain.connect(dest);             // → recording capture
audioDestStream = dest.stream;
window._audioDestStream = audioDestStream;
```

---

## 9. Duration Control System

Each simulation has three duration-related JSON fields:

| Field | Example | Meaning |
|---|---|---|
| `duration_sec` | `60` | Total video length in seconds |
| `end_behavior` | `"fade_black"` | What happens at the end |
| `loop_content` | `true` | Whether the sim loops internally |

### end_behavior values

**`"fade_black"` (default):**
- At `duration_sec - 2`: black overlay fades in over 2 seconds
- At `duration_sec`: pure black, animation stops
- Best for: all v1/v2/v3/v5 simulations

**`"loop"`:**
- When timer hits `duration_sec`, the simulation resets and starts again
- The recording continues until `forceStopRecording()` is called externally
- Best for: v4 ray simulations (rays fill shape → reset → rebuild)

**`"freeze"`:**
- Animation stops instantly at `duration_sec`
- Last frame stays visible
- Best for: debugging or freeze-frame endings

### Duration recommendations by simulation type

| Type | Recommended duration |
|---|---|
| Fast energetic loops | 30–45s |
| Standard physics | 60s |
| V2 Pendulum Wave | 90s (wave needs full cycles to show the pattern clearly) |
| Slow-building patterns (harmonograph, spirograph) | 90s |
| Very complex single-shot animations | 90–120s |
| V4 ray casting (infinite loop) | 60s (recorder cuts at any point in the accumulation cycle) |
| V4 Circle Mirror trail ball | 60s (covers ~3 full draw→pause→fade cycles at 280 hits each) |

### How the recorder uses duration

`record_playwright.py` reads `duration_sec` from the JSON per simulation:

```python
rec_dur = sim.get("duration_sec", REC_DURATION)  # fallback to global default
print(f"  [REC] Starting {rec_dur}s (from JSON)...")
await page.click("#btn-record")
await asyncio.sleep(rec_dur)
await page.evaluate("if(window.forceStopRecording) window.forceStopRecording()")
```

So if you change `duration_sec` in the JSON and regenerate, the recorder automatically adjusts — no code changes needed.

---

## 10. record_playwright.py — Automated Recording

This script uses **Playwright** (not Selenium) to open each simulation in a headless Chromium browser and record it.

### Configuration (top of file)

```python
VERSION      = "v3"      # Change to: v1, v2, v3, v4, or v5
REC_DURATION = 30        # Default fallback duration (overridden by JSON duration_sec)
WARMUP_SECS  = 0         # Seconds to let sim run before recording starts
AUDIO_PRE    = 0         # Audio pre-warm seconds (covers Web Audio fade-in)
SERVER_PORT  = 8767      # Local HTTP server port
```

### How to change which version to record

Open `record_playwright.py` and change line 1:

```python
VERSION = "v1"    # records version 1
VERSION = "v4"    # records version 4
```

### What happens when you run it

```
1. Starts local HTTP server on port 8767
2. Loads simulations_manifest.json, reads the chosen version's 15 sims
3. Checks status.v{N}.json — skips already-recorded sims
4. For each unrecorded simulation:
   a. Opens URL: http://localhost:8767/simulations/v1/01_orbital_...html?rotate=true
   b. Waits for #btn-record element to appear
   c. Calls window.startAmbient() to pre-warm audio
   d. Clicks #btn-record to start recording
   e. Waits duration_sec seconds
   f. Calls window.forceStopRecording()
   g. Waits for .webm download to complete (up to 5 minutes)
   h. Saves to exports/v1/01_orbital_slingshot_v1_20260303_142233.webm
   i. Updates status.v1.json with recorded: true
5. Moves to next simulation
```

### Chromium launch flags

The recorder launches Chromium with special flags for performance:

```
--autoplay-policy=no-user-gesture-required   → audio plays without user click
--use-fake-ui-for-media-stream               → allows canvas capture
--enable-gpu-rasterization                   → hardware accelerated canvas
--disable-background-timer-throttling        → prevents frame rate drops
--disable-renderer-backgrounding             → keeps tab active even hidden
```

### Skipping and resuming

The recorder automatically skips already-recorded simulations. To re-record a specific simulation, open `config/status.v1.json` and set `"recorded": false` for that entry, then re-run the script.

### Installation

```bash
pip install playwright
playwright install chromium    # only needed once
```

### Running

```bash
# Record version 1 (change VERSION in the file first)
python record_playwright.py

# Press Ctrl+C at any time to stop after the current simulation finishes
```

---

## 11. uploader_auto.py — YouTube Upload

Uses **Selenium** with a persistent Chrome profile to upload recorded `.webm` files to YouTube.

### How YouTube login is preserved

The script uses a saved Chrome profile folder (`automation_profile/`) which stores your YouTube login cookies. You log in manually once, and every future upload session reuses that login automatically.

### Upload modes

**Direct upload** — publishes immediately:
```python
# Video goes live right away as YouTube Shorts
```

**Scheduled upload** — uses schedule.json:
```python
# Reads next available slot from schedule.json
# Sets YouTube's built-in scheduler to that date/time
```

### What the uploader sets automatically

- Title: from `sim['title']`
- Description: pre-written in `status.vN.json` under `"description"` field (includes hashtags)
- Category: Science & Technology
- Made for kids: No
- Visibility: Scheduled or Public

### Changing which version to upload

```python
VERSION = "v1"    # top of uploader_auto.py
```

### Running

```bash
python uploader_auto.py
```

---

## 12. make_compilation.py — Compilation Builder

Creates a single landscape compilation video from multiple portrait simulation recordings. Used for YouTube's standard (landscape) format rather than Shorts.

### Command line usage

```bash
# Basic usage
python make_compilation.py

# Specify folder and version
python make_compilation.py --folder ./recorded_videos --version v2

# Preview mode (only processes first 3 videos)
python make_compilation.py --preview --max 3

# Skip title cards and outro
python make_compilation.py --no-title --no-outro
```

### Full options

| Flag | Default | Description |
|---|---|---|
| `--folder` | `./recorded_videos` | Folder containing .webm input files |
| `--output` | `./CodeAndGravity_Compilation.mp4` | Output file path |
| `--version` | `v1` | Version label for title card styling |
| `--preview` | off | Quick test with first `--max` files |
| `--max` | unlimited | Limit number of videos to process |
| `--no-title` | off | Skip animated title cards |
| `--no-outro` | off | Skip the outro card |
| `--fps` | `60` | Output frame rate |

### How the pipeline works

```
For each input .webm video:
  1. draw_title_card_png()
     → Pillow draws a 1920×1080 title card PNG
     → Includes: version badge, sim number, title, mood tag

  2. png_to_video()
     → ffmpeg: -loop 1 (still image) + fade in/out = short .mp4

  3. add_silence()
     → ffmpeg: adds anullsrc silent audio track to title card

  4. process_sim()
     → ffmpeg: portrait (1080×1920) → landscape (1920×1080)
     → Layout: [blurred+darkened bg | original portrait video | blurred bg]
     → Audio passthrough from original recording

Final step:
  concat_clips()
  → ffmpeg concat demuxer joins all clips
  → Outputs: CodeAndGravity_Compilation.mp4
```

### Portrait to landscape conversion

The filter chain that converts 9:16 portrait to 16:9 landscape:

```
background: scale(1920,1080) → crop → boxblur(20) → eq(brightness=-0.3)
foreground: scale to fit height (1080px)
overlay: centered on background
```

### Title card design (version-specific colors)

| Version | Background | Accent | Text |
|---|---|---|---|
| v1 | `#F0F7FF` blue-white | `#D62828` red | `#1A1A2E` dark navy |
| v2 | `#FAFAFA` off-white | `#3A86FF` blue | `#0D0D0D` near-black |
| v3 | `#FDF6EC` warm paper | `#CA6702` amber | `#3D2B1F` brown |
| v4 | `#000000` black | `#FF006E` hot pink | `#FFFFFF` white |
| v5 | `#080808` dark | `#39FF14` neon green | `#FFFFFF` white |

### Requirements

```bash
pip install Pillow
# ffmpeg must be installed and on PATH
# Download: https://ffmpeg.org/download.html
```

---

## 13. generate_ideas.py — AI Idea Generator

This script uses AI to automatically generate new simulation ideas and write them into `simulations_manifest.json`.

### Supported AI APIs

```bash
python generate_ideas.py --api openai     # GPT-4o
python generate_ideas.py --api claude     # Claude claude-opus-4-6
python generate_ideas.py --api gemini     # Gemini 1.5 Pro
```

### Usage examples

```bash
# Generate 15 new v4 ideas (default)
python generate_ideas.py

# Generate 5 new ideas for version 5
python generate_ideas.py --count 5 --version v5

# Use Claude API
python generate_ideas.py --api claude --count 10 --version v3
```

### Setting API keys

Either edit `CONFIG` at the top of the file, or set environment variables:

```bash
set OPENAI_API_KEY=sk-...
set ANTHROPIC_API_KEY=sk-ant-...
set GEMINI_API_KEY=AIza...
```

### What it generates

The AI reads the existing JSON entries to understand the style and avoid duplicates, then generates new entries that follow the same schema. It enforces:

- No duplicate simulation titles
- Background colors must be light (high lightness) for v1/v2/v3
- Accent colors must be vivid and saturated
- Physics descriptions must be specific and implementable
- Must include a unique `special_mechanic`

### Color safety rules

The script validates all AI-generated colors using HSL conversion:
- Background `bgColor`: lightness must be > 85%
- Accent colors: saturation must be > 60%, lightness between 40–75%

---

## 14. Status Tracking System

Each version has its own status file: `config/status.v1.json` through `config/status.v5.json`.

### Status file format

```json
{
  "01": {
    "title": "Orbital Slingshot",
    "recorded": true,
    "uploaded": true,
    "file": "01_orbital_slingshot_v1_20260303_142233.webm",
    "export_path": "exports/v1/",
    "date": "2026-03-03",
    "recorded_at": "2026-03-03 14:22:33",
    "uploaded_at": "2026-03-04 09:00:00",
    "description": "Watch a glowing ball trapped inside... #shorts #physics",
    "scheduled": true,
    "scheduled_at": "2026-03-04 09:00"
  }
}
```

### How the recorder updates it

After each successful recording:
```python
data[num].update({
    "recorded":    True,
    "file":        filename,
    "export_path": path,
    "date":        "2026-03-03",
    "recorded_at": "2026-03-03 14:22:33",
})
```

### Re-recording a simulation

To force re-record a specific simulation, manually edit the status file:

```json
"03": {
    "recorded": false,    ← change this to false
    ...
}
```

Then run `record_playwright.py` again — it will only record the ones with `"recorded": false`.

---

## 15. Upload Schedule System

`config/schedule.json` defines the weekly time slots for YouTube uploads.

### Schedule format

```json
{
  "weekly_schedule": {
    "0": { "day": "Monday",    "priority": "medium",  "slots": ["13:00", "19:30", "21:00"] },
    "1": { "day": "Tuesday",   "priority": "high",    "slots": ["11:00", "14:30", "17:00", "21:00"] },
    "2": { "day": "Wednesday", "priority": "highest", "slots": ["12:00", "16:00", "19:30", "21:00"] },
    "3": { "day": "Thursday",  "priority": "high",    "slots": ["12:00", "15:30", "19:00", "20:30"] },
    "4": { "day": "Friday",    "priority": "medium",  "slots": ["11:00", "14:00", "17:00", "20:00"] },
    "5": { "day": "Saturday",  "priority": "low",     "slots": ["10:00", "16:00"] },
    "6": { "day": "Sunday",    "priority": "low",     "slots": ["11:00", "19:00"] }
  }
}
```

### How the uploader picks a slot

```
1. Reads all "scheduled_at" dates from status.json
2. Finds the latest already-scheduled date
3. Starts from that date, advances through days
4. Picks the first slot that:
   a. Is not already used
   b. Is at least 1 hour in the future
5. Assigns that slot to the current video
6. Writes "scheduled": true and "scheduled_at": "2026-03-05 17:00" to status
```

### Optimal upload times (based on YouTube analytics research)

Best days: **Wednesday** and **Thursday**
Best times: **12:00 and 19:00** (local timezone)
The Wednesday 12:00 slot is marked as highest priority.

---

## 16. index.html — Dashboard

A visual web dashboard that shows all 75 simulations organized by version. Open it in any browser to preview any simulation.

### How to open

```bash
cd "Automated Physics"
python -m http.server 8765
# Then open: http://localhost:8765/index.html
```

### What it shows

- Header with total simulation count and build version
- 5 sections (v5 → v4 → v3 → v2 → v1, newest first)
- Each section has a grid of clickable cards
- Click any card → opens that simulation in a new tab with the recording UI

### How it is generated

`generate_all.py` rebuilds `index.html` every time it runs. The card data is injected as JSON arrays directly into the HTML JavaScript:

```javascript
const V1_SIMS = [{"num":"01","title":"Orbital Slingshot","file":"simulations/v1/..."},...];
const V2_SIMS = [...];
// etc.
```

---

## 17. Complete Quick-Start Guide

### Prerequisites

```bash
# Python 3.10 or higher
python --version

# Install Python dependencies
pip install playwright selenium pillow openai anthropic

# Install Playwright's Chromium browser (one time only)
playwright install chromium

# Install ffmpeg (for compilation builder)
# Windows: https://ffmpeg.org/download.html → add to PATH
# Mac:     brew install ffmpeg
# Linux:   sudo apt install ffmpeg
```

### Step 1 — Preview simulations

```bash
cd "Automated Physics"
python -m http.server 8765
# Open http://localhost:8765/index.html
```

### Step 2 — (Optional) Generate new ideas

```bash
# Set your API key first
set ANTHROPIC_API_KEY=sk-ant-...

# Generate 15 new v4 ideas
python generate_ideas.py --api claude --version v4

# Then rebuild HTML files
python generate_all.py
```

### Step 3 — Record simulations

```bash
# Edit record_playwright.py, set VERSION = "v1" (or v2/v3/v4/v5)
python record_playwright.py

# Videos save to: exports/v1/
# Status saved to: config/status.v1.json
```

### Step 4 — (Optional) Build a compilation

```bash
# Copy your .webm files into ./recorded_videos/
python make_compilation.py --version v1

# Output: ./CodeAndGravity_Compilation.mp4
```

### Step 5 — Upload to YouTube

```bash
# Edit uploader_auto.py, set VERSION = "v1"
# First run: Chrome will open for YouTube login — log in manually
python uploader_auto.py

# Subsequent runs: uses saved login profile automatically
```

---

## 18. Common Errors & Fixes

### `bg.js` or `hud.js` not found (404)

**Cause:** These files are referenced in HTML but were missing.
**Fix:** Already fixed — stub files exist at `simulations/bg.js` and `simulations/hud.js`.

### v2 files not found during recording

**Cause:** Manifest said file paths like `simulations/v2/01_chain...` but actual files were `simulations/v2/16_chain...`
**Fix:** Already fixed — all v2 manifest paths corrected to use global numbering (16–30).

### Recording stops too early / too late

**Cause:** Hardcoded `REC_DURATION = 30` in `record_playwright.py`
**Fix:** Already fixed — recorder now reads `duration_sec` from the JSON per simulation.

### Black screen for entire recording

**Cause:** Web Audio context not started before recording began.
**Fix:** The recorder calls `window.startAmbient()` before clicking record.

### `aevalsrc` crash with ffmpeg 8.x

**Cause:** ffmpeg 8.x removed the `r=` option from `aevalsrc`.
**Fix:** `make_compilation.py` uses `anullsrc=channel_layout=stereo:sample_rate=44100` instead.

### Non-monotonic DTS warnings during compilation concat

**Cause:** Audio timestamp mismatch between clips from different sources.
**Status:** These are warnings only, not errors. Output video plays correctly. No fix needed for normal use.

### Canvas records at 4× resolution (too large, too slow)

**Cause:** `devicePixelRatio = 2` on Retina displays doubles the canvas size.
**Fix:** Playwright init script forces `devicePixelRatio = 1`:
```javascript
Object.defineProperty(window, 'devicePixelRatio', { get: () => 1 });
```

### DeprecationWarning from re.sub

**Cause:** Old call `re.sub(pattern, repl, s, re.IGNORECASE)` — positional flags argument deprecated.
**Fix:** Changed to `re.sub(pattern, repl, s, flags=re.IGNORECASE)`.

---

## 19. Future Roadmap

### Planned improvements

- **FFmpeg post-processing** — convert `.webm` → `.mp4`, add audio normalization, color correction
- **Thumbnail auto-generator** — extract best frame from each video, add title overlay
- **Multi-platform upload** — TikTok, Instagram Reels, X (Twitter) in addition to YouTube
- **Analytics integration** — pull YouTube Analytics API → auto-adjust upload schedule based on performance
- **WebGPU simulations** — upgrade from Canvas 2D to WebGPU for particle-heavy simulations
- **Headless server recording** — move to full server-side CI/CD pipeline (GitHub Actions)
- **Parallel recording** — record multiple simulations simultaneously in separate browser contexts
- **Auto-caption generation** — generate subtitles from simulation event timestamps
- **Version 6 concept** — 3D perspective simulations using Three.js

### Content backlog ideas

- Reaction-diffusion patterns (Turing patterns)
- Voronoi diagram growth
- N-body gravitational simulation
- Cellular automata (Rule 110, Langton's Ant)
- Fourier transform visualization
- Complex number iteration (Mandelbrot zoom)
- Verlet integration cloth physics
- Fluid dynamics with vorticity

---

## 20. Demo Simulation Review — Session Changelog

This section records every change made to the 5 demo simulation files during the review and feedback session. Use this as the reference when writing new simulations or updating templates.

---

### V1 — Galton Board (`sim_v1_galton_board.html`) ✅ Updated

**Problem:** Balls were escaping outside the visible border of the canvas.

**Changes made:**

`Play area system` — Introduced `PX`, `PY`, `PW`, `PH` constants defining a strict inner play area aligned to the visual border. All physics bodies (walls, pegs, bins) use these offsets instead of raw canvas coordinates.

`Hard physics walls` — Added 4 invisible static Matter.js rectangle bodies (`wallT = 80px` thick) aligned exactly to play area edges. Thickness prevents fast balls from tunnelling through in a single physics step.

`Border as masking panels` — The border is now drawn as 4 solid filled rectangles covering each canvas edge (top, bottom, left, right panels). Even if a ball clips the edge visually, the panel covers it. The previous `strokeRect` approach had gaps.

`Ball draw clip region` — All balls are drawn inside `ctx.save() / ctx.clip()` clipped to `(PX, PY, PW, PH)`. Balls can never visually cross the border even for a single frame.

`Peg safety check` — Pegs are only added if `px` is strictly within `PX + margin` to `PX + PW − margin`, preventing pegs from spawning at wall boundaries.

`Spawn point` — Balls now spawn at `y = PY + 80` (just below the top border inside the play area) instead of the hardcoded `y = 120`.

**Template update required in `generate_all.py` v1:**
- Add PX/PY/PW/PH play-area constants
- Draw border as 4 filled panels, not `strokeRect`
- Clip ball draw with `ctx.save / clip / restore`
- Reference PX/PY for all physics wall body positions

---

### V2 — Pendulum Wave (`sim_v2_pendulum_wave.html`) ✅ Updated

**Problem:** Pendulums were swinging ~28× faster than real life — unnatural and unwatchable.

**Root cause:** `omega` was calculated with an arbitrary `g = 9.81 * 800` scaling factor.

**Changes made:**

`Real physics constants` — `G_REAL = 9.81` m/s², `PX_PER_M = 200` (200 canvas pixels = 1 real metre). Pendulum lengths range 0.9m to 2.4m. `omega = Math.sqrt(G_REAL / lenM)`.

`Analytic solution` — Previous code used `+=` velocity accumulation which drifted over time. New code: `theta = MAX_ANGLE × introScale × cos(omega × physTime + phase)`. `physTime` accumulates in real seconds (`dt = dtMs / 1000`). Pendulums never drift, speed up, or slow down.

`Phase stagger` — `phase = i × (π × 2 / NUM_PENDS) × 0.5` so the wave pattern is visible from frame one, not after a full cycle.

`Max swing angle` — `MAX_ANGLE = 0.48` radians (~27.5°), clearly visible without significantly breaking the small-angle approximation.

`GSAP intro` — Each bob animates in with `back.out(1.5)` easing, `delay: i × 0.08s`. `introScale` is multiplied into both theta amplitude and len simultaneously.

**Manifest update:**
```json
{ "duration_sec": 90 }
```

---

### V3 — Boids Flock (`sim_v3_boids_flock.html`) ✅ Approved — No Changes

No modifications were needed. The simulation was reviewed and approved exactly as-is.

---

### V4 — Circle Mirror (`sim_v4_circle_ray.html`) ✅ Updated — Full Redesign (3 iterations)

**Iteration history:**
- **Iteration 1:** Pre-drawn static rays from a source point. Problem: ball only bounced in one direction, lines too thin.
- **Iteration 2:** Live bouncing ball with chord trails. Problem: still single-axis bounce, colors not smooth enough.
- **Iteration 3 (final):** Trail-following ball — the trail literally follows the ball in real time and always matches its color exactly.

**Final changes made:**

`Trail system` — `trailPoints[]` stores every `{x, y, hue}` position each frame. Max `MAX_TRAIL = 4000`. `drawNewTrailSegments()` draws only NEW segments since last frame (incremental). Trail drawn onto a persistent off-screen `layer` canvas composited each frame.

`Smooth continuous color` — `hue += 0.8` every frame (not on bounce). Color changes seamlessly as the ball moves. On bounce, hue continues from exactly where it was — no jump.

`3-pass glow trail` — Each segment drawn 3 times:
```
Pass 1: lineWidth 9,   shadowBlur 22, globalAlpha 0.35  (wide outer glow)
Pass 2: lineWidth 4.5, shadowBlur 10, globalAlpha 0.75  (medium glow)
Pass 3: lineWidth 1.8, shadowBlur 0,  globalAlpha 1.0   (bright solid core)
```

`3-layer ball rendering` — Layer 1: radial gradient aura (radius × 4). Layer 2: coloured body with `shadowBlur: 32`. Layer 3: white hot core (radius × 0.42). Plus 4 ghost dots trailing in the velocity direction.

`Multi-direction bouncing fix` — Ball starts at a random position inside circle (not the centre). Starting angle: `while (|sin(angle)| < 0.18 || |cos(angle)| < 0.18)`. After every bounce, velocity re-normalised to `BALL_SPEED` to prevent floating-point drift causing single-axis locking. Ball pushed to `CX + nx × (R − BALL_R − 3)` after reflection.

`Strict containment` — Trail layer composited with `ctx.arc()` clip path — trail never renders outside the circle. `FRAME_R = 460px`, matching V5.

`Cycle state machine`:
```
'draw'  → ball moves, trail accumulates until MAX_HITS = 280
'pause' → ball stops, pattern stays visible for 3 seconds
'fade'  → overlay fades to black over ~1.2s
          → layer canvas cleared, ball re-initialised with new random angle
          → state returns to 'draw'
```

`HUD` — HITS counter color matches current hue live. Progress bar uses a moving gradient matching hue range. V4 version badge color matches current hue.

**Manifest updates:**
```json
{
  "end_behavior": "loop",
  "duration_sec": 60,
  "hud_label": "HITS",
  "max_rays": 280,
  "source_count": 1,
  "special_mechanic": "Ball bounces inside circle leaving thick neon trail that changes color every frame as a smooth HSL gradient. After 280 bounces, pattern pauses 3s then resets."
}
```

---

### V5 — Spirograph (`sim_v5_spirograph.html`) ✅ Updated

**Problem:** Curves were rendering outside the screen edges — the spirograph overflowed the visible canvas area.

**Changes made:**

`FRAME_R container` — `FRAME_R = 460`, `FRAME_CX = W/2`, `FRAME_CY = H/2 + 60` (shifted down 60px for HUD clearance).

`Mathematically constrained curves` — All 6 curves recalculated so max reach ≤ `FRAME_R`:

| # | Type | R | r | d | Max reach |
|---|---|---|---|---|---|
| 1 | hypotrochoid | 300 | 113 | 150 | 337px ✓ |
| 2 | epitrochoid | 200 | 60 | 90 | 350px ✓ |
| 3 | hypotrochoid | 260 | 80 | 200 | 380px ✓ |
| 4 | hypotrochoid | 350 | 150 | 110 | 310px ✓ |
| 5 | epitrochoid | 160 | 40 | 70 | 270px ✓ |
| 6 | hypotrochoid | 220 | 88 | 130 | 262px ✓ |

`Runtime clamp check` — Before drawing each segment, both endpoints checked: skip if `√((x−CX)²+(y−CY)²) > FRAME_R`.

`Canvas clip region`:
```javascript
ctx.save();
ctx.beginPath();
ctx.arc(FRAME_CX, FRAME_CY, FRAME_R, 0, Math.PI * 2);
ctx.clip();
ctx.drawImage(layer, 0, 0);
ctx.restore();
```

`Slow layer fade` — Layer fades at `rgba(0,0,0,0.003)` per frame to prevent curves saturating to solid white.

`Decorative frame ring` — `rgba(255,255,255,0.3)` circle at `FRAME_R + 8`. 72 tick marks: every 6th is a major coloured tick, the rest are minor white ticks. Centre dot at `(FRAME_CX, FRAME_CY)`.

**Manifest updates:**
```json
{
  "duration_sec": 90,
  "special_mechanic": "6 layered hypotrochoid/epitrochoid curves, all mathematically guaranteed to stay inside FRAME_R=460. Persistent glow trail with 3-pass shadowBlur rendering."
}
```

---

## Summary Table

| Version | Count | Theme | Engine | Duration |
|---|---|---|---|---|
| v1 | 15 | Retro Pixel Art | Matter.js | 60–90s |
| v2 | 15 | Clean Modern Minimal | Matter.js | 60–90s |
| v3 | 15 | Paper Sketch | Matter.js / Math | 60–90s |
| v4 | 15 | Ray Geometry Dark | Pure Math | 60s |
| v5 | 15 | Neon Wire Dark | Math / Spring | 60–90s |
| **Total** | **75** | | | |

---

*CodeAndGravity — Automated Physics Pipeline*
*Built with: HTML Canvas · Web Audio API · Matter.js · Playwright · Selenium · Python · ffmpeg · Pillow*