import json
import os

INDEX_TEMPLATE = """<!DOCTYPE html>
<html lang="en">

<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Physics Automation v1.3</title>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&family=JetBrains+Mono:wght@400;700&display=swap');

        :root {{
            --bg: #0c0c0c;
            --accent: #f4f4f4;
            --muted: #444;
            --v1: #ff3e00;
            --v2: #00e0ff;
            --v3: #F9B208;
            --card-bg: #141414;
        }}

        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        body {{
            background: var(--bg);
            color: #fff;
            font-family: 'Outfit', sans-serif;
            overflow-x: hidden;
            display: flex;
            flex-direction: column;
            min-height: 100vh;
        }}

        /* Brutalist Header */
        header {{
            padding: 80px 5%;
            border-bottom: 2px solid var(--accent);
            display: flex;
            justify-content: space-between;
            align-items: flex-end;
            background: #111;
        }}

        .header-left h1 {{
            font-size: clamp(2rem, 8vw, 6rem);
            font-weight: 800;
            line-height: 0.9;
            text-transform: uppercase;
            letter-spacing: -2px;
        }}

        .header-right {{
            text-align: right;
            font-family: 'JetBrains Mono', monospace;
            font-size: 14px;
            color: var(--muted);
        }}

        /* Asymmetric Layout */
        .container {{
            padding: 60px 5%;
            display: flex;
            flex-direction: column;
            gap: 100px;
        }}

        .section-header {{
            display: flex;
            align-items: baseline;
            gap: 20px;
            margin-bottom: 40px;
        }}

        .section-header h2 {{
            font-size: 48px;
            font-weight: 800;
            text-transform: uppercase;
        }}

        .section-header .line {{
            height: 2px;
            flex: 1;
            background: var(--muted);
        }}

        /* Short Cards */
        .grid {{
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
            gap: 20px;
        }}

        .card {{
            background: var(--card-bg);
            border: 1px solid var(--muted);
            padding: 24px;
            text-decoration: none;
            color: inherit;
            transition: all 0.3s cubic-bezier(0.23, 1, 0.32, 1);
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            height: 160px;
            /* Short cards */
            position: relative;
            overflow: hidden;
        }}

        .card:hover {{
            background: var(--accent);
            color: #000;
            transform: scale(1.02);
            border-color: var(--accent);
        }}

        .card-num {{
            font-family: 'JetBrains Mono', monospace;
            font-size: 12px;
            opacity: 0.5;
        }}

        .card-title {{
            font-size: 20px;
            font-weight: 600;
            line-height: 1.1;
            max-width: 80%;
        }}

        .card-tag {{
            position: absolute;
            bottom: 24px;
            right: 24px;
            font-family: 'JetBrains Mono', monospace;
            font-size: 10px;
            text-transform: uppercase;
            padding: 4px 8px;
            border: 1px solid currentColor;
        }}

        .v1 .card-tag {{
            color: var(--v1);
        }}

        .v2 .card-tag {{
            color: var(--v2);
        }}

        .v3 .card-tag {{
            color: var(--v3);
        }}

        .card:hover .card-tag {{
            border-color: rgba(0, 0, 0, 0.2);
            color: rgba(0, 0, 0, 0.8);
        }}

        /* Custom Stats */
        .stats-grid {{
            display: flex;
            gap: 40px;
            margin-bottom: 20px;
        }}

        .stat-box {{
            border-left: 4px solid var(--v2);
            padding-left: 20px;
        }}

        .stat-val {{
            font-size: 40px;
            font-weight: 800;
        }}

        .stat-lab {{
            font-family: 'JetBrains Mono', monospace;
            font-size: 12px;
            color: var(--muted);
            text-transform: uppercase;
        }}

        footer {{
            padding: 40px 5%;
            font-family: 'JetBrains Mono', monospace;
            font-size: 12px;
            color: var(--muted);
            border-top: 1px solid #222;
        }}

        @media (max-width: 768px) {{
            header {{
                flex-direction: column;
                align-items: flex-start;
                gap: 20px;
            }}
        }}
    </style>
</head>

<body>

    <header>
        <div class="header-left">
            <p style="font-family: 'JetBrains Mono'; color: var(--v2); margin-bottom: 10px;">PROTOTYPE_01_REVISITED</p>
            <h1>Automated<br>Physics</h1>
        </div>
        <div class="header-right">
            <div class="stats-grid">
                <div class="stat-box">
                    <div class="stat-val" id="count-total">{total_count}</div>
                    <div class="stat-lab">Total Simulations</div>
                </div>
                <div class="stat-box" style="border-color: var(--v1);">
                    <div class="stat-val">1.3</div>
                    <div class="stat-lab">Current Build</div>
                </div>
            </div>
            <p>1080×1920 · 60FPS · WEB_ENGINE</p>
        </div>
    </header>

    <div class="container">

        
        <!-- VERSION 4 SECTION -->
        <section class="v4">
            <div class="section-header">
                <h2>Version 4.0</h2>
                <div class="line"></div>
                <span class="card-num" style="color: #ec4899">BOLD_COMIC_POP</span>
            </div>
            <div class="grid" id="v4-grid">
                <!-- V4 CARDS INJECTED HERE -->
            </div>
        </section>

        <!-- VERSION 3 SECTION -->
        <section class="v3">
            <div class="section-header">
                <h2>Version 1.3</h2>
                <div class="line"></div>
                <span class="card-num" style="color: var(--v3)">FLAT_PIXEL_SATISFYING</span>
            </div>
            <div class="grid" id="v3-grid">
                <!-- V3 CARDS INJECTED HERE -->
            </div>
        </section>

        <!-- VERSION 2 SECTION -->
        <section class="v2">
            <div class="section-header">
                <h2>Version 2.0</h2>
                <div class="line"></div>
                <span class="card-num" style="color: var(--v2)">NEW_GEN_DESIGNS</span>
            </div>
            <div class="grid" id="v2-grid">
                <!-- V2 CARDS INJECTED HERE -->
            </div>
        </section>

        <!-- VERSION 1 SECTION -->
        <section class="v1">
            <div class="section-header">
                <h2>Version 1.0</h2>
                <div class="line"></div>
                <span class="card-num" style="color: var(--v1)">LEGACY_BUILDS</span>
            </div>
            <div class="grid" id="v1-grid">
                <!-- V1 CARDS INJECTED HERE -->
            </div>
        </section>

    </div>

    <footer>
        &copy; 2026 AUTOMATED PHYSICS SYSTEM // ALL_RIGHTS_RESERVED // BAA8C239-DBF4
    </footer>

    <script>
        const V1_SIMS = {v1_js};

        const V2_SIMS = {v2_js};

        const V3_SIMS = {v3_js};
        const V4_SIMS = {v4_js};

        function createCard(sim, version) {{
            const card = document.createElement('a');
            card.href = sim.file;
            card.className = 'card';
            card.target = '_blank';
            card.innerHTML = `
                <div class="card-num">T_${{sim.num}}</div>
                <div class="card-title">${{sim.title}}</div>
                <div class="card-tag">Launch</div>
            `;
            return card;
        }}

        const v1Grid = document.getElementById('v1-grid');
        const v2Grid = document.getElementById('v2-grid');
        const v4Grid = document.getElementById('v4-grid');
        const v3Grid = document.getElementById('v3-grid');

        V4_SIMS.forEach(s => v4Grid.appendChild(createCard(s, 'v4')));
        V3_SIMS.forEach(s => v3Grid.appendChild(createCard(s, 'v3')));
        V2_SIMS.forEach(s => v2Grid.appendChild(createCard(s, 'v2')));
        V1_SIMS.forEach(s => v1Grid.appendChild(createCard(s, 'v1')));
    </script>
</body>

</html>"""

TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            background: {bgColor};
            display: flex; justify-content: center; align-items: center;
            width: 100vw; height: 100vh; overflow: hidden;
            font-family: 'Courier New', Courier, monospace;
        }}
        canvas {{
            display: block;
            max-width: 100vw;
            max-height: 100vh;
            object-fit: contain;
            transition: transform 0.4s ease;
        }}
        body.rotated canvas {{
            transform: rotate(90deg);
        }}
    </style>
</head>
<body>
    <canvas id="c"></canvas>
    
    <!-- EXTERNAL SCRIPTS -->
    <script src="https://cdnjs.cloudflare.com/ajax/libs/animejs/3.2.1/anime.min.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.2/gsap.min.js"></script>
    <script src="../ambient.js"></script>
    <script src="../bg.js"></script>
    <script src="../hud.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/matter-js/0.19.0/matter.min.js"></script>

    <script>
        // == CANVAS & SETUP ==
        const W = 1080; 
        const H = 1920;
        const DPR = Math.min(window.devicePixelRatio || 1, 2);
        const canvas = document.getElementById('c');
        const ctx = canvas.getContext('2d');
        canvas.width = W * DPR; 
        canvas.height = H * DPR;
        canvas.style.width = W + 'px'; 
        canvas.style.height = H + 'px';
        ctx.scale(DPR, DPR);

        // == STYLE SELECTOR ==
        const VERSION = '{version}'; 

        const STYLE = {{
            v1: {{ strokeW:5, shadowX:8,  shadowY:8,  shadowOpacity:1.0, shadowColor:'#1A1A2E', strokeColor:'#1A1A2E' }},
            v2: {{ strokeW:2, shadowX:4,  shadowY:4,  shadowOpacity:0.15, shadowColor:'#000',   strokeColor:'#0D0D0D' }},
            v3: {{ strokeW:3, shadowX:6,  shadowY:4,  shadowOpacity:0.18, shadowColor:'#3D2B1F',strokeColor:'#3D2B1F' }},
            v4: {{ strokeW:7, shadowX:10, shadowY:10, shadowOpacity:1.0, shadowColor:'#000000', strokeColor:'#000000' }},
        }}[VERSION];

        // == COLOR VARIABLES ==
        const color1 = "{color1}";
        const color2 = "{color2}";
        const color3 = "{color3}";
        const bgColor = "{bgColor}";

        {matter_js_setup}

        // == SHAPE DRAWING FUNCTIONS ==
{shape_drawing_code}

        // == BACKGROUND FUNCTION ==
{pattern_code}

        // == HUD TITLE ==
{hud_title_code}

        // == RENDER & LOOP STRUCTURE ==
        function renderScene() {{
            drawRetroBg();
            ctx.save();
            
            // Draw simulation elements here
            
            ctx.restore();
            
            if (window.hudDraw) window.hudDraw(ctx, W, H);
            
            {engine_step}
        }}

        function loop() {{
            renderScene();
            requestAnimationFrame(loop);
        }}

        // == INIT & START ==
        function init() {{
            // Setup physics objects and animations here
            
            {engine_run}
            requestAnimationFrame(loop);
        }}
        init();
        if (window.HUD) window.HUD.init('{num}', '{title}');
        if (window.initRecordingStudio) window.initRecordingStudio(canvas);
    </script>
