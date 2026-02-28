████████████████████████████████████████████████████████████████████
  CODEANDGRAVITY — 4 VERSION STYLE GUIDE
  Each version = 15 videos with ONE consistent visual identity.
  Style changes completely every 15 videos.
████████████████████████████████████████████████████████████████████

════════════════════════════════════════════════════════════════════
  VERSION MAP
════════════════════════════════════════════════════════════════════

  v1  (videos 01–15) → RETRO PIXEL ART
  v2  (videos 16–30) → CLEAN MODERN MINIMAL
  v3  (videos 31–45) → SOFT PAPER SKETCH
  v4  (videos 46–60) → BOLD COMIC POP

  Every version keeps the same:
    ✅ Canvas size W=1080 H=1920
    ✅ Matter.js physics
    ✅ ambient.js audio
    ✅ DPR setup
    ✅ HUD title at y=120
    ✅ Recording studio

  Every version changes:
    🎨 Background colors
    🎨 Shape drawing style
    🎨 Shadow/outline style
    🎨 Typography style
    🎨 Pattern types
    🎨 Accent color palette
    🎨 Overall feeling and mood

════════════════════════════════════════════════════════════════════
  V1 — RETRO PIXEL ART  (videos 01–15)
════════════════════════════════════════════════════════════════════

IDENTITY:
  Feels like: a Game Boy game or 8-bit arcade
  Keyword   : chunky, hard-edged, pixelated, nostalgic

BACKGROUNDS:
  Always light pastel near-white:
    #F4F4EC  #FFF8F0  #F0F7FF  #F5FFF5  #FFFBF0
    #FFF0F5  #F0FFFC  #FAF0FF  #FFF5F0  #F0F4FF
    #FFFFF0  #F5F0FF  #F0FFF4  #FFF0E8  #F0FAFF

STROKE COLOR: #1A1A2E  (near-black, consistent)
STROKE WIDTH: 5px on all shapes
SHADOW STYLE: Hard offset +8px right, +8px down in strokeColor
              NO blur, NO soft shadow, NO glow

SHAPE DRAWING:
  function drawFlatRect(x, y, w, h, col) {
      ctx.fillStyle = strokeColor;
      ctx.fillRect(x+8, y+8, w, h);     // hard shadow
      ctx.fillStyle = col;
      ctx.fillRect(x, y, w, h);         // fill
      ctx.strokeStyle = strokeColor;
      ctx.lineWidth = 5;
      ctx.strokeRect(x, y, w, h);       // border
  }
  function drawFlatCircle(x, y, r, col) {
      ctx.fillStyle = strokeColor;
      ctx.beginPath(); ctx.arc(x+8, y+8, r, 0, Math.PI*2); ctx.fill();
      ctx.fillStyle = col;
      ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI*2); ctx.fill();
      ctx.strokeStyle = strokeColor;
      ctx.lineWidth = 5;
      ctx.stroke();
  }

TYPOGRAPHY (HUD title):
  Font      : "900 72px 'Courier New', Courier, monospace"
  Style     : 4-layer retro text
              Layer 1: hard shadow +8+8 in strokeColor
              Layer 2: strokeText outline strokeColor lineWidth 14
              Layer 3: fillText in color1
              Layer 4: inner highlight in bgColor offset -4-4
  Position  : textY = 120

BORDER:
  ctx.strokeStyle = strokeColor;
  ctx.lineWidth   = 20;
  ctx.strokeRect(10, 10, W-20, H-20);

PATTERNS (low opacity 0.04–0.08, fixed positions, no random):
  Use patterns A through O (see master prompt Section 4)
  Each sim in v1 gets a different pattern letter

ACCENT COLORS:
  Bright saturated — Sets A through I (see master prompt)

ANIMATION FEEL:
  Snappy, instant hits, hard stops
  Use anime.js easeInOutSine for pendulums
  Use GSAP back.out for rebuild/reset sequences

════════════════════════════════════════════════════════════════════
  V2 — CLEAN MODERN MINIMAL  (videos 16–30)
