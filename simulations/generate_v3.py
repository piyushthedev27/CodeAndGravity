import os
import textwrap

base_dir = "d:/Piyush Dev/Development/Python/Automated Physics/simulations/v3"
os.makedirs(base_dir, exist_ok=True)

html_template = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title} v3</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            background: #F4F4EC;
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
            max-width: 100vh;
            max-height: 100vw;
        }}
    </style>
</head>
<body>
    <canvas id="c"></canvas>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/animejs/3.2.1/anime.min.js"></script>
    <script src="../ambient.js"></script>
    <script src="../bg.js"></script>
    <script src="../hud.js"></script>
    <script>
        const W = 1080; const H = 1920;
        const DPR = Math.min(window.devicePixelRatio || 1, 2);
        const canvas = document.getElementById('c');
        const ctx = canvas.getContext('2d');
        canvas.width = W * DPR; canvas.height = H * DPR;
        canvas.style.width = W + 'px'; canvas.style.height = H + 'px';
        ctx.scale(DPR, DPR);

        let elements = [];
        const color1 = "{color1}";
        const color2 = "{color2}";
        const color3 = "{color3}";
        const bgColor = "#F4F4EC";
        const strokeColor = "#282A3A";

        function drawRetroBg() {{
            ctx.fillStyle = bgColor; ctx.fillRect(0, 0, W, H);
            
            // Grid
            ctx.strokeStyle = "rgba(40,42,58,0.06)";
            ctx.lineWidth = 4;
            for(let x=0; x<W; x+=80) {{ ctx.beginPath(); ctx.moveTo(x,0); ctx.lineTo(x,H); ctx.stroke(); }}
            for(let y=0; y<H; y+=80) {{ ctx.beginPath(); ctx.moveTo(0,y); ctx.lineTo(W,y); ctx.stroke(); }}
            
            // Thick border
            ctx.strokeStyle = strokeColor; ctx.lineWidth = 20;
            ctx.strokeRect(10, 10, W-20, H-20);
        }}

        // Helper to draw a flat pixel-style rect with hard shadow
        function drawFlatRect(x, y, w, h, col) {{
            ctx.fillStyle = strokeColor;
            ctx.fillRect(x+8, y+8, w, h);
            ctx.fillStyle = col;
            ctx.fillRect(x, y, w, h);
            ctx.strokeStyle = strokeColor;
            ctx.lineWidth = 5;
            ctx.strokeRect(x, y, w, h);
        }}

        // Helper to draw a flat pixel-style circle with hard shadow
        function drawFlatCircle(x, y, r, col) {{
            ctx.fillStyle = strokeColor;
            ctx.beginPath(); ctx.arc(x+8, y+8, r, 0, Math.PI*2); ctx.fill();
            ctx.fillStyle = col;
            ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI*2); ctx.fill();
            ctx.strokeStyle = strokeColor;
            ctx.lineWidth = 5;
            ctx.stroke();
        }}

        window.hudDraw = function(ctx, width, height) {{
            ctx.save();
            // Use larger font for 1080p recording
            ctx.font = "900 72px 'Courier New', Courier, monospace";
            ctx.textAlign = "center";
            ctx.textBaseline = "middle";
            ctx.lineJoin = "round";
            
            let text = "{title}".toUpperCase();
            let textY = 120;
            
            // Hard pixel shadow (thick and slightly offset)
            ctx.lineWidth = 14;
            ctx.strokeStyle = strokeColor;
            ctx.strokeText(text, width/2 + 8, textY + 8);
            ctx.fillStyle = strokeColor;
            ctx.fillText(text, width/2 + 8, textY + 8);
            
            // Main text outline
            ctx.lineWidth = 14;
            ctx.strokeStyle = strokeColor;
            ctx.strokeText(text, width/2, textY);
            
            // Main text fill
            ctx.fillStyle = color1;
            ctx.fillText(text, width/2, textY);
            
            // Inner highlight
            ctx.fillStyle = bgColor;
            ctx.fillText(text, width/2 - 4, textY - 4);
            
            ctx.restore();
        }};

        function renderScene() {{
            drawRetroBg();
            ctx.save();
            {draw_js}
            ctx.restore();
            
            if (window.hudDraw) window.hudDraw(ctx, W, H);
        }}

        function loop() {{
            renderScene();
            requestAnimationFrame(loop);
        }}

        function init() {{
            {setup_js}
            requestAnimationFrame(loop);
        }}

        init();
        if (window.HUD) window.HUD.init('{num}', '{title}');
        if (window.initRecordingStudio) window.initRecordingStudio(canvas);
    </script>
