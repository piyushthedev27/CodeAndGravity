import os

template = """<!DOCTYPE html>
<html lang="en">

<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        body {{
            background: #F0F7FF;
            display: flex;
            justify-content: center;
            align-items: center;
            width: 100vw;
            height: 100vh;
            overflow: hidden;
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
        const VERSION = 'v1';

        const STYLE = {{
            v1: {{ strokeW: 5, shadowX: 8, shadowY: 8, shadowOpacity: 1.0, shadowColor: '#1A1A2E', strokeColor: '#1A1A2E' }},
            v2: {{ strokeW: 2, shadowX: 4, shadowY: 4, shadowOpacity: 0.15, shadowColor: '#000', strokeColor: '#0D0D0D' }},
            v3: {{ strokeW: 3, shadowX: 6, shadowY: 4, shadowOpacity: 0.18, shadowColor: '#3D2B1F', strokeColor: '#3D2B1F' }},
            v4: {{ strokeW: 7, shadowX: 10, shadowY: 10, shadowOpacity: 1.0, shadowColor: '#000000', strokeColor: '#000000' }},
        }}[VERSION];

        // == COLOR VARIABLES ==
        const color1 = "#D62828";
        const color2 = "#457B9D";
        const color3 = "#F4A261";
        const bgColor = "#F0F7FF";

        // == MATTER.JS SETUP ==
        const Engine = Matter.Engine,
            Render = Matter.Render,
            Runner = Matter.Runner,
            Bodies = Matter.Bodies,
            Composite = Matter.Composite,
            Body = Matter.Body,
            Constraint = Matter.Constraint,
            Composites = Matter.Composites,
            Vector = Matter.Vector;

        const engine = Engine.create();
        engine.gravity.y = 1;

        // == SHAPE DRAWING FUNCTIONS ==
        function drawFlatCircle(x, y, r, col) {{
            ctx.fillStyle = STYLE.strokeColor;
            ctx.beginPath(); ctx.arc(x + 8, y + 8, r, 0, Math.PI * 2); ctx.fill();
            ctx.fillStyle = col;
            ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill();
            ctx.strokeStyle = STYLE.strokeColor;
            ctx.lineWidth = STYLE.strokeW;
            ctx.stroke();
        }}

        function drawShape(body, col) {{
            if (!body.parts || body.parts.length <= 1) return;
            ctx.fillStyle = STYLE.strokeColor;
            ctx.beginPath();
            let first = true;
            for (let j = 1; j < body.parts.length; j++) {{
                const part = body.parts[j];
                for (let i = 0; i < part.vertices.length; i++) {{
                    const v = part.vertices[i];
                    if (first && i===0) ctx.moveTo(v.x + 8, v.y + 8);
                    else ctx.lineTo(v.x + 8, v.y + 8);
                }}
            }}
            ctx.closePath();
            ctx.fill();

            ctx.fillStyle = col || body.plugin?.color || color2;
            ctx.beginPath();
            first = true;
            for (let j = 1; j < body.parts.length; j++) {{
                const part = body.parts[j];
                for (let i = 0; i < part.vertices.length; i++) {{
                    const v = part.vertices[i];
                    if (first && i===0) ctx.moveTo(v.x, v.y);
                    else ctx.lineTo(v.x, v.y);
                }}
            }}
            ctx.closePath();
            ctx.fill();
            ctx.strokeStyle = STYLE.strokeColor;
            ctx.lineWidth = STYLE.strokeW;
            ctx.stroke();
        }}
        
        function drawPoly(x, y, sides, r, angle, col) {{
            ctx.save();
            ctx.translate(x, y);
            ctx.rotate(angle);
            // Shadow
            ctx.fillStyle = STYLE.strokeColor;
            ctx.beginPath();
            for (let i = 0; i < sides; i++) {{
                const ax = 8 + r * Math.cos(i * 2 * Math.PI / sides);
                const ay = 8 + r * Math.sin(i * 2 * Math.PI / sides);
                if (i === 0) ctx.moveTo(ax, ay); else ctx.lineTo(ax, ay);
            }}
            ctx.closePath();
            ctx.fill();
            // Foreground
            ctx.fillStyle = col;
            ctx.beginPath();
            for (let i = 0; i < sides; i++) {{
                const ax = r * Math.cos(i * 2 * Math.PI / sides);
                const ay = r * Math.sin(i * 2 * Math.PI / sides);
                if (i === 0) ctx.moveTo(ax, ay); else ctx.lineTo(ax, ay);
            }}
            ctx.closePath();
            ctx.fill();
            ctx.strokeStyle = STYLE.strokeColor;
            ctx.lineWidth = STYLE.strokeW;
            ctx.stroke();
            ctx.restore();
        }}

        // == BACKGROUND FUNCTION ==
        function drawRetroBg() {{
            ctx.fillStyle = bgColor; ctx.fillRect(0, 0, W, H);
            ctx.strokeStyle = "rgba(0,0,0,0.05)"; ctx.lineWidth = 2;

            for (let r = 80; r < W + H; r += 80) {{
                ctx.beginPath(); ctx.arc(W / 2, H / 2, r, 0, Math.PI * 2); ctx.stroke();
            }}
            // Border
            ctx.strokeStyle = STYLE.strokeColor;
            ctx.lineWidth = 20;
            ctx.strokeRect(10, 10, W - 20, H - 20);
        }}

        // == HUD TITLE ==
        window.hudDraw = function (ctx, width, height) {{
            ctx.save();
            ctx.font = "900 72px 'Courier New', Courier, monospace";
            ctx.textAlign = "center";
            ctx.textBaseline = "middle";
            ctx.lineJoin = "round";
            let text = "{title}".toUpperCase();
            let textY = 120;

            ctx.fillStyle = STYLE.strokeColor;
            ctx.fillText(text, width / 2 + 8, textY + 8);

            ctx.lineWidth = 14;
            ctx.strokeStyle = STYLE.strokeColor;
            ctx.strokeText(text, width / 2, textY);

            ctx.fillStyle = color1;
            ctx.fillText(text, width / 2, textY);

            ctx.fillStyle = bgColor;
            ctx.fillText(text, width / 2 - 4, textY - 4);

            ctx.restore();
        }};

        // == CUSTOM LOGIC ==
{custom_logic}

        if (window.HUD) window.HUD.init('{index}', '{title}');
        if (window.initRecordingStudio) window.initRecordingStudio(canvas);
    </script>
</body>

</html>
"""