════════════════════════════════════════════════════════════════════

IDENTITY:
  Feels like: a premium iOS app or Swiss design poster
  Keyword   : clean, spacious, elegant, geometric, precise

BACKGROUNDS:
  Pure white or very faint tinted white only:
    #FFFFFF  #FAFAFA  #F8F8F8  #F7F9FC  #F5F5F5
    #FDFCFB  #F9FAFB  #F6F8FA  #FBFBFB  #F8FAFB
    #FCFCFC  #F7F8FA  #FAFBFC  #F8F9FA  #F9F9F9

STROKE COLOR: #0D0D0D  (true near-black)
STROKE WIDTH: 2px on shapes (thinner than v1)
SHADOW STYLE: Very subtle — offset +4px right, +4px down
              at 15% opacity (rgba(0,0,0,0.15))
              NO hard color shadow

SHAPE DRAWING:
  function drawFlatRect(x, y, w, h, col) {
      // Soft shadow
      ctx.fillStyle = 'rgba(0,0,0,0.10)';
      ctx.fillRect(x+4, y+4, w, h);
      // Clean fill
      ctx.fillStyle = col;
      ctx.fillRect(x, y, w, h);
      // Thin precise border
      ctx.strokeStyle = '#0D0D0D';
      ctx.lineWidth = 2;
      ctx.strokeRect(x, y, w, h);
  }
  function drawFlatCircle(x, y, r, col) {
      // Soft shadow
      ctx.fillStyle = 'rgba(0,0,0,0.10)';
      ctx.beginPath(); ctx.arc(x+4, y+4, r, 0, Math.PI*2); ctx.fill();
      // Clean fill
      ctx.fillStyle = col;
      ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI*2); ctx.fill();
      // Thin border
      ctx.strokeStyle = '#0D0D0D';
      ctx.lineWidth = 2;
      ctx.stroke();
  }

