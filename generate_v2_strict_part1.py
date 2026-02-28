
import os

BASE = r"d:\Piyush Dev\Development\Python\Automated Physics\simulations\v2"
os.makedirs(BASE, exist_ok=True)

# Common HTML template with the strict rules
def get_html(num, title, mood, bg, c1, c2, c3, pattern_code, init_physics_code, extra_globals=""):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ background: {bg}; display: flex; justify-content: center; align-items: center; width: 100vw; height: 100vh; overflow: hidden; font-family: 'Courier New', Courier, monospace; }}
        canvas {{ display: block; max-width: 100vw; max-height: 100vh; object-fit: contain; }}
        body.rotated canvas {{ transform: rotate(90deg); }}
    </style>
</head>
<body>
    <canvas id="c"></canvas>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/matter-js/0.19.0/matter.min.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/tone/14.7.77/Tone.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/gsap.min.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/animejs/3.2.1/anime.min.js"></script>
    <script src="../ambient.js"></script>
    <script src="../bg.js"></script>
    <script src="../hud.js"></script>
    <script>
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

        const color1 = "{c1}";
        const color2 = "{c2}";
        const color3 = "{c3}";
        const bgColor = "{bg}";
        const strokeColor = "#1A1A2E";

        function drawRetroBg() {{
            ctx.fillStyle = bgColor;
            ctx.fillRect(0, 0, W, H);
            
            ctx.strokeStyle = "rgba(0,0,0,0.05)";
            {pattern_code}

            ctx.strokeStyle = strokeColor;
            ctx.lineWidth = 20;
            ctx.strokeRect(10, 10, W - 20, H - 20);
        }}

        function drawFlatRect(x, y, w, h, col) {{
            ctx.fillStyle = strokeColor; ctx.fillRect(x + 8, y + 8, w, h);
            ctx.fillStyle = col; ctx.fillRect(x, y, w, h);
            ctx.strokeStyle = strokeColor; ctx.lineWidth = 5; ctx.strokeRect(x, y, w, h);
        }}

        function drawFlatCircle(x, y, r, col) {{
            ctx.fillStyle = strokeColor; ctx.beginPath(); ctx.arc(x + 8, y + 8, r, 0, Math.PI * 2); ctx.fill();
            ctx.fillStyle = col; ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill();
            ctx.strokeStyle = strokeColor; ctx.lineWidth = 5; ctx.stroke();
        }}

        const {{ Engine, Runner, Bodies, Body, World, Events, Constraint, Composite }} = Matter;
        const engine = Engine.create({{ enableSleeping: true }});
        engine.positionIterations = 6;
        engine.velocityIterations = 4;
        engine.constraintIterations = 2;
        const runner = Runner.create();
        
        {extra_globals}

        Events.on(engine, 'afterUpdate', () => {{
            Composite.allBodies(engine.world).forEach(body => {{
                if (!body.isStatic && (body.position.y > H + 200 || body.position.x < -200 || body.position.x > W + 200)) {{
                    World.remove(engine.world, body);
                }}
            }});
        }});

        let bounceSynth, musicSynth, bassSynth, bassFilter, noiseSynth, reverb;
        const SCALE = ["C4","D4","E4","G4","A4","C5","D5","E5","G5","A5"];
        function playBounceSound(ballY) {{
            if(!bounceSynth) return;
            const idx = Math.floor((1 - ballY / H) * SCALE.length);
            const note = SCALE[Math.max(0, Math.min(SCALE.length - 1, idx))];
            bounceSynth.triggerAttackRelease(note, "32n");
        }}
        function playDestroy() {{
            if(!noiseSynth) return;
            noiseSynth.triggerAttackRelease("16n");
            bassSynth.triggerAttackRelease("C2", "16n");
        }}

        const CHORDS = {{
            bouncy: [["C4","E4","G4"], ["F4","A4","C5"], ["G4","B4","D5"], ["C4","E4","G4"]],
            relaxed: [["D3","F3","A3"], ["G3","B3","D4"], ["A3","C4","E4"], ["D3","F3","A3"]],
            epic: [["E3","G3","B3"], ["C3","E3","G3"], ["D3","F3","A3"], ["B2","D3","F3"]],
            chaos: [["C4","Eb4","G4"],["Ab3","C4","Eb4"],["Bb3","D4","F4"],["G3","B3","D4"]],
            minimal: [["C4","G4"], ["A3","E4"], ["F3","C4"], ["G3","D4"]]
        }};

        function startBackgroundMusic(mood) {{
            const progression = CHORDS[mood] || CHORDS.bouncy;
            const bpm = {{ bouncy:120, relaxed:85, epic:95, chaos:130, minimal:100 }};
            Tone.Transport.bpm.value = bpm[mood] || 110;
            const chordLoop = new Tone.Sequence((time, chord) => {{
                musicSynth.triggerAttackRelease(chord, "4n", time);
            }}, progression, "2n");
            const bassNotes = {{ bouncy:"C2", relaxed:"D2", epic:"E2", chaos:"C2", minimal:"C2" }};
            const bassLoop = new Tone.Sequence((time, note) => {{
                if(note) bassSynth.triggerAttackRelease(note, "8n", time);
            }}, [bassNotes[mood], null, bassNotes[mood], null], "4n");
            chordLoop.start(0);
            bassLoop.start(0);
            Tone.Transport.start();
        }}

        window.hudDraw = function(ctx, width, height) {{
            ctx.save();
            ctx.font = "900 72px 'Courier New', Courier, monospace";
            ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.lineJoin = "round";
            const text = "{title}".toUpperCase();
            const textY = 120;
            ctx.lineWidth = 14; ctx.strokeStyle = strokeColor; ctx.strokeText(text, width / 2 + 8, textY + 8);
            ctx.fillStyle = strokeColor; ctx.fillText(text, width / 2 + 8, textY + 8);
            ctx.lineWidth = 14; ctx.strokeStyle = strokeColor; ctx.strokeText(text, width / 2, textY);
            ctx.fillStyle = color1; ctx.fillText(text, width / 2, textY);
            ctx.fillStyle = bgColor; ctx.fillText(text, width / 2 - 4, textY - 4);
            ctx.restore();
        }};

        Runner.run(runner, engine);

        function renderScene() {{
            drawRetroBg();
            ctx.save();
            Composite.allBodies(engine.world).forEach(body => {{
                if (body.isStatic) {{
                    const pos=body.position, angle=body.angle, verts=body.vertices;
                    ctx.save(); ctx.translate(pos.x, pos.y); ctx.rotate(angle);
                    if(body.circleRadius) {{
                        ctx.beginPath(); ctx.arc(0,0,body.circleRadius,0,Math.PI*2);
                        ctx.fillStyle=body.render?.fillStyle||color1; ctx.fill();
                        ctx.strokeStyle=strokeColor; ctx.lineWidth=5; ctx.stroke();
                    }} else {{
                        ctx.beginPath(); ctx.moveTo(verts[0].x-pos.x, verts[0].y-pos.y);
                        verts.forEach(v=>ctx.lineTo(v.x-pos.x, v.y-pos.y)); ctx.closePath();
                        ctx.fillStyle=body.render?.fillStyle||color1; ctx.fill();
                        ctx.strokeStyle=strokeColor; ctx.lineWidth=5; ctx.stroke();
                    }}
                    ctx.restore();
                    return;
                }}
                
                const pos=body.position, angle=body.angle;
                ctx.save(); ctx.translate(pos.x, pos.y); ctx.rotate(angle);
                if(body.circleRadius) {{
                    drawFlatCircle(0,0, body.circleRadius, body.render?.fillStyle || color1);
                }} else {{
                    const verts=body.vertices;
                    // fake drop shadow for polys manually aligned like flatCircle offset
                    ctx.beginPath(); ctx.moveTo(verts[0].x-pos.x+8, verts[0].y-pos.y+8);
                    verts.forEach(v=>ctx.lineTo(v.x-pos.x+8, v.y-pos.y+8)); ctx.closePath();
                    ctx.fillStyle=strokeColor; ctx.fill();
                    
                    ctx.beginPath(); ctx.moveTo(verts[0].x-pos.x, verts[0].y-pos.y);
                    verts.forEach(v=>ctx.lineTo(v.x-pos.x, v.y-pos.y)); ctx.closePath();
                    ctx.fillStyle=body.render?.fillStyle||color1; ctx.fill();
                    ctx.strokeStyle=strokeColor; ctx.lineWidth=5; ctx.stroke();
                }}
                ctx.restore();
            }});
            
            // Draw constraints
            Composite.allConstraints(engine.world).forEach(c => {{
                if(c.render && c.render.visible===false) return;
                let sx = c.bodyA ? c.bodyA.position.x + c.pointA.x : c.pointA.x;
                let sy = c.bodyA ? c.bodyA.position.y + c.pointA.y : c.pointA.y;
                let ex = c.bodyB ? c.bodyB.position.x + c.pointB.x : c.pointB.x;
                let ey = c.bodyB ? c.bodyB.position.y + c.pointB.y : c.pointB.y;
                ctx.beginPath(); ctx.moveTo(sx,sy); ctx.lineTo(ex,ey);
                ctx.strokeStyle = strokeColor; ctx.lineWidth = 5; ctx.stroke();
            }});

            ctx.restore();
            if (window.hudDraw) window.hudDraw(ctx, W, H);
        }}

        function loop() {{
            renderScene();
            requestAnimationFrame(loop);
        }}

        async function init() {{
            bounceSynth = new Tone.Synth({{ oscillator: {{ type: "sine" }}, envelope: {{ attack: 0.001, decay: 0.08, sustain: 0, release: 0.05 }} }}).toDestination(); bounceSynth.volume.value = -8;
            musicSynth = new Tone.PolySynth(Tone.Synth, {{ oscillator: {{ type: "triangle" }}, envelope: {{ attack: 0.02, decay: 0.3, sustain: 0.1, release: 0.8 }} }}).toDestination(); musicSynth.volume.value = -18;
            bassSynth = new Tone.Synth({{ oscillator: {{ type: "sawtooth" }}, envelope: {{ attack: 0.001, decay: 0.4, sustain: 0.2, release: 0.4 }} }}).toDestination(); bassSynth.volume.value = -12;
            bassFilter = new Tone.Filter(300, "lowpass").toDestination(); bassSynth.connect(bassFilter);
            noiseSynth = new Tone.NoiseSynth({{ noise: {{ type: "white" }}, envelope: {{ attack: 0.001, decay: 0.15, sustain: 0, release: 0.1 }} }}).toDestination(); noiseSynth.volume.value = -14;
            reverb = new Tone.Reverb({{ decay: 2, wet: 0.3 }}).toDestination(); musicSynth.connect(reverb);

            {init_physics_code}

            document.addEventListener('click', async () => {{
                await Tone.start();
                startBackgroundMusic('{mood}');
            }}, {{ once: true }});

            requestAnimationFrame(loop);
        }}
        init();
        if (window.HUD) window.HUD.init('{num}', '{title}');
        if (window.initRecordingStudio) window.initRecordingStudio(canvas);
    </script>
