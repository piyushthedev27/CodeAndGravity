
import os
BASE = r"d:\Piyush Dev\Development\Python\Automated Physics\simulations\v2"

# Same base template structure as part 1.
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
        const W = 1080, H = 1920, DPR = Math.min(window.devicePixelRatio || 1, 2);
        const canvas = document.getElementById('c'), ctx = canvas.getContext('2d');
        canvas.width = W * DPR; canvas.height = H * DPR; canvas.style.width = W + 'px'; canvas.style.height = H + 'px'; ctx.scale(DPR, DPR);

        const color1 = "{c1}", color2 = "{c2}", color3 = "{c3}", bgColor = "{bg}", strokeColor = "#1A1A2E";

        function drawRetroBg() {{
            ctx.fillStyle = bgColor; ctx.fillRect(0, 0, W, H);
            ctx.strokeStyle = "rgba(0,0,0,0.05)"; {pattern_code}
            ctx.strokeStyle = strokeColor; ctx.lineWidth = 20; ctx.strokeRect(10, 10, W - 20, H - 20);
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
        engine.positionIterations = 6; engine.velocityIterations = 4; engine.constraintIterations = 2;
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
            noiseSynth.triggerAttackRelease("16n"); bassSynth.triggerAttackRelease("C2", "16n");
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
            const chordLoop = new Tone.Sequence((time, chord) => {{ musicSynth.triggerAttackRelease(chord, "4n", time); }}, progression, "2n");
            const bassNotes = {{ bouncy:"C2", relaxed:"D2", epic:"E2", chaos:"C2", minimal:"C2" }};
            const bassLoop = new Tone.Sequence((time, note) => {{ if(note) bassSynth.triggerAttackRelease(note, "8n", time); }}, [bassNotes[mood], null, bassNotes[mood], null], "4n");
            chordLoop.start(0); bassLoop.start(0); Tone.Transport.start();
        }}

        window.hudDraw = function(ctx, width, height) {{
            ctx.save(); ctx.font = "900 72px 'Courier New', Courier, monospace"; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.lineJoin = "round";
            const text = "{title}".toUpperCase(); const textY = 120;
            ctx.lineWidth = 14; ctx.strokeStyle = strokeColor; ctx.strokeText(text, width / 2 + 8, textY + 8);
            ctx.fillStyle = strokeColor; ctx.fillText(text, width / 2 + 8, textY + 8);
            ctx.lineWidth = 14; ctx.strokeStyle = strokeColor; ctx.strokeText(text, width / 2, textY);
            ctx.fillStyle = color1; ctx.fillText(text, width / 2, textY);
            ctx.fillStyle = bgColor; ctx.fillText(text, width / 2 - 4, textY - 4);
            ctx.restore();
            // custom draw appended per simulation inside renderScene
        }};

        Runner.run(runner, engine);

        function renderScene() {{
            drawRetroBg(); ctx.save();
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
                    ctx.restore(); return;
                }}
                
                const pos=body.position, angle=body.angle;
                ctx.save(); ctx.translate(pos.x, pos.y); ctx.rotate(angle);
                if(body.circleRadius) {{ drawFlatCircle(0,0, body.circleRadius, body.render?.fillStyle || color1); }} 
                else {{
                    const verts=body.vertices; ctx.beginPath(); ctx.moveTo(verts[0].x-pos.x+8, verts[0].y-pos.y+8);
                    verts.forEach(v=>ctx.lineTo(v.x-pos.x+8, v.y-pos.y+8)); ctx.closePath(); ctx.fillStyle=strokeColor; ctx.fill();
                    ctx.beginPath(); ctx.moveTo(verts[0].x-pos.x, verts[0].y-pos.y); verts.forEach(v=>ctx.lineTo(v.x-pos.x, v.y-pos.y)); ctx.closePath();
                    ctx.fillStyle=body.render?.fillStyle||color1; ctx.fill(); ctx.strokeStyle=strokeColor; ctx.lineWidth=5; ctx.stroke();
                }}
                ctx.restore();
            }});
            
            if(window.customRender) window.customRender(ctx);
            
            Composite.allConstraints(engine.world).forEach(c => {{
                if(c.render && c.render.visible===false) return;
                let sx = c.bodyA ? c.bodyA.position.x + c.pointA.x : c.pointA.x;
                let sy = c.bodyA ? c.bodyA.position.y + c.pointA.y : c.pointA.y;
                let ex = c.bodyB ? c.bodyB.position.x + c.pointB.x : c.pointB.x;
                let ey = c.bodyB ? c.bodyB.position.y + c.pointB.y : c.pointB.y;
                ctx.beginPath(); ctx.moveTo(sx,sy); ctx.lineTo(ex,ey); ctx.strokeStyle = strokeColor; ctx.lineWidth = 5; ctx.stroke();
            }});
            ctx.restore();
            if (window.hudDraw) window.hudDraw(ctx, W, H);
        }}

        function loop() {{ renderScene(); requestAnimationFrame(loop); }}

        async function init() {{
            bounceSynth = new Tone.Synth({{ oscillator: {{ type: "sine" }}, envelope: {{ attack: 0.001, decay: 0.08, sustain: 0, release: 0.05 }} }}).toDestination(); bounceSynth.volume.value = -8;
            musicSynth = new Tone.PolySynth(Tone.Synth, {{ oscillator: {{ type: "triangle" }}, envelope: {{ attack: 0.02, decay: 0.3, sustain: 0.1, release: 0.8 }} }}).toDestination(); musicSynth.volume.value = -18;
            bassSynth = new Tone.Synth({{ oscillator: {{ type: "sawtooth" }}, envelope: {{ attack: 0.001, decay: 0.4, sustain: 0.2, release: 0.4 }} }}).toDestination(); bassSynth.volume.value = -12;
            bassFilter = new Tone.Filter(300, "lowpass").toDestination(); bassSynth.connect(bassFilter);
            noiseSynth = new Tone.NoiseSynth({{ noise: {{ type: "white" }}, envelope: {{ attack: 0.001, decay: 0.15, sustain: 0, release: 0.1 }} }}).toDestination(); noiseSynth.volume.value = -14;
            reverb = new Tone.Reverb({{ decay: 2, wet: 0.3 }}).toDestination(); musicSynth.connect(reverb);

            {init_physics_code}

            document.addEventListener('click', async () => {{
                await Tone.start(); startBackgroundMusic('{mood}');
            }}, {{ once: true }});
            requestAnimationFrame(loop);
        }}
        init();
        if (window.HUD) window.HUD.init('{num}', '{title}');
        if (window.initRecordingStudio) window.initRecordingStudio(canvas);
    </script>