TYPOGRAPHY (HUD title):
  Font      : "300 56px 'Helvetica Neue', Helvetica, Arial, sans-serif"
              (light weight — opposite of v1's heavy)
  Style     : 2-layer clean text
              Layer 1: fillText in #0D0D0D (full opacity)
              Layer 2: fillText in color1 offset -1 -1 (subtle color)
  Letter spacing: ctx.letterSpacing = '0.12em'
  Text case : Title Case (not all caps)
  Position  : textY = 100

BORDER:
  ctx.strokeStyle = 'rgba(0,0,0,0.08)';
  ctx.lineWidth   = 1;
  ctx.strokeRect(30, 30, W-60, H-60);
  // Very subtle thin border — almost invisible

PATTERNS:
  Only use these 5 clean patterns for v2:
    B — Dot grid      (dots every 60px, radius 2, opacity 0.04)
    E — Horizontal lines (spacing 80px, opacity 0.04)
    F — Vertical lines   (spacing 80px, opacity 0.04)
    A — Square grid      (spacing 100px, opacity 0.03)
    O — Scattered dots   (200 dots, radius 1-2px, opacity 0.04)
  Pattern lines are thinner (lineWidth 1) and more spread out

ACCENT COLORS:
  Muted but precise — not as saturated as v1, more refined:
    Set V2-A: #E63946  #2A9D8F  #E9C46A   (classic triad)
    Set V2-B: #264653  #2A9D8F  #E9C46A   (teal family)
    Set V2-C: #E76F51  #457B9D  #E9C46A   (warm/cool)
    Set V2-D: #6D6875  #E63946  #F4A261   (plum + energy)
    Set V2-E: #1D3557  #457B9D  #E63946   (navy family)
    Set V2-F: #2D6A4F  #52B788  #F9C74F   (green family)
    Set V2-G: #9E2A2B  #335C67  #E09F3E   (earthy)
    Set V2-H: #3A0CA3  #4361EE  #F72585   (purple/blue)
    Set V2-I: #006466  #065A60  #F4D35E   (deep teal)

ANIMATION FEEL:
  Smooth, flowing, ease curves
  Use GSAP power2.inOut for all movements
  Slower transitions (duration 0.6-1.2s)
  Objects glide rather than snap

════════════════════════════════════════════════════════════════════
  V3 — SOFT PAPER SKETCH  (videos 31–45)
════════════════════════════════════════════════════════════════════

IDENTITY:
  Feels like: hand-drawn on graph paper or a sketchbook
  Keyword   : organic, warm, hand-crafted, textured, friendly

BACKGROUNDS:
  Warm cream / paper tones only:
    #FDF6EC  #FBF3E3  #FAF0DA  #F9EED5  #F8ECC8
    #FFF9F0  #FEF5E4  #FDF2DA  #FCF0D0  #FBEEC5
    #FFF8EE  #FEF6E8  #FDF4E0  #FCF1D6  #FBEFCC

STROKE COLOR: #3D2B1F  (warm dark brown — not pure black)
STROKE WIDTH: 3px — slightly uneven feel
SHADOW STYLE: Warm brown shadow offset +6px right +4px down
              fillStyle = 'rgba(61,43,31,0.20)'

SHAPE DRAWING:
  function drawFlatRect(x, y, w, h, col) {
      // Warm shadow
      ctx.fillStyle = 'rgba(61,43,31,0.18)';
      ctx.fillRect(x+6, y+4, w, h);
      // Paper fill
      ctx.fillStyle = col;
      ctx.fillRect(x, y, w, h);
      // Sketchy border (slightly wobbly via rounded path)
      ctx.strokeStyle = '#3D2B1F';
      ctx.lineWidth   = 3;
      ctx.lineJoin    = 'round';
      ctx.lineCap     = 'round';
      ctx.strokeRect(x, y, w, h);
  }
  function drawFlatCircle(x, y, r, col) {
      // Warm shadow
      ctx.fillStyle = 'rgba(61,43,31,0.18)';
      ctx.beginPath(); ctx.arc(x+6, y+4, r, 0, Math.PI*2); ctx.fill();
      // Fill
      ctx.fillStyle = col;
      ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI*2); ctx.fill();
      // Sketchy border
      ctx.strokeStyle = '#3D2B1F';
      ctx.lineWidth   = 3;
      ctx.lineJoin    = 'round';
      ctx.stroke();
  }

  // v3 EXTRA: add texture dots on shapes to feel hand-drawn
  function addSketchTexture(x, y, w, h) {
      ctx.fillStyle = 'rgba(61,43,31,0.04)';
      // Fixed texture dots (pre-calculated, not random each frame)
      const dots = [[0.2,0.3],[0.5,0.6],[0.8,0.2],[0.3,0.7],[0.7,0.4]];
      dots.forEach(([dx, dy]) => {
          ctx.beginPath();
          ctx.arc(x + dx*w, y + dy*h, 2, 0, Math.PI*2);
          ctx.fill();
      });
  }

TYPOGRAPHY (HUD title):
  Font      : "700 64px 'Georgia', 'Times New Roman', serif"
              (serif font — handwritten feel)
  Style     : 2-layer warm text
              Layer 1: fillText in #3D2B1F offset +4+3 (warm shadow)
              Layer 2: fillText in color1
  Text case : Title Case
  Position  : textY = 115
  Add a hand-drawn underline:
              ctx.strokeStyle = color2;
              ctx.lineWidth   = 4;
              ctx.lineCap     = 'round';
              ctx.beginPath();
              ctx.moveTo(width/2 - 200, textY + 50);
              ctx.lineTo(width/2 + 200, textY + 52); // slight angle
              ctx.stroke();

BORDER:
  // Sketchy double border
  ctx.strokeStyle = '#3D2B1F';
  ctx.lineWidth   = 6;
  ctx.lineJoin    = 'round';
  ctx.strokeRect(15, 15, W-30, H-30);
  ctx.strokeStyle = 'rgba(61,43,31,0.25)';
  ctx.lineWidth   = 2;
  ctx.strokeRect(25, 25, W-50, H-50);