</body>
</html>
"""

SHAPES = {
    'v1': """        function drawFlatRect(x, y, w, h, col) {
            ctx.fillStyle = STYLE.strokeColor;
            ctx.fillRect(x+8, y+8, w, h);     // hard shadow
            ctx.fillStyle = col;
            ctx.fillRect(x, y, w, h);         // fill
            ctx.strokeStyle = STYLE.strokeColor;
            ctx.lineWidth = 5;
            ctx.strokeRect(x, y, w, h);       // border
        }
        function drawFlatCircle(x, y, r, col) {
            ctx.fillStyle = STYLE.strokeColor;
            ctx.beginPath(); ctx.arc(x+8, y+8, r, 0, Math.PI*2); ctx.fill();
            ctx.fillStyle = col;
            ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI*2); ctx.fill();
            ctx.strokeStyle = STYLE.strokeColor;
            ctx.lineWidth = 5;
            ctx.stroke();
        }""",
    'v2': """        function drawFlatRect(x, y, w, h, col) {
            ctx.fillStyle = 'rgba(0,0,0,0.10)';
            ctx.fillRect(x+4, y+4, w, h);
            ctx.fillStyle = col;
            ctx.fillRect(x, y, w, h);
            ctx.strokeStyle = '#0D0D0D';
            ctx.lineWidth = 2;
            ctx.strokeRect(x, y, w, h);
        }
        function drawFlatCircle(x, y, r, col) {
            ctx.fillStyle = 'rgba(0,0,0,0.10)';
            ctx.beginPath(); ctx.arc(x+4, y+4, r, 0, Math.PI*2); ctx.fill();
            ctx.fillStyle = col;
            ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI*2); ctx.fill();
            ctx.strokeStyle = '#0D0D0D';
            ctx.lineWidth = 2;
            ctx.stroke();
        }""",
    'v3': """        function drawFlatRect(x, y, w, h, col) {
            ctx.fillStyle = 'rgba(61,43,31,0.18)';
            ctx.fillRect(x+6, y+4, w, h);
            ctx.fillStyle = col;
            ctx.fillRect(x, y, w, h);
            ctx.strokeStyle = '#3D2B1F';
            ctx.lineWidth   = 3;
            ctx.lineJoin    = 'round';
            ctx.lineCap     = 'round';
            ctx.strokeRect(x, y, w, h);
            addSketchTexture(x, y, w, h);
        }
        function drawFlatCircle(x, y, r, col) {
            ctx.fillStyle = 'rgba(61,43,31,0.18)';
            ctx.beginPath(); ctx.arc(x+6, y+4, r, 0, Math.PI*2); ctx.fill();
            ctx.fillStyle = col;
            ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI*2); ctx.fill();
            ctx.strokeStyle = '#3D2B1F';
            ctx.lineWidth   = 3;
            ctx.lineJoin    = 'round';
            ctx.stroke();
            addSketchTexture(x-r, y-r, r*2, r*2);
        }
        function addSketchTexture(x, y, w, h) {
            ctx.fillStyle = 'rgba(61,43,31,0.04)';
            const dots = [[0.2,0.3],[0.5,0.6],[0.8,0.2],[0.3,0.7],[0.7,0.4]];
            dots.forEach(([dx, dy]) => {
                ctx.beginPath();
                ctx.arc(x + dx*w, y + dy*h, 2, 0, Math.PI*2);
                ctx.fill();
            });
        }""",
    'v4': """        function drawFlatRect(x, y, w, h, col) {
            ctx.fillStyle = '#000000';
            ctx.fillRect(x+10, y+10, w, h);
            ctx.fillStyle = col;
            ctx.fillRect(x, y, w, h);
            ctx.strokeStyle = '#000000';
            ctx.lineWidth   = 7;
            ctx.lineJoin    = 'miter'; 
            ctx.strokeRect(x, y, w, h);
        }
        function drawFlatCircle(x, y, r, col) {
            ctx.fillStyle = '#000000';
            ctx.beginPath(); ctx.arc(x+10, y+10, r, 0, Math.PI*2); ctx.fill();
            ctx.fillStyle = col;
            ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI*2); ctx.fill();
            ctx.strokeStyle = '#000000';
            ctx.lineWidth   = 7;
            ctx.stroke();
        }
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
        }"""
}

HUD = {
    'v1': """        window.hudDraw = function(ctx, width, height) {
            ctx.save();
            ctx.font = "900 72px 'Courier New', Courier, monospace";
            ctx.textAlign = "center";
            ctx.textBaseline = "middle";
            ctx.lineJoin = "round";
            let text = "{title}".toUpperCase();
            let textY = 120;
            
            ctx.fillStyle = STYLE.strokeColor;
            ctx.fillText(text, width/2 + 8, textY + 8);
            
            ctx.lineWidth = 14; 
            ctx.strokeStyle = STYLE.strokeColor;
            ctx.strokeText(text, width/2, textY);
            
            ctx.fillStyle = color1;
            ctx.fillText(text, width/2, textY);
            
            ctx.fillStyle = bgColor;
            ctx.fillText(text, width/2 - 4, textY - 4);
            
            ctx.restore();
        };""",
    'v2': """        window.hudDraw = function(ctx, width, height) {
            ctx.save();
            ctx.font = "300 56px 'Helvetica Neue', Helvetica, Arial, sans-serif";
            ctx.textAlign = "center";
            ctx.textBaseline = "middle";
            ctx.letterSpacing = '0.12em';
            let text = "{title}";
            let textY = 100;
            
            ctx.fillStyle = '#0D0D0D';
            ctx.fillText(text, width/2, textY);
            
            ctx.fillStyle = color1;
            ctx.fillText(text, width/2 - 1, textY - 1);
            
            ctx.restore();
        };""",
    'v3': """        window.hudDraw = function(ctx, width, height) {
            ctx.save();
            ctx.font = "700 64px 'Georgia', 'Times New Roman', serif";
            ctx.textAlign = "center";
            ctx.textBaseline = "middle";
            let text = "{title}";
            let textY = 115;
            
            ctx.fillStyle = '#3D2B1F';
            ctx.fillText(text, width/2 + 4, textY + 3);
            
            ctx.fillStyle = color1;
            ctx.fillText(text, width/2, textY);
            
            ctx.strokeStyle = color2;
            ctx.lineWidth   = 4;
            ctx.lineCap     = 'round';
            ctx.beginPath();
            ctx.moveTo(width/2 - 200, textY + 50);
            ctx.lineTo(width/2 + 200, textY + 52); 
            ctx.stroke();
            
            ctx.restore();
        };""",
    'v4': """        window.hudDraw = function(ctx, width, height) {
            ctx.save();
            ctx.font = "900 80px 'Arial Black', 'Impact', sans-serif";
            ctx.textAlign = "center";
            ctx.textBaseline = "middle";
            let text = "{title}".toUpperCase();
            let textY = 120;
            
            ctx.fillStyle = color2;
            ctx.beginPath();
            ctx.roundRect(width/2-320, textY-55, 640, 90, 12);
            ctx.fill();
            ctx.strokeStyle = '#000000';
            ctx.lineWidth   = 7;
            ctx.stroke();
            
            ctx.fillStyle = '#000000';
            ctx.fillText(text, width/2 + 10, textY + 10);
            
            ctx.lineWidth = 18;
            ctx.lineJoin = "round";
            ctx.strokeStyle = '#000000';
            ctx.strokeText(text, width/2, textY);
            
            ctx.fillStyle = color1;
            ctx.fillText(text, width/2, textY);
            
            ctx.restore();
        };"""
}

BORDER = {
    'v1': """            ctx.strokeStyle = STYLE.strokeColor;
            ctx.lineWidth   = 20;
            ctx.strokeRect(10, 10, W-20, H-20);""",
    'v2': """            ctx.strokeStyle = 'rgba(0,0,0,0.08)';
            ctx.lineWidth   = 1;
            ctx.strokeRect(30, 30, W-60, H-60);""",
    'v3': """            ctx.strokeStyle = '#3D2B1F';
            ctx.lineWidth   = 6;
            ctx.lineJoin    = 'round';
            ctx.strokeRect(15, 15, W-30, H-30);
            ctx.strokeStyle = 'rgba(61,43,31,0.25)';
            ctx.lineWidth   = 2;
            ctx.strokeRect(25, 25, W-50, H-50);""",
    'v4': """            ctx.fillStyle   = '#000000';
            ctx.fillRect(0, 0, W, 18);       
            ctx.fillRect(0, H-18, W, 18);    
            ctx.fillRect(0, 0, 18, H);       
            ctx.fillRect(W-18, 0, 18, H);    
            
            ctx.fillStyle   = bgColor;
            ctx.fillRect(18, 18, W-36, 8);
            ctx.fillRect(18, H-26, W-36, 8);
            ctx.fillRect(18, 18, 8, H-36);
            ctx.fillRect(W-26, 18, 8, H-36);"""
}

def get_pattern_code(pattern_id, version):
    
    lw = "1" if version == "v2" else "3" if version == "v4" else "2"
    stroke_col = "rgba(0,0,0,0.04)"
    if version == "v1": stroke_col = "rgba(0,0,0,0.05)"
    elif version == "v2": stroke_col = "rgba(0,0,0,0.03)"
    elif version == "v3": stroke_col = "rgba(0,0,0,0.05)"
    elif version == "v4": stroke_col = "rgba(0,0,0,0.07)"
    fill_col = stroke_col

    logic = ""
    # Add sketchy rounds for v3
    pre = f'ctx.strokeStyle = "{stroke_col}"; ctx.lineWidth = {lw};\n'
    if version == 'v3':
        pre += '            ctx.lineCap = "round"; ctx.lineJoin = "round";\n'
    
    if pattern_id == 'A':
        logic = f"""{pre}
            for(let x=0; x<W; x+=80) {{ ctx.beginPath(); ctx.moveTo(x,0); ctx.lineTo(x,H); ctx.stroke(); }}
            for(let y=0; y<H; y+=80) {{ ctx.beginPath(); ctx.moveTo(0,y); ctx.lineTo(W,y); ctx.stroke(); }}"""
    elif pattern_id == 'B':
        logic = f"""            ctx.fillStyle = "{fill_col}";
            for(let x=0; x<=W; x+=60) {{
                for(let y=0; y<=H; y+=60) {{
                    ctx.beginPath(); ctx.arc(x, y, 3, 0, Math.PI*2); ctx.fill();
                }}
            }}"""
    elif pattern_id == 'C':
        logic = f"""{pre}
            for(let i=-H; i<W+H; i+=60) {{
                ctx.beginPath(); ctx.moveTo(i, 0); ctx.lineTo(i-H, H); ctx.stroke();
            }}"""
    elif pattern_id == 'D':
        logic = f"""{pre}
            for(let r=80; r<W+H; r+=80) {{
                ctx.beginPath(); ctx.arc(W/2, H/2, r, 0, Math.PI*2); ctx.stroke();
            }}"""
    elif pattern_id == 'E':
        logic = f"""{pre}
            for(let y=0; y<H; y+=60) {{
                ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke();
            }}"""
    elif pattern_id == 'F':
        logic = f"""{pre}
            for(let x=0; x<W; x+=60) {{
                ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H); ctx.stroke();
            }}"""
    elif pattern_id == 'G':
        logic = f"""{pre}
            for(let i=-H; i<W+H; i+=80) {{
                ctx.beginPath(); ctx.moveTo(i, 0); ctx.lineTo(i-H, H); ctx.stroke();
                ctx.beginPath(); ctx.moveTo(i, 0); ctx.lineTo(i+H, H); ctx.stroke();
            }}"""
    elif pattern_id == 'H':
        logic = f"""{pre}
            let hexR = 50; 
            let hexW = Math.sqrt(3) * hexR; 
            let hexH = 2 * hexR;
            let ySpace = hexH * 0.75;
            for(let row=0; row<H/ySpace+1; row++) {{
                for(let col=0; col<W/hexW+1; col++) {{
                    let cx = col * hexW + (row%2==1 ? hexW/2 : 0);
                    let cy = row * ySpace;
                    ctx.beginPath();
                    for(let i=0; i<6; i++) {{
                        let angle = Math.PI/3 * i - Math.PI/6;
                        let x = cx + hexR * Math.cos(angle);
                        let y = cy + hexR * Math.sin(angle);
                        if(i==0) ctx.moveTo(x,y); else ctx.lineTo(x,y);
                    }}
                    ctx.closePath(); ctx.stroke();
                }}
            }}"""
    elif pattern_id == 'I':
        logic = f"""{pre}
            for(let y=0; y<H; y+=80) {{
                ctx.beginPath();
                for(let x=0; x<=W; x+=40) {{
                    ctx.lineTo(x, y + ((x/40)%2==0 ? 20 : -20));
                }}
                ctx.stroke();
            }}"""
    elif pattern_id == 'J':
        logic = f"""{pre}
            for(let r=80; r<W; r+=80) {{
                ctx.strokeRect(W/2 - r, H/2 - r, r*2, r*2);
            }}"""
    elif pattern_id == 'K':
        logic = f"""{pre}
            let size = 70; let h = size * Math.sqrt(3)/2;
            for(let row=0; row<H/h+1; row++) {{
                ctx.beginPath();
                for(let col=0; col<W/size+1; col++) {{
                    let cx = col * size + (row%2==1 ? size/2 : 0);
                    let cy = row * h;
                    ctx.moveTo(cx-size/2, cy+h); ctx.lineTo(cx, cy); ctx.lineTo(cx+size/2, cy+h);
                }}
                ctx.stroke();
            }}"""
    elif pattern_id == 'L':
        logic = f"""{pre}
            let len = 10;
            for(let x=0; x<=W; x+=70) {{
                for(let y=0; y<=H; y+=70) {{
                    ctx.beginPath(); ctx.moveTo(x-len, y); ctx.lineTo(x+len, y); ctx.stroke();
                    ctx.beginPath(); ctx.moveTo(x, y-len); ctx.lineTo(x, y+len); ctx.stroke();
                }}
            }}"""
    elif pattern_id == 'M':
        logic = f"""{pre}
            for(let y=0; y<H; y+=70) {{
                ctx.beginPath();
                for(let x=0; x<=W; x+=10) {{
                    ctx.lineTo(x, y + Math.sin(x/30)*12);
                }}
                ctx.stroke();
            }}"""
    elif pattern_id == 'N':
        logic = f"""{pre}
            for(let i=0; i<24; i++) {{
                let angle = (i/24) * Math.PI*2;
                ctx.beginPath(); ctx.moveTo(W/2, H/2);
                ctx.lineTo(W/2 + Math.cos(angle)*W, H/2 + Math.sin(angle)*W);
                ctx.stroke();
            }}"""
    elif pattern_id == 'O':
        logic = f"""            ctx.fillStyle = "{fill_col}";
            let lcg = 12345;
            function rand() {{ lcg = (lcg * 1664525 + 1013904223) % 4294967296; return lcg / 4294967296; }}
            for(let i=0; i<200; i++) {{
                let cx = rand() * W; let cy = rand() * H; let cr = 2 + rand()*2;
                ctx.beginPath(); ctx.arc(cx, cy, cr, 0, Math.PI*2); ctx.fill();
            }}"""

    border_logic = BORDER[version]
    return f"""        function drawRetroBg() {{
            ctx.fillStyle = bgColor; ctx.fillRect(0, 0, W, H);
{logic}
            // Border
{border_logic}
        }}"""

def generate():
    with open(os.path.join("config", "simulations_manifest.json"), "r") as f:
        data = json.load(f)
        
    VERSION_OFFSET = {"v1": 0, "v2": 15, "v3": 30, "v4": 45}

    v1_js_list = []
    v2_js_list = []
    v3_js_list = []
    v4_js_list = []
    total_count = 0

        
    for version in ["v1", "v2", "v3", "v4"]:
        for sim in data.get(version, []):
            uses_matter = "no Matter.js" not in sim.get("matter_bodies", "")
            global_num = VERSION_OFFSET[version] + int(sim["num"])
            global_num_str = f"{global_num:02d}"
            
            matter_js_setup = ""
            engine_step = ""
            engine_run = ""

            if uses_matter:
                matter_js_setup = """// == MATTER.JS SETUP ==
        const Engine = Matter.Engine,
              Render = Matter.Render,
              Runner = Matter.Runner,
              Bodies = Matter.Bodies,
              Composite = Matter.Composite,
              Body = Matter.Body,
              Vector = Matter.Vector;
        
        const engine = Engine.create();
        // engine.gravity.y = 1;"""
                engine_step = "Engine.update(engine, 1000 / 60);"
                engine_run = "// Runner.run(Runner.create(), engine);"
            
            pattern_code = get_pattern_code(sim["pattern"], version)
            
            html_str = TEMPLATE.format(
                version=version,
                title=sim["title"],
                bgColor=sim["bgColor"],
                color1=sim["color1"],
                color2=sim["color2"],
                color3=sim["color3"],
                num=global_num_str,
                matter_js_setup=matter_js_setup,
                shape_drawing_code=SHAPES[version],
                pattern_code=pattern_code,
                hud_title_code=HUD[version].replace("{title}", sim["title"]),
                engine_step=engine_step,
                engine_run=engine_run
            )
            
            os.makedirs(f"simulations/{version}", exist_ok=True)
            filepath = os.path.join("simulations", version, f"{global_num_str}_{sim['title'].replace(' ', '_').replace('\'', '').lower()}_{version}.html")
            print(f"Generating {filepath}...")

            sim_dict = {"num": global_num_str, "title": sim["title"], "file": filepath.replace("\\", "/")}
            if version == "v1": v1_js_list.append(sim_dict)
            elif version == "v2": v2_js_list.append(sim_dict)
            elif version == "v3": v3_js_list.append(sim_dict)
            elif version == "v4": v4_js_list.append(sim_dict)
            total_count += 1

            
            is_boilerplate = True
            if os.path.exists(filepath):
                with open(filepath, "r") as check_f:
                    content = check_f.read()
                    if "// Draw simulation elements here" not in content and "34_conways_life" not in filepath and "35_boids_flock" not in filepath: 
                        if "black_hole" in filepath:
                             is_boilerplate = False

            if is_boilerplate or not os.path.exists(filepath):
                with open(filepath, "w") as out:
                    out.write(html_str)


    index_html = INDEX_TEMPLATE.format(
        v1_js=json.dumps(v1_js_list),
        v2_js=json.dumps(v2_js_list),
        v3_js=json.dumps(v3_js_list),
        v4_js=json.dumps(v4_js_list),
        total_count=total_count
    )
    with open("index.html", "w", encoding="utf-8") as f:
        f.write(index_html)
    print("Generated index.html")

if __name__ == "__main__":
    generate()