</body>
</html>"""

def p_sunburst():
    return """ctx.lineWidth = 2; for(let i=0;i<24;i++){ let a=(i/24)*Math.PI*2; ctx.beginPath(); ctx.moveTo(W/2,H/2); ctx.lineTo(W/2+Math.cos(a)*W,H/2+Math.sin(a)*W); ctx.stroke(); }"""

def p_squaregrid():
    return """ctx.lineWidth = 2; for(let x=0;x<=W;x+=80){ctx.beginPath(); ctx.moveTo(x,0); ctx.lineTo(x,H); ctx.stroke();} for(let y=0;y<=H;y+=80){ctx.beginPath(); ctx.moveTo(0,y); ctx.lineTo(W,y); ctx.stroke();}"""

def p_waves():
    return """ctx.lineWidth = 2; for(let y=0;y<=H;y+=70){ ctx.beginPath(); for(let x=0;x<=W;x+=20){ ctx.lineTo(x, y + Math.sin(x*0.05)*12); } ctx.stroke(); }"""


sims = []

# SIM 16: Chain Wrecking Ball
sims.append({
    "num": "16", "title": "Chain Wrecking Ball", "mood": "epic",
    "bg": "#FFF5F0", "c1": "#C77DFF", "c2": "#06D6A0", "c3": "#FF9F1C",
    "pattern": p_sunburst(),
    "extra": "let anchor, ball, chainLinks=[], bricks=[], moveDir=1;",
    "init": """
        engine.gravity.y = 1;
        let floor = Bodies.rectangle(W/2, H-10, W, 100, {isStatic:true, render:{fillStyle:'#EAEAEA'}});
        World.add(engine.world, floor);
        anchor = Bodies.rectangle(W/2, 80, 100, 40, {isStatic:true, render:{fillStyle:'#333'}});
        World.add(engine.world, anchor);
        
        let prev = anchor;
        for(let i=0;i<10;i++){
            let link = Bodies.circle(W/2, 80+i*40+20, 10, {collisionFilter:{group:-1}, render:{fillStyle:'#555'}});
            chainLinks.push(link);
            World.add(engine.world, link);
            World.add(engine.world, Constraint.create({bodyA:prev, bodyB:link, stiffness:0.1, length:40}));
            prev = link;
        }
        ball = Bodies.circle(W/2, 80+10*40+80, 80, {density:0.5, restitution:0.2, render:{fillStyle:color1}});
        World.add(engine.world, ball);
        World.add(engine.world, Constraint.create({bodyA:prev, bodyB:ball, stiffness:0.1, length:80}));
        
        for(let c=0;c<10;c++) for(let r=0;r<5;r++){
            let b = Bodies.rectangle(W-100-c*45, H-100-r*70, 40, 65, {density:0.05, render:{fillStyle:[color1,color2,color3][(c+r)%3]}});
            bricks.push(b); World.add(engine.world, b);
        }
        
        Events.on(engine, 'beforeUpdate', () => {
            let ax = anchor.position.x + moveDir * 6;
            if(ax > W/2 + 200) moveDir = -1; else if(ax < W/2 - 400) moveDir = 1;
            Body.setPosition(anchor, {x:ax, y:80});
        });
        Events.on(engine, 'collisionStart', e => {
            e.pairs.forEach(p => { if(p.collision.depth>1.5) playDestroy(); });
        });
    """
})

# SIM 17: Pinball Machine
sims.append({
    "num": "17", "title": "Pinball Machine", "mood": "bouncy",
    "bg": "#F0F4FF", "c1": "#FF006E", "c2": "#3A86FF", "c3": "#FFBE0B",
    "pattern": p_squaregrid(),
    "extra": "let lf, rf, ball;",
    "init": """
        engine.gravity.y = 1.5;
        let walls = [
            Bodies.rectangle(25, H/2, 50, H, {isStatic:true, render:{fillStyle:'#222'}}),
            Bodies.rectangle(W-25, H/2, 50, H, {isStatic:true, render:{fillStyle:'#222'}}),
            Bodies.rectangle(W/2, 25, W, 50, {isStatic:true, render:{fillStyle:'#222'}}),
            Bodies.rectangle(W/2-250, H-150, 400, 30, {isStatic:true, angle:Math.PI/5, render:{fillStyle:'#333'}}),
            Bodies.rectangle(W/2+250, H-150, 400, 30, {isStatic:true, angle:-Math.PI/5, render:{fillStyle:'#333'}})
        ];
        World.add(engine.world, walls);
        
        lf = Bodies.rectangle(W/2-150, H-80, 200, 30, {render:{fillStyle:color2}});
        rf = Bodies.rectangle(W/2+150, H-80, 200, 30, {render:{fillStyle:color1}});
        World.add(engine.world, [lf,rf]);
        World.add(engine.world, Constraint.create({pointA:{x:W/2-230,y:H-80},bodyB:lf,pointB:{x:-80,y:0},stiffness:1,render:{visible:false}}));
        World.add(engine.world, Constraint.create({pointA:{x:W/2+230,y:H-80},bodyB:rf,pointB:{x:80,y:0},stiffness:1,render:{visible:false}}));
        
        let bmps = [
            Bodies.circle(W/2, H/2-100, 60, {isStatic:true, restitution:1.5, render:{fillStyle:color1}}),
            Bodies.circle(W/2-200, H/2-300, 50, {isStatic:true, restitution:1.5, render:{fillStyle:color3}}),
            Bodies.circle(W/2+200, H/2-300, 50, {isStatic:true, restitution:1.5, render:{fillStyle:color3}})
        ];
        World.add(engine.world, bmps);
        
        function spawnBall() {
            if(ball) World.remove(engine.world, ball);
            ball = Bodies.circle(W/2, H-200, 25, {restitution:0.8, density:0.02, render:{fillStyle:'#FFF'}});
            Body.setVelocity(ball, {x: (Math.random()*4-2), y: -30});
            World.add(engine.world, ball);
        }
        spawnBall();
        
        Events.on(engine, 'beforeUpdate', () => {
            Body.setAngle(lf, lf.angle + (0 - lf.angle)*0.2);
            Body.setAngle(rf, rf.angle + (0 - rf.angle)*0.2);
            if(!ball) return;
            if(ball.position.y > H-250 && ball.position.y < H-80) {
                if(ball.position.x < W/2) Body.setAngularVelocity(lf, -0.6);
                else Body.setAngularVelocity(rf, 0.6);
            }
            if(ball.position.y > H+100) spawnBall();
        });
        
        Events.on(engine, 'collisionStart', e => {
            e.pairs.forEach(p => {
                if(p.bodyA.circleRadius && p.bodyB.circleRadius) playBounceSound(p.bodyA.position.y);
                if(ball && (p.bodyA===lf || p.bodyA===rf || p.bodyB===lf || p.bodyB===rf)) {
                    Body.setVelocity(ball, {x:ball.velocity.x, y:-35});
                    playBounceSound(H);
                }
            });
        });
    """
})

# Compile and output script logic
for i, s in enumerate(sims):
    content = get_html(s["num"], s["title"], s["mood"], s["bg"], s["c1"], s["c2"], s["c3"], s["pattern"], s["init"], s["extra"])
    path = os.path.join(BASE, f"{s['num']}_{s['title'].lower().replace(' ','_')}_v2.html")
    with open(path, 'w', encoding='utf-8') as f: f.write(content)

print("Generated full strictly rebuilt HTML for simulations!")