PATTERNS:
  Only use warm organic patterns for v3:
    M — Wavy lines      (warm, paper-like, opacity 0.06)
    I — Zigzag rows     (hand-drawn feel, opacity 0.05)
    K — Triangle grid   (sketch-like, opacity 0.05)
    O — Scattered dots  (paper grain, opacity 0.06)
    L — Plus symbols    (graph paper feel, opacity 0.06)
    G — Cross-hatch     (pencil hatching feel, opacity 0.04)
    B — Dot grid        (drafting dots, opacity 0.05)
    N — Sunburst        (decorative sketch, opacity 0.04)
  Pattern lines use lineCap 'round' for organic feel

ACCENT COLORS:
  Warm earthy — never cold blues, always warm hues:
    Set V3-A: #E63946  #F4A261  #2A9D8F   (warm triad)
    Set V3-B: #BC4749  #A7C957  #6A994E   (farm/nature)
    Set V3-C: #D62828  #F4A261  #457B9D   (terracotta)
    Set V3-D: #CB4B16  #859900  #268BD2   (solarized warm)
    Set V3-E: #9B2226  #AE2012  #EE9B00   (spice)
    Set V3-F: #CA6702  #94D2BD  #0A9396   (amber/teal)
    Set V3-G: #BB3E03  #EE9B00  #94D2BD   (sunset)
    Set V3-H: #AE2012  #CA6702  #9B2226   (monochrome warm)
    Set V3-I: #6D4C41  #A1887F  #FF8A65   (clay family)

ANIMATION FEEL:
  Organic, slightly imperfect, bouncy springs
  Use GSAP elastic.out for all bouncing
  Slight overshoot on every movement
  Objects feel like they have weight

════════════════════════════════════════════════════════════════════
  V4 — BOLD COMIC POP  (videos 46–60)
════════════════════════════════════════════════════════════════════

IDENTITY:
  Feels like: a comic book panel or pop art poster
  Keyword   : loud, bold, fun, high-energy, graphic, POW!

BACKGROUNDS:
  Bright but light — like coloured comic paper:
    #FFF9C4  #FFE4E1  #E1F5FE  #F3E5F5  #E8F5E9
    #FFF3E0  #E0F7FA  #FCE4EC  #F9FBE7  #EDE7F6
    #E3F2FD  #FFF8E1  #F1F8E9  #FFEBEE  #E8EAF6

STROKE COLOR: #000000  (pure black — maximum contrast)
STROKE WIDTH: 7px — much thicker than other versions
SHADOW STYLE: Thick black offset +10px right +10px down
              Pure black, fully opaque

SHAPE DRAWING:
  function drawFlatRect(x, y, w, h, col) {
      // Thick comic shadow — pure black +10+10
      ctx.fillStyle = '#000000';
      ctx.fillRect(x+10, y+10, w, h);
      // Bold fill
      ctx.fillStyle = col;
      ctx.fillRect(x, y, w, h);
      // Thick black border
      ctx.strokeStyle = '#000000';
      ctx.lineWidth   = 7;
      ctx.lineJoin    = 'miter';   // sharp corners
      ctx.strokeRect(x, y, w, h);
  }
  function drawFlatCircle(x, y, r, col) {
      // Thick comic shadow
      ctx.fillStyle = '#000000';
      ctx.beginPath(); ctx.arc(x+10, y+10, r, 0, Math.PI*2); ctx.fill();
      // Bold fill
      ctx.fillStyle = col;
      ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI*2); ctx.fill();
      // Thick black border
      ctx.strokeStyle = '#000000';
      ctx.lineWidth   = 7;
      ctx.stroke();
  }

  // v4 EXTRA: Halftone dot pattern on shapes
  function drawHalftone(x, y, w, h) {
      const spacing = 12;
      ctx.fillStyle = 'rgba(0,0,0,0.08)';
      for (let dx = spacing; dx < w - spacing; dx += spacing) {
          for (let dy = spacing; dy < h - spacing; dy += spacing) {
              ctx.beginPath();
              ctx.arc(x + dx, y + dy, 2, 0, Math.PI*2);
              ctx.fill();
          }
      }
  }

  // v4 EXTRA: Impact effect on collision
  function drawImpactLines(x, y, count = 8) {
      ctx.strokeStyle = '#000000';
      ctx.lineWidth   = 3;
      for (let i = 0; i < count; i++) {
          const angle = (i / count) * Math.PI * 2;
          const r1    = 30, r2 = 55;
          ctx.beginPath();
          ctx.moveTo(x + Math.cos(angle) * r1, y + Math.sin(angle) * r1);
          ctx.lineTo(x + Math.cos(angle) * r2, y + Math.sin(angle) * r2);
          ctx.stroke();
      }
  }
  // Call drawImpactLines(x, y) on big collisions in v4 sims

