---
description: # ⚛️ Physics Simulation Template System ## Master Reference — How to Generate 100+ Simulations from 9 Templates
---

# ⚛️ Physics Simulation Template System
## Master Reference — How to Generate 100+ Simulations from 9 Templates

---

## THE CORE IDEA

Instead of asking an AI to "write a physics simulation from scratch", you now
**tell it which template to use and what to change in the CONFIG block**.

Every simulation is just a CONFIG object change. The physics engine underneath
is already written, tested, and correct.

---

## THE 9 TEMPLATES

| File | What it simulates | Works for |
|------|-------------------|-----------|
| `T01_gravity_well.html` | Gravity sources pulling particles | Orbital, Black Hole, Slingshot, Magnetic |
| `T02_peg_board.html` | Balls falling through peg arrays into bins | Galton, Plinko, Pachinko, Marble maze |
| `T03_pendulum.html` | Pendulum physics (analytic + Lagrangian RK4) | Single, Double, Triple, Wave, Cradle |
| `T04_particle_container.html` | Particles in shaped containers with forces | Sand, Fluid, Lava lamp, Tornado, Gyro |
| `T05_chain_rope_cloth.html` | Verlet soft body (chain/rope/cloth) | Chain, Bridge, Curtain, Cloth, Bead |
| `T06_stacking_destruction.html` | Rigid bodies with angular physics | Tower, Dominos, Pyramid, Avalanche |
| `T07_mathematical_tracer.html` | Mathematical curve drawing | Spirograph, Lissajous, Lorenz, Fourier |
| `T08_ray_reflection.html` | Ball bouncing inside geometric shapes | ALL v4 sims, Spinning hexagon, Circle |
| `T09_agent_simulation.html` | Agent/emergent behavior systems | Boids, Conway's Life, Sorting race |

---

## HOW TO GENERATE A NEW SIMULATION

### Step 1 — Pick the right template

Ask yourself: "What is the CORE physics of this simulation?"

- Particles orbiting or being pulled toward something? → **T01**
- Balls falling through obstacles into bins? → **T02**
- Swinging things on strings/rods? → **T03**
- Many small particles bouncing around in a container? → **T04**
- Things connected by stretchy strings/ropes/cloth? → **T05**
- Boxes or bricks falling and colliding? → **T06**
- Drawing a mathematical curve over time? → **T07**
- A ball bouncing inside a shape leaving a trail? → **T08**
- Many agents following rules (birds, cells, algorithms)? → **T09**

### Step 2 — Copy the template file

Copy the template HTML file. **DO NOT modify the ENGINE section.**
Only modify the `CONFIG` object at the top.

### Step 3 — Change only the CONFIG

Every parameter in CONFIG has a comment explaining what it does.
Change the values. The engine handles everything else.

---

## EXAMPLE: 10 SIMULATIONS FROM TEMPLATE T01 (GRAVITY WELL)

All of these are just CONFIG changes — zero engine code changes:

```javascript
// SIM A: Orbital Slingshot (original)
const CONFIG = {
  title: "Orbital Slingshot",
  sources: [{ x:540, y:960, mass:8000, radius:55, color:"#FFD700" }],
  particle_count: 18, spawn_mode: "edges",
  G: 0.5, min_orbit_v: 2.5, max_orbit_v: 4.5
};

// SIM B: Binary Star System
const CONFIG = {
  title: "Binary Stars",
  sources: [
    { x:380, y:960, mass:5000, radius:40, color:"#FF6B35" },
    { x:700, y:960, mass:5000, radius:40, color:"#4ECDC4" }
  ],
  particle_count: 25, spawn_mode: "ring", spawn_ring_r: 500,
  G: 0.3, min_orbit_v: 2.0, max_orbit_v: 5.0
};

// SIM C: Black Hole (strong pull, particles spiral in)
const CONFIG = {
  title: "Black Hole",
  sources: [{ x:540, y:960, mass:25000, radius:35, color:"#9B59B6" }],
  particle_count: 40, spawn_mode: "ring", spawn_ring_r: 450,
  G: 0.8, absorb_radius: 45, min_orbit_v: 3.5, max_orbit_v: 4.2,
  max_trail: 150
};

// SIM D: Solar System (5 planets, stable orbits)
const CONFIG = {
  title: "Solar System",
  sources: [{ x:540, y:960, mass:50000, radius:70, color:"#FFD700" }],
  particle_count: 5, spawn_mode: "ring", spawn_ring_r: 200,
  G: 0.4, min_orbit_v: 4.0, max_orbit_v: 4.0,
  velocity_scale: 1.0, respawn_on_absorb: false
};
// (Then set each planet to different spawn_ring_r by spawning manually)

// SIM E: Comet Storm (fast moving, highly elliptical orbits)
const CONFIG = {
  title: "Comet Storm",
  sources: [{ x:540, y:960, mass:12000, radius:60, color:"#FF8C00" }],
  particle_count: 30, spawn_mode: "edges",
  G: 0.6, min_orbit_v: 1.0, max_orbit_v: 8.0,
  max_trail: 200, velocity_scale: 0.7
};

// SIM F: Magnetic Attraction (no gravity, custom force)
// → Change gravity_y: 0, and in forces add a repulsion ring
const CONFIG = {
  title: "Magnetic Fields",
  gravity_y: 0,
  sources: [
    { x:270, y:700, mass:3000, radius:25, color:"#FF4444" },
    { x:810, y:700, mass:3000, radius:25, color:"#4444FF" },
    { x:540, y:1200, mass:3000, radius:25, color:"#44FF44" }
  ],
  particle_count: 30, spawn_mode: "random",
  G: 0.15, min_orbit_v: 1.5, max_orbit_v: 3.0
};
```