</body>
</html>
"""

simulations = [
    {
        "num": "01", "file": "01_ball_percussion_v3.html", "title": "Ball Percussion",
        "c1": "#FC3A52", "c2": "#08D9D6", "c3": "#F9B208", 
        "setup": """
            let count = 10;
            let gap = 90;
            let startX = W/2 - (count-1)*gap/2;
            for(let i=0; i<count; i++) {
                elements.push({ 
                    x: startX + i*gap, y: H/2 + 200, 
                    ballY: H/2 - 400, active: 0, 
                    c: i%3==0?color1:(i%3==1?color2:color3) 
                });
            }
            anime({
                targets: elements,
                ballY: H/2 + 200,
                active: [0, 1, 0],
                delay: anime.stagger(150),
                easing: 'easeInOutSine',
                duration: 600,
                loop: true,
                direction: 'alternate'
            });
        """,
        "draw": """
            elements.forEach(el => {
                // Pad
                let padW = 70; let padH = 20;
                drawFlatRect(el.x - padW/2, el.y, padW, padH, el.active > 0.5 ? '#fff' : strokeColor);
                
                // Ball
                drawFlatCircle(el.x, el.ballY, 30, el.c);
                
                // Connecting line if active
                if(el.active > 0.1) {
                    ctx.beginPath(); ctx.moveTo(el.x, el.y); ctx.lineTo(el.x, el.ballY);
                    ctx.strokeStyle = el.c; ctx.lineWidth = 4 * el.active; ctx.stroke();
                }
            });
        """
    },
    {
        "num": "02", "file": "02_grid_drops_v3.html", "title": "Grid Drops",
        "c1": "#E84545", "c2": "#903749", "c3": "#2B2E4A", # Crimson / Deep Purple
        "setup": """
            let cols = 10, rows = 14;
            let startX = W/2 - (cols*80)/2; // perfectly centered horizontally
            let startY = H/2 - (rows*80)/2; // perfectly centered vertically
            for(let r=0; r<rows; r++){
                for(let c=0; c<cols; c++){
                    elements.push({ x: startX + c*80, y: -200 - Math.random()*500, targetY: startY + r*80, scale: 1, c: (r+c)%3===0?color1:((r+c)%3===1?color2:color3) });
                }
            }
            anime({
                targets: elements, y: el => el.targetY, delay: anime.stagger(20, {grid: [10, 14], from: 'center'}),
                easing: 'easeOutElastic(1, .5)', duration: 1500, loop: true, direction: 'alternate', endDelay: 1000
            });
            anime({
                targets: elements, scale: [{value:0.5, duration:0}, {value:1, duration: 1500, delay: anime.stagger(20, {grid: [10, 14], from: 'center'})}], loop: true, direction: 'alternate', endDelay: 1000
            });
        """,
        "draw": """
            elements.forEach(el => {
                let sz = 70 * el.scale;
                let off = (70 - sz)/2;
                drawFlatRect(el.x + off, el.y + off, sz, sz, el.c);
            });
        """
    },
    {
        "num": "03", "file": "03_marble_infinity_v3.html", "title": "Marble Infinity",
        "c1": "#00B8A9", "c2": "#F8F3D4", "c3": "#F6416C", 
        "setup": """
            let count = 20;
            for(let i=0; i<count; i++) {
                elements.push({ t: i/count, r: 35, c: i%2?color1:color3 });
            }
            anime({
                targets: elements,
                t: '+=1',
                easing: 'linear',
                duration: 4000,
                loop: true
            });
        """,
        "draw": """
            ctx.translate(W/2, H/2);
            // Draw track
            ctx.beginPath();
            for(let i=0; i<=100; i++) {
                let a = i/100 * Math.PI * 2;
                let scale = 400;
                let x = Math.sin(a) * scale;
                let y = Math.sin(a) * Math.cos(a) * scale * 0.8;
                if(i==0) ctx.moveTo(x,y); else ctx.lineTo(x,y);
            }
            ctx.strokeStyle = strokeColor; ctx.lineWidth = 100; ctx.lineCap = 'round'; ctx.stroke();
            ctx.strokeStyle = color2; ctx.lineWidth = 80; ctx.stroke();
            
            elements.forEach(el => {
                let a = el.t * Math.PI * 2;
                let scale = 400;
                let x = Math.sin(a) * scale;
                let y = Math.sin(a) * Math.cos(a) * scale * 0.8;
                drawFlatCircle(x, y, el.r, el.c);
            });
        """
    },
    {
        "num": "04", "file": "04_elastic_balls_v3.html", "title": "Elastic Pyramid",
        "c1": "#F2A384", "c2": "#D94254", "c3": "#5D2B46", # Dusk Palette 
        "setup": """
            let pyRows = 12;
            let totalH = pyRows*60;
            let startY = H/2 + totalH/2; // Ground perfectly below center
            for(let r=0; r<pyRows; r++){
                let count = pyRows - r;
                let startX = W/2 - (count*70)/2 + 35;
                for(let c=0; c<count; c++) {
                    elements.push({ x: startX + c*70, y: -100 - Math.random()*300, targetY: startY - r*60, r: 30, c: r%2?color1:color2 });
                }
            }
            anime({
                targets: elements, y: el => el.targetY, delay: anime.stagger(30),
                easing: 'easeOutBounce', duration: 2000, loop: true, direction: 'alternate', endDelay: 2000
            });
        """,
        "draw": """
            elements.forEach(el => { drawFlatCircle(el.x, el.y, el.r, el.c); });
        """
    },
    {
        "num": "05", "file": "05_expanding_hexagons_v3.html", "title": "Expanding Hexagons",
        "c1": "#6A2C70", "c2": "#B83B5E", "c3": "#F08A5D", # Sunset / Purple
        "setup": """
            let rad = 50; let h = rad * Math.sqrt(3);
            let cols = 12, rows = 20;
            let startX = W/2 - (cols * rad * 1.5)/2 + rad/2;
            let startY = H/2 - (rows * h)/2;
            for(let r=0; r<rows; r++){
                for(let c=0; c<cols; c++){
                    let x = startX + c * rad * 1.5;
                    let y = startY + r * h + (c%2)*h/2;
                    elements.push({ x, y, scale: 0.1, r: rad-5, c: (r+c)%3===0?color1:(c%2?color2:color3) });
                }
            }
            anime({
                targets: elements, scale: [0.1, 1], delay: anime.stagger(50, {grid: [12, 20], from: 'center'}),
                easing: 'easeInOutSine', duration: 1000, loop: true, direction: 'alternate'
            });
        """,
        "draw": """
            elements.forEach(el => {
                ctx.save(); ctx.translate(el.x, el.y); ctx.scale(el.scale, el.scale);
                ctx.beginPath();
                for(let s=0; s<=6; s++){
                    let a = s * Math.PI/3; let px = Math.cos(a)*el.r; let py = Math.sin(a)*el.r;
                    if(s===0) ctx.moveTo(px,py); else ctx.lineTo(px,py);
                }
                ctx.fillStyle = strokeColor;
                ctx.save(); ctx.translate(6,6); ctx.fill(); ctx.restore();
                ctx.fillStyle = el.c; ctx.fill();
                ctx.strokeStyle = strokeColor; ctx.lineWidth = 4; ctx.stroke();
                ctx.restore();
            });
        """
    },
    {
        "num": "06", "file": "06_ripple_pulse_v3.html", "title": "Ripple Pulse",
        "c1": "#3F72AF", "c2": "#112D4E", "c3": "#DBE2EF", 
        "setup": """
            let rings = 8;
            for(let i=0; i<rings; i++) {
                let radius = 150 + i*140;
                let dotCount = 8 + i*6;
                for(let d=0; d<dotCount; d++) {
                    elements.push({ 
                        a: d*Math.PI*2/dotCount, 
                        r: radius, 
                        scale: 1, 
                        c: i%2?color1:color3,
                        dist: i
                    });
                }
            }
            anime({
                targets: elements,
                scale: [1, 1.8, 1],
                delay: (el) => el.dist * 200,
                easing: 'easeInOutSine',
                duration: 1200,
                loop: true
            });
        """,
        "draw": """
            ctx.translate(W/2, H/2);
            drawFlatCircle(0, 0, 80, color2);
            elements.forEach(el => {
                let px = Math.cos(el.a) * el.r;
                let py = Math.sin(el.a) * el.r;
                drawFlatCircle(px, py, 25 * el.scale, el.c);
            });
        """
    },
    {
        "num": "07", "file": "07_magnetic_orbit_v3.html", "title": "Magnetic Orbit",
        "c1": "#FF6F3C", "c2": "#FFC93C", "c3": "#155263", 
        "setup": """
            let count = 40;
            for(let i=0; i<count; i++) {
                elements.push({ 
                    angle: Math.random()*Math.PI*2, 
                    radius: 200 + Math.random()*600, 
                    c: i%3==0?color1:(i%2?color2:color3) 
                });
            }
            anime({
                targets: elements,
                angle: (el) => el.angle + Math.PI*2,
                radius: [
                    {value: 100, duration: 2000, easing: 'easeInOutQuad'},
                    {value: 800, duration: 2000, easing: 'easeInOutQuad'}
                ],
                easing: 'linear',
                duration: 4000,
                loop: true
            });
        """,
        "draw": """
            ctx.translate(W/2, H/2);
            drawFlatCircle(0, 0, 60, strokeColor);
            elements.forEach(el => {
                let px = Math.cos(el.angle) * el.radius;
                let py = Math.sin(el.angle) * el.radius;
                drawFlatCircle(px, py, 25, el.c);
                
                ctx.beginPath(); ctx.moveTo(0,0); ctx.lineTo(px,py);
                ctx.strokeStyle = el.c + "33"; ctx.lineWidth = 2; ctx.stroke();
            });
        """
    },
    {
        "num": "08", "file": "08_orbiting_rings_v3.html", "title": "Orbiting Rings",
        "c1": "#EE6F57", "c2": "#CB333B", "c3": "#1F3C88", # Americana Retro
        "setup": """
            for(let i=0; i<8; i++) {
                elements.push({ rx: 300 - i*30, ry: 100 + i*20, rotZ: 0, c: i%2?color1:color3 });
            }
            anime({
                targets: elements, rotZ: Math.PI, delay: anime.stagger(200),
                easing: 'easeInOutSine', duration: 3000, loop: true, direction: 'alternate'
            });
        """,
        "draw": """
            ctx.translate(W/2, H/2); // Centered exactly
            elements.forEach(el => {
                ctx.save();
                ctx.rotate(el.rotZ);
                
                // Draw thick ellipse
                ctx.beginPath();
                ctx.ellipse(0, 0, el.rx, el.ry, 0, 0, Math.PI*2);
                ctx.lineWidth = 20; ctx.strokeStyle = strokeColor;
                ctx.translate(8,8); ctx.stroke(); // shadow
                ctx.translate(-8,-8);
                ctx.strokeStyle = el.c; ctx.stroke();
                
                // Thick border over the stroke
                ctx.lineWidth = 4; ctx.strokeStyle = strokeColor;
                ctx.beginPath(); ctx.ellipse(0, 0, el.rx + 10, el.ry + 10, 0, 0, Math.PI*2); ctx.stroke();
                ctx.beginPath(); ctx.ellipse(0, 0, Math.abs(el.rx - 10), Math.abs(el.ry - 10), 0, 0, Math.PI*2); ctx.stroke();
                ctx.restore();
            });
        """
    },
    {
        "num": "09", "file": "09_color_fill_grid_v3.html", "title": "Color Fill Grid",
        "c1": "#00B8A9", "c2": "#F8F3D4", "c3": "#F6416C", # Watermelon
        "setup": """
            let cols = 11, rows = 19;
            let startX = W/2 - (cols*80)/2 + 2.5;
            let startY = H/2 - (rows*80)/2 + 2.5; 
            for(let r=0; r<rows; r++){
                for(let c=0; c<cols; c++){
                    elements.push({ x: startX + c*80, y: startY + r*80, fillScale: 0, c: (c+r)%3==0?color1:(c%2?color2:color3) });
                }
            }
            anime({
                targets: elements, fillScale: 1, delay: anime.stagger(40, {grid: [11, 19], from: 'first'}),
                easing: 'easeInOutQuad', duration: 800, loop: true, direction: 'alternate', endDelay: 1000
            });
        """,
        "draw": """
            elements.forEach(el => {
                // outer box
                ctx.strokeStyle = strokeColor; ctx.lineWidth = 4;
                ctx.strokeRect(el.x, el.y, 75, 75);
                // inner fill
                if (el.fillScale > 0) {
                    let s = 75 * el.fillScale;
                    let o = (75 - s)/2;
                    ctx.fillStyle = strokeColor; ctx.fillRect(el.x+o+6, el.y+o+6, s, s);
                    ctx.fillStyle = el.c; ctx.fillRect(el.x+o, el.y+o, s, s);
                    ctx.strokeRect(el.x+o, el.y+o, s, s);
                }
            });
        """
    },
    {
        "num": "10", "file": "10_sliding_puzzle_v3.html", "title": "Sliding Puzzle",
        "c1": "#E84545", "c2": "#903749", "c3": "#2B2E4A", # Crimson / Deep Purple
        "setup": """
            let size = 150;
            let startX = W/2 - size*1.5;
            let startY = H/2 - size*1.5; // Centered
            // Target grid
            let targets = [];
            for(let r=0; r<3; r++) {
                for(let c=0; c<3; c++) {
                    targets.push({x: startX + c*size, y: startY + r*size});
                }
            }
            // Scrambled start
            for(let i=0; i<9; i++) {
                elements.push({ 
                    x: Math.random()*W*0.6 + 100, 
                    y: Math.random()*H*0.4 + 200, 
                    targetX: targets[i].x, targetY: targets[i].y, 
                    rot: Math.random()*Math.PI, 
                    c: i%3==0?color1:(i%2?color2:color3) 
                });
            }
            anime({
                targets: elements, x: el => el.targetX, y: el => el.targetY, rot: 0,
                delay: anime.stagger(150), easing: 'easeOutElastic(1, .8)', duration: 1500, loop: true, direction: 'alternate', endDelay: 2000
            });
        """,
        "draw": """
            elements.forEach((el, i) => {
                ctx.save();
                ctx.translate(el.x + 75, el.y + 75);
                ctx.rotate(el.rot);
                drawFlatRect(-70, -70, 140, 140, el.c);
                ctx.restore();
            });
        """
    },
    {
        "num": "11", "file": "11_sorting_bars_v3.html", "title": "Sorting Bars",
        "c1": "#6A2C70", "c2": "#B83B5E", "c3": "#F08A5D", # Sunset / Purple
        "setup": """
            let count = 12; let barW = 60; 
            let startX = W/2 - ((count * (barW+15)) - 15) / 2; // Centered exactly
            for(let i=0; i<count; i++) {
                let h = 100 + Math.random()*400;
                elements.push({ id: i, startX: startX + i*(barW+15), x: startX + i*(barW+15), h: h, targetX: 0, c: i%2?color1:color3 });
            }
            // Sort elements by height to find targets
            let sorted = [...elements].sort((a,b) => a.h - b.h);
            sorted.forEach((el, index) => {
                elements.find(e => e.id === el.id).targetX = startX + index*(barW+15);
            });

            anime({
                targets: elements, x: el => el.targetX, delay: anime.stagger(100),
                easing: 'easeInOutBack', duration: 1200, loop: true, direction: 'alternate', endDelay: 2000
            });
        """,
        "draw": """
            let baseY = H/2 + 300; // Still keep on lower half for physics grounded feel
            elements.forEach(el => {
                drawFlatRect(el.x, baseY - el.h, 60, el.h, el.c);
            });
            // draw base line centered
            ctx.fillStyle = strokeColor; ctx.fillRect(W/2 - 400, baseY+8, 800, 20);
        """
    },
    {
        "num": "12", "file": "12_sine_wave_dots_v3.html", "title": "Sine Wave Dots",
        "c1": "#3F72AF", "c2": "#112D4E", "c3": "#DBE2EF", # Cool Blue
        "setup": """
            let count = 30; let spacing = 30;
            let startX = W/2 - (count*spacing)/2; // Center horizontally
            for(let i=0; i<count; i++) {
                elements.push({ x: startX + i*spacing, y: H/2, offset: 0, r: 15, c: i%3==0?color1:(i%2?color2:color3) });
            }
            anime({
                targets: elements, offset: 400, delay: anime.stagger(50),
                easing: 'easeInOutSine', duration: 1000, loop: true, direction: 'alternate'
            });
        """,
        "draw": """
            ctx.beginPath();
            elements.forEach((el, i) => {
                let py = el.y + el.offset * (i%2==0 ? 1 : -1);
                if (i===0) ctx.moveTo(el.x, py); else ctx.lineTo(el.x, py);
            });
            ctx.strokeStyle = strokeColor; ctx.lineWidth = 10; ctx.save(); ctx.translate(8,8); ctx.stroke(); ctx.restore(); // shadow
            ctx.strokeStyle = '#fff'; ctx.lineWidth = 4; ctx.stroke();
            
            elements.forEach((el, i) => {
                let py = el.y + el.offset * (i%2==0 ? 1 : -1);
                drawFlatCircle(el.x, py, el.r, el.c);
            });
        """
    },
    {
        "num": "13", "file": "13_spiral_draw_v3.html", "title": "Spiral Draw",
        "c1": "#EE6F57", "c2": "#CB333B", "c3": "#1F3C88", # Americana Retro
        "setup": """
            let count = 60;
            for(let i=0; i<count; i++) {
                elements.push({ i: i, scale: 0, c: i%2?color1:color3 });
            }
            anime({
                targets: elements, scale: 1, delay: anime.stagger(40),
                easing: 'easeOutElastic(1, .6)', duration: 1000, loop: true, direction: 'alternate', endDelay: 2000
            });
        """,
        "draw": """
            let cx = W/2, cy = H/2; // Centered
            elements.forEach(el => {
                if (el.scale > 0.01) {
                    let t = el.i * 0.4;
                    let r = el.i * 6;
                    let px = cx + Math.cos(t)*r;
                    let py = cy + Math.sin(t)*r;
                    drawFlatCircle(px, py, 25 * el.scale, el.c);
                }
            });
        """
    },
    {
        "num": "14", "file": "14_stair_bounce_v3.html", "title": "Stair Bounce",
        "c1": "#393E46", "c2": "#00ADB5", "c3": "#EEEEEE", 
        "setup": """
            let stepCount = 12;
            for(let i=0; i<stepCount; i++) {
                elements.push({ 
                    step: i, 
                    ballY: 0, 
                    ballX: 0,
                    bounce: 0
                });
            }
            anime({
                targets: elements,
                bounce: 1,
                delay: anime.stagger(200),
                easing: 'easeInOutSine',
                duration: 800,
                loop: true,
                direction: 'alternate'
            });
        """,
        "draw": """
            let stepW = 100; let stepH = 100;
            let startX = W/2 - 500;
            let startY = H/2 + 400;
            
            for(let i=0; i<12; i++) {
                let x = startX + i*stepW;
                let y = startY - i*stepH;
                drawFlatRect(x, y, stepW, H-y, i%2?color1:color2);
            }
            
            elements.forEach(el => {
                let i = el.step;
                let x = startX + i*stepW + stepW/2;
                let y = startY - i*stepH - 40 - (el.bounce * 150);
                drawFlatCircle(x, y, 30, color3);
            });
        """
    },
    {
        "num": "15", "file": "15_geometric_flower_v3.html", "title": "Geometric Flower",
        "c1": "#FF6F3C", "c2": "#FFC93C", "c3": "#155263", # Spice
        "setup": """
            let petals = 12;
            for(let i=0; i<petals; i++) {
                elements.push({ a: i * Math.PI*2/petals, r: 0, scale: 0, c: i%2?color1:color3 });
            }
            anime({
                targets: elements, r: 250, scale: 1, delay: anime.stagger(100),
                easing: 'easeOutBack', duration: 1500, loop: true, direction: 'alternate', endDelay: 2000
            });
        """,
        "draw": """
            ctx.translate(W/2, H/2); // Centered exactly
            elements.forEach(el => {
                if(el.scale > 0.01) {
                    ctx.save();
                    ctx.rotate(el.a);
                    ctx.translate(el.r, 0);
                    ctx.rotate(el.a * el.scale); // spin while growing
                    let size = 100 * el.scale;
                    drawFlatRect(-size/2, -size/2, size, size, el.c);
                    ctx.restore();
                }
            });
            drawFlatCircle(0, 0, 50, color2);
        """
    }
]

for sim in simulations:
    html = html_template.format(
        num=sim["num"],
        title=sim["title"],
        color1=sim["c1"],
        color2=sim["c2"],
        color3=sim["c3"],
        setup_js=sim["setup"],
        draw_js=sim["draw"]
    )
    with open(os.path.join(base_dir, sim["file"]), "w") as f:
        f.write(html)

print("Generated 15 simulation files.")