TYPOGRAPHY (HUD title):
  Font      : "900 80px 'Arial Black', 'Impact', sans-serif"
              (maximum weight — ultra bold)
  Style     : 3-layer comic text
              Layer 1: fillText in #000000 offset +10+10 (thick shadow)
              Layer 2: strokeText outline #000000 lineWidth 18
              Layer 3: fillText in color1 (bright fill)
              EXTRA  : add a color2 background pill behind text:
                ctx.fillStyle = color2;
                ctx.beginPath();
                ctx.roundRect(width/2-320, textY-55, 640, 90, 12);
                ctx.fill();
                ctx.strokeStyle = '#000000';
                ctx.lineWidth   = 7;
                ctx.stroke();
  Text case : ALL CAPS always
  Position  : textY = 120

BORDER:
  // Thick double comic border
  ctx.fillStyle   = '#000000';
  ctx.fillRect(0, 0, W, 18);       // top bar
  ctx.fillRect(0, H-18, W, 18);    // bottom bar
  ctx.fillRect(0, 0, 18, H);       // left bar
  ctx.fillRect(W-18, 0, 18, H);    // right bar
  // Inner white gap
  ctx.fillStyle   = bgColor;
  ctx.fillRect(18, 18, W-36, 8);
  ctx.fillRect(18, H-26, W-36, 8);
  ctx.fillRect(18, 18, 8, H-36);
  ctx.fillRect(W-26, 18, 8, H-36);

PATTERNS:
  v4 uses halftone-style patterns only:
    B — Dot grid      (dots 40px spacing, radius 4, opacity 0.07)
    O — Scattered     (large dots radius 4-8, opacity 0.06)
    A — Square grid   (spacing 60px, lineWidth 1, opacity 0.05)
    L — Plus symbols  (spacing 50px, arm 8px, opacity 0.07)
    N — Sunburst      (bold 16 lines, opacity 0.06)
  All pattern lines use lineWidth 2+ for visible boldness

ACCENT COLORS:
  Primary comic book primaries — pure and saturated:
    Set V4-A: #FF0000  #0000FF  #FFFF00   (primary triad)
    Set V4-B: #FF4800  #00B4D8  #FFD60A   (orange/blue/yellow)
    Set V4-C: #E63946  #4361EE  #F9C74F   (red/blue/yellow)
    Set V4-D: #FF006E  #8338EC  #FB5607   (magenta/purple/orange)
    Set V4-E: #FF5400  #00B4D8  #CCFF00   (hot orange/cyan/lime)
    Set V4-F: #D00000  #0077B6  #FFDD00   (classic comics)
    Set V4-G: #FF0054  #00B4D8  #FFDD00   (pop art)
    Set V4-H: #EF233C  #4CC9F0  #F9C74F   (hero palette)
    Set V4-I: #FF5733  #2EC4B6  #FFDD00   (dynamic)

ANIMATION FEEL:
  Instant, punchy, exaggerated
  Use GSAP bounce.out for landing effects
  Add slight screen shake on big impacts:
    gsap.to(canvas, { x: 8, duration: 0.05, yoyo:true, repeat:3 })
  Objects hit hard and stop fast — comic physics

════════════════════════════════════════════════════════════════════
  STYLE SELECTOR — add to top of every file
════════════════════════════════════════════════════════════════════