---

## EXAMPLE: 8 SIMULATIONS FROM T03 (PENDULUM)

```javascript
// Single pendulum
{ mode:"single", single_len:600, single_angle:0.7 }

// Pendulum Wave (15 pendulums different lengths)
{ mode:"wave", wave_count:15, wave_len_min:420, wave_len_max:900 }

// Double Pendulum Chaos (3 side by side)
{ mode:"double", multi_count:3, multi_offset:0.01 }

// Triple Pendulum
{ mode:"triple", multi_count:1, arm1_len:300, arm2_len:250, arm3_len:200 }

// Slow pendulum array (6 different frequencies)
{ mode:"array", array_count:6, single_len:500, wave_angle:0.6 }

// Heavy double pendulum (larger masses = slower, more dramatic)
{ mode:"double", arm1_mass:60, arm2_mass:10, multi_count:2 }

// Pendulum with no damping (eternal swing)
{ mode:"wave", damping:1.0, wave_count:20 }

// Bead curtain setup
{ mode:"array", array_count:12, wave_spread:800, curtain_bead_r:8, bob_radius:8 }
```

---

## EXAMPLE: 6 SIMULATIONS FROM T04 (PARTICLE CONTAINER)

```javascript
// Sand hourglass
{ container:"hourglass", count:120, gravity_y:0.55, special:"hourglass_flip" }

// Lava lamp (buoyancy force)
{ container:"rect", count:60, gravity_y:0.0,
  forces:[{type:"buoyancy", strength:0.08}], color_mode:"gradient" }

// Tornado (vortex force)
{ container:"circle", count:80, gravity_y:0,
  forces:[{type:"vortex", cx:540, cy:960, strength:0.18}] }

// Bouncing ball pit (high gravity, high restitution)
{ container:"rect", count:40, gravity_y:1.2, restitution:0.85 }

// Sand pour with funnel
{ container:"funnel", count:200, gravity_y:0.6, spawn_mode:"top" }

// Zero-G bubble chamber
{ container:"circle", count:100, gravity_y:0, restitution:0.95,
  forces:[{type:"wind", amplitude:0.2, frequency:0.3}] }
```

---

## EXAMPLE: 15 SIMULATIONS FROM T08 (RAY REFLECTION)

Just change `shape` — the whole simulation changes:

```javascript
{ shape:"circle" }    → Circle Mirror (v4-02)
{ shape:"triangle" }  → Triangle Reflect (v4-03)
{ shape:"square" }    → Square Ping (v4-04)
{ shape:"ellipse" }   → Ellipse Trace (v4-05)
{ shape:"hexagon" }   → Hexagon Rays (v4-06)
{ shape:"pentagon" }  → Pentagon Refract (v4-07)
{ shape:"diamond" }   → Diamond Trace (v4-08)
{ shape:"star5" }     → Star Rays (v4-09)
{ shape:"semicircle" }→ Dome Reflect (v4-10)
{ shape:"arch" }      → Arch Bounce (v4-11)
{ shape:"octagon" }   → Octagon Angles (v4-12)

// Spinning shapes (T08 + T03 combination idea)
{ shape:"hexagon", spin_speed: 0.5 }   → Spinning Hexagon
{ shape:"triangle", spin_speed: 0.8 }  → Spinning Triangle
{ shape:"square", spin_speed: 0.3 }    → Spinning Square

// Multiple balls
{ shape:"circle", ball_count:3, ball_hue_offset:120 }  → Triple Bounce
```

---

## PARAMETER TUNING GUIDE

### When physics feels wrong:

| Problem | Fix |
|---------|-----|
| Gravity too fast/slow | Change `gravity_y` (default earth feel = 0.5–0.8) |
| Balls phase through walls | Reduce `ball_speed` or increase `ball_radius` |
| Orbits unstable | Reduce `G` — try halving it |
| Pendulum too fast | Reduce `PX_PER_M` (T03 only) |
| Particles overlap too much | Increase collision resolution iterations |
| Chain too floppy | Increase `chain_stiffness` |
| Chain too stiff/jittery | Decrease `chain_stiffness` |
| Trail too long | Decrease `max_trail` |
| Colors too dim | Increase `alpha` values in `glow_passes` |

### Gravity reference values (T04):

| Scenario | gravity_y |
|----------|-----------|
| Space (zero G) | 0 |
| Moon | 0.25 |
| Earth (normal) | 0.5–0.8 |
| Heavy/dramatic | 1.2–2.0 |
| Sand (slow, dramatic) | 0.4 |

### Speed reference values:

| Template | Parameter | Normal range |
|----------|-----------|-------------|
| T01 | particle velocity | 2–6 px/frame |
| T02 | gravity | 0.8–1.8 |
| T03 | depends on G and PX_PER_M | fixed — don't change |
| T04 | gravity_y | 0–1.2 |
| T08 | ball_speed | 4–9 px/frame |

---

## HOW TO WRITE THE PROMPT TO AN AI

When you want a new simulation, write:

```
Use template T04_particle_container.html.
Change the CONFIG to:
- title: "Volcano Eruption"
- container: "funnel" (pointing downward — invert gravity)  
- gravity_y: -0.8 (particles fly upward)
- count: 150
- color1: "#FF4500" color2: "#FF8C00" color3: "#FFD700"
- spawn_mode: "center"
- forces: [{ type: "wind", amplitude: 0.5, frequency: 0.8 }]

Do NOT change anything below the CONFIG block.
```

The AI only needs to change CONFIG values. It cannot break the physics.

---

## FULL SIMULATION MAPPING

Every existing simulation in your project maps to a template:

| Simulation | Template | Key CONFIG changes |
|------------|----------|--------------------|
| Orbital Slingshot | T01 | sources mass=8000, G=0.5 |
| Galton Board | T02 | peg_style=triangle, bin_count=13 |
| Newton's Cradle | T03 | mode=cradle, cradle_count=5 |
| Double Pendulum | T03 | mode=double, multi_count=3 |
| Ball Multiplier | T04 | container=rect, special=split_spawn |
| Marble Race | T02 | peg_style=random, bin_count=8 |
| Gyro Spinner | T04 | forces=[vortex], container=circle |
| Spinning Hexagon | T08 | shape=hexagon, spin_speed=0.8 |
| Sand Hourglass | T04 | container=hourglass, special=hourglass_flip |
| Polygon Collisions | T06 | structure=scatter, shape=polygon |
| Plinko Board | T02 | peg_style=staggered, bin_count=9 |
| Spring Galaxy | T05 | mode=chain + custom anchor |
| Stacked Tower | T06 | structure=tower, rows=15 |
| Cloth Drop | T05 | mode=cloth, disruptor.enabled=true |
| Bouncing Ball Song | T08 | shape=square + horizontal platforms |
| Chain Wrecking Ball | T05 | mode=rope, disruptor=wall |
| Pendulum Wave | T03 | mode=wave, wave_count=15 |
| Harmonograph | T07 | curve=harmonograph |
| Fluid Balls | T04 | forces=[buoyancy], container=rect |
| Xylophone Drop | T02 | peg_style=staggered, bin_count=8 |
| Triple Pendulum | T03 | mode=triple |
| Spiral Cascade | T02 | peg_style=grid (angled ramps) |
| Black Hole | T01 | sources mass=25000, G=0.8 |
| Boids Flock | T09 | sim_type=boids |
| Sand Pour | T04 | container=funnel |
| Lissajous Tracer | T07 | curve=lissajous |
| Sorting Race | T09 | sim_type=sort |
| Fluid Sim | T04 | forces=[buoyancy, vortex] custom |
| Tornado Balls | T04 | forces=[vortex], gravity_y=0 |
| ALL v4 shapes | T08 | shape=circle/triangle/square/etc |
| Spirograph | T07 | curve=spirograph |
| Lorenz Attractor | T07 | curve=lorenz |
| Fourier Circles | T07 | curve=fourier |
| Conway's Life | T09 | sim_type=life |

---

## ADDING A COMPLETELY NEW SIMULATION

If your idea doesn't fit any template, extend the nearest one:

1. Pick the closest template
2. Add new parameters to CONFIG
3. Add a new handler in the ENGINE section labeled clearly:
   `// ---- CUSTOM EXTENSION ----`
4. Document what you added at the top of the file

This keeps the base templates clean while allowing growth.