</body>
</html>"""

def p_horiz(): return "ctx.lineWidth=2; for(let y=0;y<=H;y+=60){ ctx.beginPath(); ctx.moveTo(0,y); ctx.lineTo(W,y); ctx.stroke(); }"
def p_rings(): return "ctx.lineWidth=2; for(let r=0;r<=W;r+=80){ ctx.beginPath(); ctx.arc(W/2,H/2,r,0,Math.PI*2); ctx.stroke(); }"
def p_vert(): return "ctx.lineWidth=2; for(let x=0;x<=W;x+=60){ ctx.beginPath(); ctx.moveTo(x,0); ctx.lineTo(x,H); ctx.stroke(); }"
def p_zigzag(): return "ctx.lineWidth=2; for(let y=0;y<=H;y+=80){ ctx.beginPath(); for(let x=0;x<=W;x+=40){ ctx.lineTo(x, y + ((x/40)%2===0?20:-20)); } ctx.stroke(); }"
def p_plus(): return "ctx.lineWidth=2; for(let x=0;x<=W;x+=70) for(let y=0;y<=H;y+=70){ ctx.beginPath(); ctx.moveTo(x-10,y); ctx.lineTo(x+10,y); ctx.moveTo(x,y-10); ctx.lineTo(x,y+10); ctx.stroke(); }"


sims = []

# SIM 18: Rope Bridge
sims.append({
    "num":"18", "title":"Rope Bridge", "mood":"relaxed",
    "bg":"#F5FFF5", "c1":"#E63946", "c2":"#2A9D8F", "c3":"#E9C46A",
    "pattern": p_horiz(),
    "extra": "let loadkg = 0;",
    "init": """
        engine.gravity.y = 1.0;
        let planks = [];
        let pw = 30, ph = 15;
        let sx = 100, ex = W-100, span = ex-sx, np = 20, seg = span/np;
        for(let i=0;i<np;i++){
            let p = Bodies.rectangle(sx + i*seg, H/2, pw, ph, {render:{fillStyle:color3}, friction:0.5});
            planks.push(p); World.add(engine.world, p);
        }
        for(let i=0;i<np-1;i++){
            World.add(engine.world, Constraint.create({bodyA:planks[i], bodyB:planks[i+1], pointA:{x:pw/2,y:0}, pointB:{x:-pw/2,y:0}, stiffness:0.8, render:{visible:false}}));
        }
        let a1 = Bodies.rectangle(sx-30, H/2, 40,40, {isStatic:true, render:{fillStyle:'#333'}});
        let a2 = Bodies.rectangle(ex+pw, H/2, 40,40, {isStatic:true, render:{fillStyle:'#333'}});
        World.add(engine.world, [a1,a2]);
        World.add(engine.world, Constraint.create({bodyA:a1, bodyB:planks[0], pointB:{x:-pw/2,y:0}, stiffness:1}));
        World.add(engine.world, Constraint.create({bodyA:a2, bodyB:planks[np-1], pointB:{x:pw/2,y:0}, stiffness:1}));
        
        setInterval(()=>{
            let b = Bodies.circle(W/2 + (Math.random()*100-50), -100, Math.random()*20+20, {density:0.05, render:{fillStyle:color1}});
            World.add(engine.world, b);
        }, 1500);
        
        Events.on(engine, 'collisionStart', e=> { e.pairs.forEach(p=>{ if(p.collision.depth>2) playBounceSound(p.bodyA.position.y); }); });
        
        let oldHUD = window.hudDraw;
        window.hudDraw = function(ctx, w, h) {
            if(oldHUD) oldHUD(ctx, w, h);
            loadkg = Math.floor(Composite.allBodies(engine.world).filter(b=>b.circleRadius&&b.position.y<H/2+200&&b.position.y>H/2-100).length * 83.1);
            ctx.font="900 60px 'Courier New', Courier, monospace"; ctx.fillStyle=strokeColor; ctx.fillText("LOAD: "+loadkg+"KG", w/2+6, 226);
            ctx.fillStyle=color2; ctx.fillText("LOAD: "+loadkg+"KG", w/2, 220);
        };
    """
})

# SIM 19: Orbital Gravity (Custom Gravity)
sims.append({
    "num":"19", "title":"Orbital Gravity", "mood":"relaxed",
    "bg":"#FAF0FF", "c1":"#F72585", "c2":"#4CC9F0", "c3":"#FFBE0B",
    "pattern": p_rings(),
    "extra": "let sun, planets=[], trails=[]; window.customRender = function(ctx){ trails.forEach(t=>{ ctx.beginPath(); ctx.moveTo(t.pts[0].x, t.pts[0].y); t.pts.forEach(p=>ctx.lineTo(p.x,p.y)); ctx.strokeStyle=t.c; ctx.lineWidth=3; ctx.stroke(); }); };",
    "init": """
        engine.gravity.y = 0; // custom gravity
        sun = Bodies.circle(W/2, H/2, 80, {isStatic:true, render:{fillStyle:'#333'}});
        World.add(engine.world, sun);
        
        for(let i=0;i<5;i++){
            let r = 200 + i*100;
            let ang = Math.random()*Math.PI*2;
            let p = Bodies.circle(W/2+Math.cos(ang)*r, H/2+Math.sin(ang)*r, 20, {frictionAir:0, restitution:0.9, render:{fillStyle:[color1,color2,color3][i%3]}});
            let speed = Math.sqrt(200000 / r); // approx orbital vel
            Body.setVelocity(p, {x: -Math.sin(ang)*speed, y: Math.cos(ang)*speed});
            planets.push(p); World.add(engine.world, p);
            trails.push({b:p, pts:[], c:[color1,color2,color3][i%3]});
        }
        
        Events.on(engine, 'beforeUpdate', () => {
            planets.forEach(p => {
                let dx = sun.position.x - p.position.x, dy = sun.position.y - p.position.y;
                let d2 = dx*dx + dy*dy;
                if(d2 > 4000) {
                    let d = Math.sqrt(d2);
                    let f = 0.005 * (p.mass * 800) / d2;
                    Body.applyForce(p, p.position, {x: f*(dx/d), y: f*(dy/d)});
                }
            });
            trails.forEach(t => {
                t.pts.push({x:t.b.position.x, y:t.b.position.y});
                if(t.pts.length>150) t.pts.shift();
            });
        });
        
        document.addEventListener('click', e => {
            let p = Bodies.circle(e.clientX, e.clientY, 15, {frictionAir:0, render:{fillStyle:color2}});
            let dx = W/2 - e.clientX, dy = H/2 - e.clientY; let d = Math.sqrt(dx*dx+dy*dy);
            Body.setVelocity(p, {x: -dy/d * 10, y: dx/d * 10});
            planets.push(p); World.add(engine.world, p);
            trails.push({b:p, pts:[], c:color2});
            playBounceSound(e.clientY);
        });
    """
})

# SIM 20: Bead Curtain
sims.append({
    "num":"20", "title":"Bead Curtain", "mood":"minimal",
    "bg":"#FFFBF0", "c1":"#FF4D6D", "c2":"#06D6A0", "c3":"#FFD166",
    "pattern": p_vert(),
    "extra": "",
    "init": """
        engine.gravity.y = 1;
        let pendulum = Bodies.circle(W/2 - 400, -200, 80, {density:0.2, render:{fillStyle:'#222'}});
        World.add(engine.world, pendulum);
        World.add(engine.world, Constraint.create({pointA:{x:W/2, y:-600}, bodyB:pendulum, length:1200, stiffness:0.1, render:{visible:false}}));
        
        let cols = 12, rows = 15;
        let sx = 200, ex = W-200, stepx = (ex-sx)/(cols-1);
        for(let c=0; c<cols; c++){
            let prev = Bodies.circle(sx + c*stepx, 100, 10, {isStatic:true, render:{fillStyle:'#333'}});
            World.add(engine.world, prev);
            for(let r=0; r<rows; r++){
                let bead = Bodies.circle(sx + c*stepx, +100 + (r+1)*40, 12, {render:{fillStyle:[color1,color2,color3][c%3]}});
                World.add(engine.world, bead);
                World.add(engine.world, Constraint.create({bodyA:prev, bodyB:bead, length:40, stiffness:0.8, render:{visible:false}}));
                prev = bead;
            }
        }
        
        Events.on(engine, 'collisionStart', e=> { e.pairs.forEach(p=>{ if(p.collision.depth>1 && (p.bodyA===pendulum || p.bodyB===pendulum)) playBounceSound(p.bodyA.position.x); }); });
    """
})

# SIM 21: Avalanche
sims.append({
    "num":"21", "title":"Avalanche", "mood":"epic",
    "bg":"#FFF0F5", "c1":"#D62828", "c2":"#457B9D", "c3":"#F4A261",
    "pattern": p_zigzag(),
    "extra": "let pile=[];",
    "init": """
        engine.gravity.y = 1.2;
        let p1 = Bodies.rectangle(W/2-100, H/2-100, 800, 50, {isStatic:true, angle:0.3, render:{fillStyle:'#333'}, friction:0.02});
        let p2 = Bodies.rectangle(W-100, H-200, 50, 400, {isStatic:true, render:{fillStyle:'#457B9D'}, friction:0.02});
        let floor = Bodies.rectangle(W/2, H+50, W*2, 100, {isStatic:true, friction:0.02});
        World.add(engine.world, [p1,p2,floor]);

        for(let i=0;i<80;i++){
            let b = Bodies.circle(100+Math.random()*400, 100+Math.random()*300, 20+Math.random()*30, {friction:0.02, density:0.04, render:{fillStyle:[color1,color2,color3][i%3]}});
            pile.push(b); World.add(engine.world, b);
        }
        
        setTimeout(()=>{
            let trigger = Bodies.circle(-200, -200, 100, {density:0.2, restitution:0.5, render:{fillStyle:color1}});
            Body.setVelocity(trigger, {x:20,y:20});
            World.add(engine.world, trigger);
        }, 5000);
        
        Events.on(engine, 'collisionStart', e=> { e.pairs.forEach(p=>{ if(p.collision.depth>4) playDestroy(); }); });
    """
})

# SIM 22: Harmonograph (No Matter.js, pure math trace)
sims.append({
    "num":"22", "title":"Harmonograph", "mood":"minimal",
    "bg":"#F0FFFC", "c1":"#E76F51", "c2":"#2EC4B6", "c3":"#FFBF69",
    "pattern": p_plus(),
    "extra": "let pts=[], t=0;",
    "init": """
        engine.gravity.y = 0; // NO Matter.js used
        window.customRender = function(ctx) {
            t += 0.05;
            let f1 = 3, f2 = 4, d1 = 0.001, d2 = 0.001, p1 = Math.PI/2, p2 = 0;
            let ax = 400 * Math.exp(-d1*t) * Math.sin(t*f1 + p1);
            let ay = 400 * Math.exp(-d2*t) * Math.sin(t*f2 + p2);
            pts.push({x:W/2+ax, y:H/2+ay+50});
            if(pts.length>800) pts.shift();
            
            ctx.beginPath();
            if(pts.length>0) ctx.moveTo(pts[0].x, pts[0].y);
            pts.forEach(p=>ctx.lineTo(p.x,p.y));
            ctx.strokeStyle = strokeColor; ctx.lineWidth = 14; ctx.lineJoin = "round"; ctx.stroke();
            ctx.strokeStyle = color1; ctx.lineWidth = 8; ctx.stroke();
            
            if(Math.random()<0.02) playBounceSound(H/2+ay);
        };
    """
})

for i, s in enumerate(sims):
    content = get_html(s["num"], s["title"], s["mood"], s["bg"], s["c1"], s["c2"], s["c3"], s["pattern"], s["init"], s["extra"])
    path = os.path.join(BASE, f"{s['num']}_{s['title'].lower().replace(' ','_')}_v2.html")
    with open(path, 'w', encoding='utf-8') as f: f.write(content)
print("Generated part 2 corresponding files strictly!")