// Declare which version this file belongs to.
// The rest of the code uses the correct draw functions for that version.

const VERSION = 'v1'; // change to 'v2', 'v3', or 'v4'

// Style constants auto-set from VERSION:
const STYLE = {
    v1: { strokeW:5, shadowX:8,  shadowY:8,  shadowOpacity:1.0, shadowColor:'#1A1A2E', strokeColor:'#1A1A2E' },
    v2: { strokeW:2, shadowX:4,  shadowY:4,  shadowOpacity:0.15, shadowColor:'#000',   strokeColor:'#0D0D0D' },
    v3: { strokeW:3, shadowX:6,  shadowY:4,  shadowOpacity:0.18, shadowColor:'#3D2B1F',strokeColor:'#3D2B1F' },
    v4: { strokeW:7, shadowX:10, shadowY:10, shadowOpacity:1.0, shadowColor:'#000000', strokeColor:'#000000' },
}[VERSION];

════════════════════════════════════════════════════════════════════
  COMPLETE VERSION COMPARISON TABLE
════════════════════════════════════════════════════════════════════

Property          v1 RETRO         v2 MINIMAL       v3 SKETCH        v4 COMIC
────────────────  ───────────────  ───────────────  ───────────────  ────────────────
Videos            01–15            16–30            31–45            46–60
Background        Light pastels    Near-white       Warm cream       Bright light
Stroke color      #1A1A2E          #0D0D0D          #3D2B1F          #000000
Stroke width      5px              2px              3px              7px
Shadow offset     +8+8 solid       +4+4 soft 15%    +6+4 warm 18%    +10+10 solid
Shadow type       Hard block       Soft transparent  Warm transparent  Hard block
Font              Courier New 900  Helvetica 300    Georgia 700      Arial Black 900
Font size         72px             56px             64px             80px
Text style        ALL CAPS retro   Title Case clean  Title Case warm   ALL CAPS bold
Border            20px solid rect  1px faint rect   6px double rect  18px filled bars
Pattern opacity   0.04–0.08        0.03–0.05        0.04–0.06        0.05–0.08
Extra effects     None             None             Sketch texture   Halftone+Impact
Animation         Snappy/hard      Smooth/flowing   Bouncy/organic   Punchy/instant
GSAP easing       back.out         power2.inOut     elastic.out      bounce.out
Feeling           Nostalgic game   Premium app      Hand-drawn       Comic book

════════════════════════════════════════════════════════════════════
  GENERATION INSTRUCTIONS
════════════════════════════════════════════════════════════════════

When generating a simulation HTML file:

STEP 1 — Identify the version from the file number:
  01–15 = v1  → use RETRO PIXEL ART rules
  16–30 = v2  → use CLEAN MODERN MINIMAL rules
  31–45 = v3  → use SOFT PAPER SKETCH rules
  46–60 = v4  → use BOLD COMIC POP rules

STEP 2 — Apply ONLY that version's rules for:
  - drawFlatRect function
  - drawFlatCircle function
  - drawRetroBg function
  - HUD title font and layers
  - Border style
  - Pattern type and opacity
  - Accent color set
  - GSAP easing style

STEP 3 — Keep these the same regardless of version:
  - Canvas: W=1080 H=1920 DPR setup
  - Matter.js engine setup
  - ambient.js audio calls
  - Render loop structure
  - Init structure
  - Script load order

STEP 4 — Fill the spec and generate:

  num             : [01-60]
  title           : [simulation name]
  version         : [v1/v2/v3/v4]  ← determines ALL visual rules
  mood            : [bouncy/relaxed/epic/chaos/minimal/energetic/dreamy/tense]
  bgColor         : [from that version's approved list]
  pattern         : [from that version's allowed patterns]
  accent_set      : [from that version's color sets]
  color1          : [hex]
  color2          : [hex]
  color3          : [hex]
  physics_setup   : [bodies, constraints, statics]
  special_mechanic: [what makes it satisfying]
  sfx_used        : [ambient.js functions]
  matter_bodies   : [count]
████████████████████████████████████████████████████████████████████