simulations = [
    {
        "index": "16",
        "title": "Chain Wrecking Ball",
        "filename": "16_chain_wrecking_ball_v1.html",
        "custom_logic": """
        let shapes = [];
        let particles = [];
        
        function createParticles(x, y, color) {
            for (let i = 0; i < 6; i++) {
                particles.push({
                    x: x, y: y,
                    vx: (Math.random() - 0.5) * 10,
                    vy: (Math.random() - 0.5) * 10,
                    life: 1.0,
                    color: color
                });
            }
        }

        function renderScene() {
            drawRetroBg();
            ctx.save();
            
            // Draw particles
            for (let i = particles.length - 1; i >= 0; i--) {
                let p = particles[i];
                p.x += p.vx; p.y += p.vy;
                p.life -= 0.05;
                if (p.life <= 0) {
                    particles.splice(i, 1);
                    continue;
                }
                ctx.globalAlpha = p.life;
                drawFlatCircle(p.x, p.y, 6, p.color);
                ctx.globalAlpha = 1.0;
            }

            // Draw constraints
            ctx.strokeStyle = STYLE.strokeColor;
            ctx.lineWidth = STYLE.strokeW;
            ctx.beginPath();
            Composite.allConstraints(engine.world).forEach(c => {
                if (c.bodyA && c.bodyB) {
                    ctx.moveTo(c.bodyA.position.x + c.pointA.x, c.bodyA.position.y + c.pointA.y);
                    ctx.lineTo(c.bodyB.position.x + c.pointB.x, c.bodyB.position.y + c.pointB.y);
                } else if (c.bodyA) {
                    ctx.moveTo(c.bodyA.position.x + c.pointA.x, c.bodyA.position.y + c.pointA.y);
                    ctx.lineTo(c.pointB.x, c.pointB.y);
                }
            });
            ctx.stroke();

            // Draw bodies
            Composite.allBodies(engine.world).forEach(b => {
                if (b.circleRadius) {
                    drawFlatCircle(b.position.x, b.position.y, b.circleRadius, b.plugin.color || color1);
                } else {
                    drawShape(b, b.plugin.color);
                }
            });

            ctx.restore();
            if (window.hudDraw) window.hudDraw(ctx, W, H);
            Engine.update(engine, 1000 / 60);
        }

        function loop() {
            renderScene();
            requestAnimationFrame(loop);
        }

        function init() {
            const ground = Bodies.rectangle(W/2, H-100, W, 200, { isStatic: true, plugin: { color: color2 } });
            Composite.add(engine.world, ground);

            // Wrecking ball chain
            const group = Body.nextGroup(true);
            const chain = Composites.stack(W/2 - 200, 200, 1, 8, 0, 0, function(x, y) {
                return Bodies.rectangle(x, y, 20, 50, { collisionFilter: { group: group }, plugin: {color:color3} });
            });
            Composites.chain(chain, 0, 0.5, 0, -0.5, { stiffness: 1, length: 0 });
            
            Composite.add(chain, Constraint.create({
                bodyB: chain.bodies[0],
                pointB: { x: 0, y: -25 },
                pointA: { x: W/2 - 200, y: 100 },
                stiffness: 1
            }));

            const ball = Bodies.circle(W/2 - 200, 600, 80, { density: 0.1, plugin: {color: color1} });
            Composite.add(engine.world, [chain, ball, Constraint.create({
                bodyA: chain.bodies[chain.bodies.length - 1],
                bodyB: ball,
                pointA: { x: 0, y: 25 },
                stiffness: 1
            })]);

            // pull ball back
            Body.setPosition(ball, {x: 100, y: 300});

            // stack
            const stack = Composites.stack(W/2 + 100, H-400, 6, 6, 0, 0, function(x, y) {
                return Bodies.rectangle(x, y, 40, 40, { plugin: { color: color2 } });
            });
            Composite.add(engine.world, stack);

            Matter.Events.on(engine, 'collisionStart', function(event) {
                if (window.playSound && event.pairs.length > 0) window.playSound('hit');
                event.pairs.forEach(pair => {
                    if (pair.bodyA === ball || pair.bodyB === ball) {
                        createParticles(ball.position.x, ball.position.y, color1);
                    }
                });
            });

            requestAnimationFrame(loop);
        }
        init();
        """
    },
    {
        "index": "17",
        "title": "Pinball Bumpers",
        "filename": "17_pinball_bumpers_v1.html",
        "custom_logic": """
        let balls = [];

        function renderScene() {
            drawRetroBg();
            ctx.save();
            
            Composite.allBodies(engine.world).forEach(b => {
                if (b.circleRadius) {
                    drawFlatCircle(b.position.x, b.position.y, b.circleRadius, b.plugin.color || color1);
                } else {
                    drawShape(b, b.plugin.color);
                }
            });

            for (let i = balls.length - 1; i >= 0; i--) {
                if (balls[i].position.y > H + 100) {
                    Composite.remove(engine.world, balls[i]);
                    balls.splice(i, 1);
                }
            }

            ctx.restore();
            if (window.hudDraw) window.hudDraw(ctx, W, H);
            Engine.update(engine, 1000 / 60);
        }

        function loop() {
            renderScene();
            requestAnimationFrame(loop);
        }

        function spawn() {
            let b = Bodies.circle(W/2 + (Math.random()-0.5)*200, -50, 25, {
                restitution: 0.9, friction: 0, density:0.01, plugin: {color:color1}
            });
            balls.push(b);
            Composite.add(engine.world, b);
        }

        function init() {
            for(let i=0; i<6; i++) {
                for(let j=0; j<8; j++) {
                    let off = (i%2===0) ? 0 : 60;
                    let x = 200 + j*120 + off;
                    let y = 400 + i*150;
                    if (x < W - 100) {
                        Composite.add(engine.world, Bodies.circle(x, y, 30, {isStatic:true, restitution:1.2, plugin:{color:color3}}));
                    }
                }
            }
            
            let walls = [
                Bodies.rectangle(0, H/2, 100, H, {isStatic:true, plugin:{color:color2}}),
                Bodies.rectangle(W, H/2, 100, H, {isStatic:true, plugin:{color:color2}})
            ];
            Composite.add(engine.world, walls);

            setInterval(spawn, 1000);

            Matter.Events.on(engine, 'collisionStart', function(event) {
                if (window.playSound) window.playSound('hit');
            });

            requestAnimationFrame(loop);
        }
        init();
        """
    },
    {
        "index": "18",
        "title": "Domino Cascade",
        "filename": "18_domino_cascade_v1.html",
        "custom_logic": """
        function renderScene() {
            drawRetroBg();
            ctx.save();
            Composite.allBodies(engine.world).forEach(b => {
                if (b.circleRadius) drawFlatCircle(b.position.x, b.position.y, b.circleRadius, b.plugin.color);
                else drawShape(b, b.plugin.color);
            });
            ctx.restore();
            if (window.hudDraw) window.hudDraw(ctx, W, H);
            Engine.update(engine, 1000 / 60);
        }

        function loop() {
            renderScene();
            requestAnimationFrame(loop);
        }

        function init() {
            const ground = Bodies.rectangle(W/2, H-100, W, 200, { isStatic: true, plugin: { color: color2 } });
            Composite.add(engine.world, ground);

            for (let i=0; i<15; i++) {
                let d = Bodies.rectangle(150 + i*55, H-250, 15, 100, { restitution: 0.1, friction: 0.5, plugin:{color:color3} });
                Composite.add(engine.world, d);
            }
            // push the first one
            let trigger = Bodies.circle(50, H-400, 30, {density: 0.1, plugin:{color:color1}});
            Body.setVelocity(trigger, {x: 10, y: 0});
            Composite.add(engine.world, trigger);

            Matter.Events.on(engine, 'collisionStart', function() {
                if (window.playSound) window.playSound('click');
            });
            requestAnimationFrame(loop);
        }
        init();
        """
    },
    {
        "index": "19",
        "title": "Seesaw Balance",
        "filename": "19_seesaw_balance_v1.html",
        "custom_logic": """
        function renderScene() {
            drawRetroBg();
            ctx.save();
            Composite.allBodies(engine.world).forEach(b => {
                if (b.circleRadius) drawFlatCircle(b.position.x, b.position.y, b.circleRadius, b.plugin.color);
                else drawShape(b, b.plugin.color);
            });
            ctx.restore();
            if (window.hudDraw) window.hudDraw(ctx, W, H);
            Engine.update(engine, 1000 / 60);
        }

        function loop() {
            renderScene();
            requestAnimationFrame(loop);
        }
        
        function spawn() {
            let x = Math.random() > 0.5 ? 200 : W-200;
            let b = Math.random() > 0.5 ? 
                Bodies.circle(x, -50, 20 + Math.random()*20, { plugin:{color:color1} }) :
                Bodies.rectangle(x, -50, 40+Math.random()*20, 40+Math.random()*20, { plugin:{color:color3} });
            Composite.add(engine.world, b);
        }

        function init() {
            const ground = Bodies.rectangle(W/2, H+50, W, 100, { isStatic: true, plugin: { color: color2 } });
            const pivot = Bodies.polygon(W/2, H-200, 3, 100, { isStatic: true, plugin: { color: color2 }});
            Body.setAngle(pivot, -Math.PI/2);
            
            const plank = Bodies.rectangle(W/2, H-300, 800, 40, { plugin: { color: color1 } });
            const constraint = Constraint.create({
                bodyA: plank,
                pointB: { x: W/2, y: H-300 },
                stiffness: 1,
                length: 0
            });

            Composite.add(engine.world, [ground, pivot, plank, constraint]);
            setInterval(spawn, 1500);

            Matter.Events.on(engine, 'collisionStart', function() {
                if (window.playSound) window.playSound('hit');
            });
            requestAnimationFrame(loop);
        }
        init();
        """
    },
    {
        "index": "20",
        "title": "Gear Machine",
        "filename": "20_gear_machine_v1.html",
        "custom_logic": """
        function renderScene() {
            drawRetroBg();
            ctx.save();
            ctx.strokeStyle = STYLE.strokeColor;
            ctx.lineWidth = STYLE.strokeW;
            ctx.beginPath();
            Composite.allConstraints(engine.world).forEach(c => {
                let ax = c.bodyA ? c.bodyA.position.x + c.pointA.x : c.pointA.x;
                let ay = c.bodyA ? c.bodyA.position.y + c.pointA.y : c.pointA.y;
                let bx = c.bodyB ? c.bodyB.position.x + c.pointB.x : c.pointB.x;
                let by = c.bodyB ? c.bodyB.position.y + c.pointB.y : c.pointB.y;
                ctx.moveTo(ax, ay); ctx.lineTo(bx, by);
            });
            ctx.stroke();

            Composite.allBodies(engine.world).forEach(b => {
                if (b.isStatic) {
                    drawShape(b, b.plugin.color || color2);
                } else if (b.circleRadius) {
                    drawFlatCircle(b.position.x, b.position.y, b.circleRadius, b.plugin.color);
                } else {
                    drawShape(b, b.plugin.color);
                }
            });
            ctx.restore();
            if (window.hudDraw) window.hudDraw(ctx, W, H);
            Engine.update(engine, 1000 / 60);
        }

        function loop() {
            renderScene();
            requestAnimationFrame(loop);
        }

        let g1, g2, g3;
        function createGear(x, y, sides, radius, color) {
            let parts = [ Bodies.circle(x, y, radius*0.8) ];
            for(let i=0; i<sides; i++) {
                let a=i*(2*Math.PI/sides);
                parts.push(Bodies.rectangle(x+Math.cos(a)*radius, y+Math.sin(a)*radius, 40, radius*0.5, {angle: a}));
            }
            let gear = Body.create({ parts: parts, frictionAir: 0, plugin:{color:color} });
            let pivot = Constraint.create({ bodyA: gear, pointB: { x: x, y: y }, stiffness: 1, length: 0 });
            Composite.add(engine.world, [gear, pivot]);
            return gear;
        }

        function init() {
            g1 = createGear(W/2 - 200, H/2 - 200, 8, 150, color1);
            g2 = createGear(W/2 + 100, H/2 - 100, 8, 150, color2);
            g3 = createGear(W/2 - 50, H/2 + 200, 8, 150, color3);
            
            // rotate first gear constantly
            Matter.Events.on(engine, 'beforeUpdate', function(event) {
                Body.setAngularVelocity(g1, 0.05);
            });

            // drop balls
            setInterval(() => {
                let drop_x = W/2 - 200 + (Math.random()*100);
                Composite.add(engine.world, Bodies.circle(drop_x, -50, 20, { plugin:{color:color1}}));
            }, 800);

            requestAnimationFrame(loop);
        }
        init();
        """
    },
    {
        "index": "21",
        "title": "Pyramid Collapse",
        "filename": "21_pyramid_collapse_v1.html",
        "custom_logic": """
        function renderScene() {
            drawRetroBg();
            ctx.save();
            Composite.allBodies(engine.world).forEach(b => {
                if (b.circleRadius) drawFlatCircle(b.position.x, b.position.y, b.circleRadius, b.plugin.color);
                else drawShape(b, b.plugin.color);
            });
            ctx.restore();
            if (window.hudDraw) window.hudDraw(ctx, W, H);
            Engine.update(engine, 1000 / 60);
        }

        function loop() {
            renderScene();
            requestAnimationFrame(loop);
        }

        function init() {
            const ground = Bodies.rectangle(W/2, H-100, W, 200, { isStatic: true, plugin: { color: color2 } });
            Composite.add(engine.world, ground);

            let pyramid = Composites.pyramid(200, H-600, 12, 12, 0, 0, function(x, y) {
                return Bodies.rectangle(x, y, 40, 40, { plugin: { color: Math.random()>0.5?color2:color3 } });
            });
            Composite.add(engine.world, pyramid);

            // launch ball
            setTimeout(() => {
                let ball = Bodies.circle(-100, H-400, 60, { density: 0.05, plugin:{color:color1} });
                Body.setVelocity(ball, {x: 35, y: -5});
                Composite.add(engine.world, ball);
            }, 1000);

            requestAnimationFrame(loop);
        }
        init();
        """
    },
    {
        "index": "22",
        "title": "Funnel Drop",
        "filename": "22_funnel_drop_v1.html",
        "custom_logic": """
        function renderScene() {
            drawRetroBg();
            ctx.save();
            Composite.allBodies(engine.world).forEach(b => {
                if (b.circleRadius) drawFlatCircle(b.position.x, b.position.y, b.circleRadius, b.plugin.color);
                else drawShape(b, b.plugin.color);
            });
            ctx.restore();
            if (window.hudDraw) window.hudDraw(ctx, W, H);
            Engine.update(engine, 1000 / 60);
        }

        function loop() {
            renderScene();
            requestAnimationFrame(loop);
        }

        function init() {
            const lWall = Bodies.rectangle(W/2 - 250, 600, 30, 800, { isStatic: true, angle: Math.PI/5, plugin: { color: color2 } });
            const rWall = Bodies.rectangle(W/2 + 250, 600, 30, 800, { isStatic: true, angle: -Math.PI/5, plugin: { color: color2 } });
            Composite.add(engine.world, [lWall, rWall]);

            let dropCount = 0;
            let iv = setInterval(() => {
                let c = Bodies.circle(W/2 + (Math.random()-0.5)*350, -100, 10 + Math.random()*10, {
                    restitution: 0.5, friction: 0.1, plugin:{color: Math.random()>0.5?color1:color3}
                });
                Composite.add(engine.world, c);
                dropCount++;
                if (dropCount > 250) clearInterval(iv);
            }, 40);

            requestAnimationFrame(loop);
        }
        init();
        """
    },
    {
        "index": "23",
        "title": "Elastic Web",
        "filename": "23_elastic_web_v1.html",
        "custom_logic": """
        function renderScene() {
            drawRetroBg();
            ctx.save();
            ctx.strokeStyle = STYLE.strokeColor;
            ctx.lineWidth = STYLE.strokeW;
            ctx.beginPath();
            Composite.allConstraints(engine.world).forEach(c => {
                try {
                    let ax = c.bodyA ? c.bodyA.position.x + c.pointA.x : c.pointA.x;
                    let ay = c.bodyA ? c.bodyA.position.y + c.pointA.y : c.pointA.y;
                    let bx = c.bodyB ? c.bodyB.position.x + c.pointB.x : c.pointB.x;
                    let by = c.bodyB ? c.bodyB.position.y + c.pointB.y : c.pointB.y;
                    ctx.moveTo(ax, ay); ctx.lineTo(bx, by);
                } catch(e) {}
            });
            ctx.stroke();

            Composite.allBodies(engine.world).forEach(b => {
                if (b.circleRadius) drawFlatCircle(b.position.x, b.position.y, b.circleRadius, b.plugin.color);
                else drawShape(b, b.plugin.color);
            });
            ctx.restore();
            if (window.hudDraw) window.hudDraw(ctx, W, H);
            Engine.update(engine, 1000 / 60);
        }

        function loop() {
            renderScene();
            requestAnimationFrame(loop);
        }

        function init() {
            const cols = 9, rows = 6;
            let group = Body.nextGroup(true);
            let particleOptions = { friction: 0.00001, collisionFilter: { group: group }, render: { visible: false }, plugin:{color:color2} };
            let softBody = Composites.stack(W/2 - 250, 400, cols, rows, 0, 0, function(x, y) {
                return Bodies.circle(x, y, 15, particleOptions);
            });
            Composites.mesh(softBody, cols, rows, false, { stiffness: 0.08 });
            
            // fix top corners
            softBody.bodies[0].isStatic = true;
            softBody.bodies[cols - 1].isStatic = true;
            softBody.bodies[(rows-1)*cols].isStatic = true;
            softBody.bodies[(rows-1)*cols + cols - 1].isStatic = true;

            Composite.add(engine.world, softBody);

            setInterval(()=> {
                let ball = Bodies.circle(W/2 + (Math.random()-0.5)*100, -100, 30+Math.random()*20, { density: 0.05, plugin:{color:color1}});
                Composite.add(engine.world, ball);
            }, 3000);

            requestAnimationFrame(loop);
        }
        init();
        """
    },
    {
        "index": "24",
        "title": "Yo-Yo Wrap",
        "filename": "24_yo_yo_wrap_v1.html",
        "custom_logic": """
        function renderScene() {
            drawRetroBg();
            ctx.save();
            ctx.strokeStyle = STYLE.strokeColor;
            ctx.lineWidth = STYLE.strokeW;
            ctx.beginPath();
            Composite.allConstraints(engine.world).forEach(c => {
                let ax = c.bodyA ? c.bodyA.position.x + c.pointA.x : c.pointA.x;
                let ay = c.bodyA ? c.bodyA.position.y + c.pointA.y : c.pointA.y;
                let bx = c.bodyB ? c.bodyB.position.x + c.pointB.x : c.pointB.x;
                let by = c.bodyB ? c.bodyB.position.y + c.pointB.y : c.pointB.y;
                ctx.moveTo(ax, ay); ctx.lineTo(bx, by);
            });
            ctx.stroke();

            Composite.allBodies(engine.world).forEach(b => {
                if (b.circleRadius) drawFlatCircle(b.position.x, b.position.y, b.circleRadius, b.plugin.color);
                else drawShape(b, b.plugin.color);
            });
            ctx.restore();
            if (window.hudDraw) window.hudDraw(ctx, W, H);
            Engine.update(engine, 1000 / 60);
        }

        function loop() {
            renderScene();
            requestAnimationFrame(loop);
        }

        function init() {
            const peg = Bodies.circle(W/2, H/2, 60, { isStatic: true, plugin:{color:color3} });
            Composite.add(engine.world, peg);

            // create a rope 
            let group = Body.nextGroup(true);
            let rope = Composites.stack(W/2 + 60, H/2, 1, 25, 0, 0, function(x, y) {
                return Bodies.rectangle(x, y, 20, 10, { collisionFilter: { group: group }, plugin:{color:color1} });
            });
            Composites.chain(rope, 0.5, 0, -0.5, 0, { stiffness: 0.9, length: 2 });
            
            Composite.add(rope, Constraint.create({
                bodyB: rope.bodies[0],
                pointB: { x: -10, y: 0 },
                pointA: { x: W/2, y: H/2 },
                stiffness: 0.9
            }));

            let ball = Bodies.circle(0, 0, 40, { density: 0.1, plugin:{color:color2} });
            Composite.add(engine.world, [rope, ball, Constraint.create({
                bodyA: rope.bodies[rope.bodies.length - 1],
                bodyB: ball,
                pointA: { x: 10, y: 0 },
                stiffness: 0.9
            })]);

            Body.setPosition(ball, {x: W/2 + 400, y: 200});
            Body.setVelocity(ball, {x: -25, y: 30});

            requestAnimationFrame(loop);
        }
        init();
        """
    },
    {
        "index": "25",
        "title": "Pachinko Catch",
        "filename": "25_pachinko_catch_v1.html",
        "custom_logic": """
        function renderScene() {
            drawRetroBg();
            ctx.save();
            Composite.allBodies(engine.world).forEach(b => {
                if (b.circleRadius) drawFlatCircle(b.position.x, b.position.y, b.circleRadius, b.plugin.color);
                else drawShape(b, b.plugin.color);
            });
            ctx.restore();
            if (window.hudDraw) window.hudDraw(ctx, W, H);
            Engine.update(engine, 1000 / 60);
        }

        function loop() {
            renderScene();
            requestAnimationFrame(loop);
        }

        function init() {
            // Pegs
            for (let i=0; i<12; i++) {
                for(let j=0; j<8; j++) {
                    let offset = i%2 === 0 ? 0 : 50;
                    let peg = Bodies.circle(100 + j*120 + offset, 200 + i*100, 15, { isStatic: true, plugin:{color:color2} });
                    Composite.add(engine.world, peg);
                }
            }

            // Catchers at bottom
            for(let i=0; i<4; i++) {
                let catcher = Bodies.polygon(200 + i*220, H-200, 3, 80, { isStatic: true, angle: -Math.PI/2, plugin:{color:color3} });
                Composite.add(engine.world, catcher);
            }

            setInterval(()=> {
                let b = Bodies.circle(W/2 + (Math.random()-0.5)*400, -50, 16, { restitution: 0.6, density:0.01, plugin:{color:color1} });
                Composite.add(engine.world, b);
            }, 600);

            requestAnimationFrame(loop);
        }
        init();
        """
    },
    {
        "index": "26",
        "title": "Trampoline Bounce",
        "filename": "26_trampoline_bounce_v1.html",
        "custom_logic": """
        function renderScene() {
            drawRetroBg();
            ctx.save();
            ctx.strokeStyle = STYLE.strokeColor;
            ctx.lineWidth = STYLE.strokeW;
            ctx.beginPath();
            Composite.allConstraints(engine.world).forEach(c => {
                let ax = c.bodyA ? c.bodyA.position.x + c.pointA.x : c.pointA.x;
                let ay = c.bodyA ? c.bodyA.position.y + c.pointA.y : c.pointA.y;
                let bx = c.bodyB ? c.bodyB.position.x + c.pointB.x : c.pointB.x;
                let by = c.bodyB ? c.bodyB.position.y + c.pointB.y : c.pointB.y;
                ctx.moveTo(ax, ay); ctx.lineTo(bx, by);
            });
            ctx.stroke();

            Composite.allBodies(engine.world).forEach(b => {
                if (b.circleRadius) drawFlatCircle(b.position.x, b.position.y, b.circleRadius, b.plugin.color);
                else drawShape(b, b.plugin.color);
            });
            ctx.restore();
            if (window.hudDraw) window.hudDraw(ctx, W, H);
            Engine.update(engine, 1000 / 60);
        }

        function loop() {
            renderScene();
            requestAnimationFrame(loop);
        }

        function init() {
            let cx1 = 150, cx2 = W - 150;
            let cy = H - 300;
            Composite.add(engine.world, Bodies.rectangle(cx1, cy, 80, 80, {isStatic:true, plugin:{color:color2}}));
            Composite.add(engine.world, Bodies.rectangle(cx2, cy, 80, 80, {isStatic:true, plugin:{color:color2}}));

            let group = Body.nextGroup(true);
            let bridge = Composites.stack(cx1 + 40, cy, 18, 1, 0, 0, function(x, y) {
                return Bodies.rectangle(x, y, 40, 20, { collisionFilter: { group: group }, density: 0.05, plugin:{color:color3} });
            });
            Composites.chain(bridge, 0.5, 0, -0.5, 0, { stiffness: 0.99, length: 0 });
            Composite.add(bridge, Constraint.create({ pointA: {x:cx1+40, y:cy}, bodyB: bridge.bodies[0], pointB: {x:-20,y:0}, stiffness: 0.9 }));
            Composite.add(bridge, Constraint.create({ pointA: {x:cx2-40, y:cy}, bodyB: bridge.bodies[bridge.bodies.length-1], pointB: {x:20,y:0}, stiffness: 0.9 }));
            Composite.add(engine.world, bridge);

            setInterval(()=> {
                let b = Bodies.circle(W/2 + (Math.random()-0.5)*100, -200, 50, { restitution: 0.9, density: 0.1, plugin:{color:color1} });
                Composite.add(engine.world, b);
            }, 3000);

            requestAnimationFrame(loop);
        }
        init();
        """
    },
    {
        "index": "27",
        "title": "Trebuchet Launch",
        "filename": "27_trebuchet_launch_v1.html",
        "custom_logic": """
        function renderScene() {
            drawRetroBg();
            ctx.save();
            ctx.strokeStyle = STYLE.strokeColor;
            ctx.lineWidth = STYLE.strokeW;
            ctx.beginPath();
            Composite.allConstraints(engine.world).forEach(c => {
                let ax = c.bodyA ? c.bodyA.position.x + c.pointA.x : c.pointA.x;
                let ay = c.bodyA ? c.bodyA.position.y + c.pointA.y : c.pointA.y;
                let bx = c.bodyB ? c.bodyB.position.x + c.pointB.x : c.pointB.x;
                let by = c.bodyB ? c.bodyB.position.y + c.pointB.y : c.pointB.y;
                ctx.moveTo(ax, ay); ctx.lineTo(bx, by);
            });
            ctx.stroke();

            Composite.allBodies(engine.world).forEach(b => {
                if (b.circleRadius) drawFlatCircle(b.position.x, b.position.y, b.circleRadius, b.plugin.color);
                else drawShape(b, b.plugin.color);
            });
            ctx.restore();
            if (window.hudDraw) window.hudDraw(ctx, W, H);
            Engine.update(engine, 1000 / 60);
        }

        function loop() {
            renderScene();
            requestAnimationFrame(loop);
        }

        function init() {
            let ground = Bodies.rectangle(W/2, H-100, W, 200, { isStatic: true, plugin:{color:color2} });
            let pivot = Bodies.polygon(W/2, H-400, 3, 100, { isStatic: true, angle:-Math.PI/2, plugin:{color:color2} });
            
            let arm = Bodies.rectangle(W/2, H-500, 600, 30, { plugin:{color:color1} });
            let fulcrum = Constraint.create({
                bodyA: arm,
                pointB: { x: W/2, y: H-500 },
                pointA: { x: -100, y: 0 },
                stiffness: 1, length: 0
            });

            let counterWeight = Bodies.rectangle(W/2 - 250, H-400, 100, 100, { density: 0.8, plugin:{color:color3} });
            let cwConstraint = Constraint.create({ bodyA: arm, bodyB: counterWeight, pointA: {x: -280, y:0}, pointB: {x:0, y:-50}, stiffness: 1, length: 150 });

            let projectile = Bodies.circle(W/2 + 300, H-200, 30, { density: 0.01, plugin:{color:color1} });
            let projConstraint = Constraint.create({ bodyA: arm, bodyB: projectile, pointA: {x: 280, y:0}, pointB: {x:0, y:0}, stiffness: 1, length: 200 });

            Composite.add(engine.world, [ground, pivot, arm, fulcrum, counterWeight, cwConstraint, projectile, projConstraint]);
            
            Body.setStatic(counterWeight, true);
            setTimeout(() => {
                Body.setStatic(counterWeight, false);
            }, 1000);

            let released = false;
            Matter.Events.on(engine, 'afterUpdate', function() {
                if (!released && arm.angle < -0.6 && projConstraint) {
                    Composite.remove(engine.world, projConstraint);
                    released = true;
                }
            });

            requestAnimationFrame(loop);
        }
        init();
        """
    },
    {
        "index": "28",
        "title": "Water Wheel",
        "filename": "28_water_wheel_v1.html",
        "custom_logic": """
        function renderScene() {
            drawRetroBg();
            ctx.save();
            Composite.allBodies(engine.world).forEach(b => {
                if (b.circleRadius) drawFlatCircle(b.position.x, b.position.y, b.circleRadius, b.plugin.color);
                else drawShape(b, b.plugin.color);
            });
            ctx.restore();
            if (window.hudDraw) window.hudDraw(ctx, W, H);
            Engine.update(engine, 1000 / 60);
        }

        function loop() {
            renderScene();
            requestAnimationFrame(loop);
        }

        function init() {
            // make a cross wheel
            let parts = [];
            parts.push(Bodies.rectangle(W/2, H/2 + 200, 400, 30));
            parts.push(Bodies.rectangle(W/2, H/2 + 200, 400, 30, {angle: Math.PI/4}));
            parts.push(Bodies.rectangle(W/2, H/2 + 200, 400, 30, {angle: Math.PI/2}));
            parts.push(Bodies.rectangle(W/2, H/2 + 200, 400, 30, {angle: Math.PI*3/4}));

            let wheel = Body.create({ parts: parts, plugin:{color:color3} });
            let pivot = Constraint.create({ bodyA: wheel, pointB: {x:W/2, y:H/2+200}, stiffness: 1, length: 0 });

            Composite.add(engine.world, [wheel, pivot]);

            let ground1 = Bodies.rectangle(300, 300, 800, 30, { isStatic: true, angle: Math.PI/10, plugin:{color:color2} });
            Composite.add(engine.world, ground1);

            setInterval(()=> {
                for(let i=0; i<3; i++) {
                    let water = Bodies.circle(50 + Math.random()*50, -50, 15, { density: 0.1, friction: 0, restitution: 0.1, plugin:{color:color1} });
                    Composite.add(engine.world, water);
                }
            }, 200);

            // Remove fallen
            Matter.Events.on(engine, 'afterUpdate', function() {
                Composite.allBodies(engine.world).forEach(b => {
                    if (b.position.y > H + 100) Composite.remove(engine.world, b);
                });
            });

            requestAnimationFrame(loop);
        }
        init();
        """
    },
    {
        "index": "29",
        "title": "Block Avalanche",
        "filename": "29_block_avalanche_v1.html",
        "custom_logic": """
        function renderScene() {
            drawRetroBg();
            ctx.save();
            Composite.allBodies(engine.world).forEach(b => {
                if (b.circleRadius) drawFlatCircle(b.position.x, b.position.y, b.circleRadius, b.plugin.color);
                else drawShape(b, b.plugin.color);
            });
            ctx.restore();
            if (window.hudDraw) window.hudDraw(ctx, W, H);
            Engine.update(engine, 1000 / 60);
        }

        function loop() {
            renderScene();
            requestAnimationFrame(loop);
        }

        function init() {
            const ramp1 = Bodies.rectangle(W/2 - 200, 400, 1200, 50, { isStatic: true, angle: Math.PI/7, plugin:{color:color2} });
            const ramp2 = Bodies.rectangle(W/2 + 200, 1000, 1200, 50, { isStatic: true, angle: -Math.PI/7, plugin:{color:color2} });
            Composite.add(engine.world, [ramp1, ramp2]);

            // Lots of small blocks
            let stack = Composites.stack(50, -1000, 10, 30, 5, 5, function(x, y) {
                return Bodies.rectangle(x, y, 25, 25, { restitution: 0.5, plugin:{color:Math.random()>0.5?color1:color3} });
            });
            Composite.add(engine.world, stack);

            requestAnimationFrame(loop);
        }
        init();
        """
    },
    {
        "index": "30",
        "title": "Orbital Rings",
        "filename": "30_orbital_rings_v1.html",
        "custom_logic": """
        let r1, r2;

        function renderScene() {
            drawRetroBg();
            ctx.save();
            Composite.allBodies(engine.world).forEach(b => {
                if (b.circleRadius) drawFlatCircle(b.position.x, b.position.y, b.circleRadius, b.plugin.color);
                else drawShape(b, b.plugin.color);
            });
            ctx.restore();
            if (window.hudDraw) window.hudDraw(ctx, W, H);
            Engine.update(engine, 1000 / 60);
        }

        function loop() {
            renderScene();
            requestAnimationFrame(loop);
        }

        function createRing(x, y, radius, thickness, sides, color) {
            let parts = [];
            for (let i = 0; i < sides; i++) {
                let angle = (i / sides) * Math.PI * 2;
                let cx = x + Math.cos(angle) * (radius - thickness/2);
                let cy = y + Math.sin(angle) * (radius - thickness/2);
                // gap for some dynamic logic
                if (i !== 0) {
                    parts.push(Bodies.rectangle(cx, cy, thickness, radius*2*Math.PI/sides + 5, { angle: angle }));
                }
            }
            let ring = Body.create({ parts: parts, isStatic: true, plugin:{color:color} });
            Composite.add(engine.world, ring);
            return ring;
        }

        function init() {
            r1 = createRing(W/2, H/2, 280, 40, 16, color2);
            r2 = createRing(W/2, H/2, 450, 40, 24, color3);

            Matter.Events.on(engine, 'beforeUpdate', function() {
                Body.setAngle(r1, r1.angle + 0.03);
                Body.setAngle(r2, r2.angle - 0.02);
            });

            setInterval(()=> {
                let b = Bodies.circle(W/2, H/2, 20 + Math.random()*15, { friction: 0.1, restitution: 0.8, plugin:{color:color1} });
                // shoot outward
                Body.setVelocity(b, {x: (Math.random()-0.5)*20, y: -20});
                Composite.add(engine.world, b);
            }, 600);
            
            Matter.Events.on(engine, 'afterUpdate', function() {
                Composite.allBodies(engine.world).forEach(b => {
                    if (b.position.y > H + 1000 || b.position.y < -1000 || b.position.x < -1000 || b.position.x > W + 1000) {
                        Composite.remove(engine.world, b);
                    }
                });
            });

            requestAnimationFrame(loop);
        }
        init();
        """
    }
]

for sim in simulations:
    html = template.format(**sim)
    filepath = os.path.join(r"d:\Piyush Dev\Development\Python\Automated Physics\simulations\v1", sim['filename'])
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(html)
        print(f"Created {sim['filename']}")
