
import os
BASE = r"d:\Piyush Dev\Development\Python\Automated Physics\simulations\v2"

from generate_v2_strict_part2 import get_html, p_horiz, p_rings, p_vert, p_zigzag, p_plus

def p_scattered():
    return "ctx.lineWidth=2; for(let i=0; i<200; i++){ ctx.beginPath(); ctx.arc(Math.abs(Math.sin((i+1)*12)*W), Math.abs(Math.cos(i*30)*H), Math.abs(Math.sin(i*45)*3+1), 0, Math.PI*2); ctx.fill(); }"

def p_triangles():
    return "ctx.lineWidth=2; for(let y=0; y<=H; y+=70) for(let x=0; x<=W; x+=70){ ctx.beginPath(); ctx.moveTo(x,y); ctx.lineTo(x+35,y+60); ctx.lineTo(x-35,y+60); ctx.closePath(); ctx.stroke(); }"

def p_crosshatch():
    return "ctx.lineWidth=2; for(let i=-H; i<=W+H; i+=80){ ctx.beginPath(); ctx.moveTo(i,0); ctx.lineTo(i+H,H); ctx.stroke(); ctx.beginPath(); ctx.moveTo(i,H); ctx.lineTo(i+H,0); ctx.stroke(); }"

def p_dots():
    return "ctx.fillStyle='rgba(0,0,0,0.05)'; for(let x=20; x<=W; x+=60) for(let y=20; y<=H; y+=60){ ctx.beginPath(); ctx.arc(x,y,3,0,Math.PI*2); ctx.fill(); }"

sims = []

# SIM 23: Fluid Balls
sims.append({
    "num":"23", "title":"Fluid Balls", "mood":"relaxed",
    "bg":"#F0F7FF", "c1":"#FF6B35", "c2":"#4ECDC4", "c3":"#45B7D1",
    "pattern": p_scattered(),
    "extra": "",
    "init": """
        engine.gravity.y = 0;
        let w1 = Bodies.rectangle(100, H/2, 200, H, {isStatic:true, render:{fillStyle:'#333'}});
        let w2 = Bodies.rectangle(W-100, H/2, 200, H, {isStatic:true, render:{fillStyle:'#333'}});
        let f = Bodies.rectangle(W/2, H-100, W, 200, {isStatic:true, render:{fillStyle:'#333'}});
        let t = Bodies.rectangle(W/2, 100, W, 200, {isStatic:true, render:{fillStyle:'#333'}});
        World.add(engine.world, [w1,w2,f,t]);
        
        for(let i=0;i<60;i++){
            let b = Bodies.circle(W/2+(Math.random()*400-200), H/2+(Math.random()*800-400), 20+Math.random()*20, {
                restitution:0.95, friction:0.01, frictionAir:0.02, density:0.001,
                render:{fillStyle:[color1,color2,color3][i%3]}
            });
            World.add(engine.world, b);
        }
        
        Events.on(engine, 'beforeUpdate', () => {
            Composite.allBodies(engine.world).forEach(b => {
                if(b.isStatic) return;
                // Lava lamp buoyancy
                let dy = H/2 - b.position.y;
                Body.applyForce(b, b.position, {x:0, y:-dy*0.0000003});
            });
        });
        
        Events.on(engine, 'collisionStart', e=> { e.pairs.forEach(p=>{ if(p.collision.depth>1.5) playBounceSound(p.bodyA.position.y); }); });
    """
})

# SIM 24: Xylophone Drop
sims.append({
    "num":"24", "title":"Xylophone Drop", "mood":"bouncy",
    "bg":"#F5F0FF", "c1":"#FC3A52", "c2":"#08D9D6", "c3":"#F9B208",
    "pattern": p_triangles(),
    "extra": "",
    "init": """
        engine.gravity.y = 1;
        let w1 = Bodies.rectangle(50, H/2, 100, H, {isStatic:true, render:{fillStyle:'#222'}});
        let w2 = Bodies.rectangle(W-50, H/2, 100, H, {isStatic:true, render:{fillStyle:'#222'}});
        World.add(engine.world, [w1,w2]);
        
        let cols = [color1, color2, color3, color1, color2, color3, color1, color2];
        for(let i=0;i<8;i++){
            let bar = Bodies.rectangle(250 + i*70, 400 + i*150, 400 + i*30, 40, {isStatic:true, angle:0.05, render:{fillStyle:cols[i]}});
            bar.noteIdx = i;
            World.add(engine.world, bar);
        }
        
        setInterval(()=>{
            let b = Bodies.circle(150+Math.random()*300, -50, 20, {restitution:0.6, render:{fillStyle:'#FFF'}});
            World.add(engine.world, b);
        }, 1500);
        
        Events.on(engine, 'collisionStart', e=> { 
            e.pairs.forEach(p=>{
                if(p.bodyA.noteIdx!==undefined) { playBounceSound(H - p.bodyA.noteIdx*200); p.bodyA.render.fillStyle='#FFF'; setTimeout(()=>p.bodyA.render.fillStyle=cols[p.bodyA.noteIdx],100); }
                if(p.bodyB.noteIdx!==undefined) { playBounceSound(H - p.bodyB.noteIdx*200); p.bodyB.render.fillStyle='#FFF'; setTimeout(()=>p.bodyB.render.fillStyle=cols[p.bodyB.noteIdx],100); }
            }); 
        });
    """
})

# SIM 25: Triple Pendulum
sims.append({
    "num":"25", "title":"Triple Pendulum", "mood":"chaos",
    "bg":"#FFFFF0", "c1":"#C77DFF", "c2":"#06D6A0", "c3":"#FF9F1C",
    "pattern": p_crosshatch(),
    "extra": "let trails=[]; window.customRender = function(ctx){ trails.forEach(t=>{ ctx.beginPath(); ctx.moveTo(t.pts[0].x, t.pts[0].y); t.pts.forEach(p=>ctx.lineTo(p.x,p.y)); ctx.strokeStyle=t.c; ctx.lineWidth=3; ctx.stroke(); }); };",
    "init": """
        engine.gravity.y = 1;
        let a = Bodies.circle(W/2, 300, 20, {isStatic:true, render:{fillStyle:'#333'}});
        let b1 = Bodies.circle(W/2+1, 550, 30, {density:0.08, frictionAir:0, render:{fillStyle:color1}});
        let b2 = Bodies.circle(W/2+2, 800, 20, {density:0.05, frictionAir:0, render:{fillStyle:color2}});
        let b3 = Bodies.circle(W/2+3, 1050, 10, {density:0.02, frictionAir:0, render:{fillStyle:color3}});
        World.add(engine.world, [a,b1,b2,b3]);
        
        let c1 = Constraint.create({bodyA:a, bodyB:b1, stiffness:1, length:250});
        let c2 = Constraint.create({bodyA:b1, bodyB:b2, stiffness:1, length:250});
        let c3 = Constraint.create({bodyA:b2, bodyB:b3, stiffness:1, length:250});
        World.add(engine.world, [c1,c2,c3]);
        
        trails.push({b:b1, pts:[], c:color1});
        trails.push({b:b2, pts:[], c:color2});
        trails.push({b:b3, pts:[], c:color3});
        
        Events.on(engine, 'beforeUpdate', () => {
            trails.forEach(t => {
                t.pts.push({x:t.b.position.x, y:t.b.position.y});
                if(t.pts.length>500) t.pts.shift();
            });
            if(Math.random()<0.01) {
                // Check if vastly different quadrants manually implies chaotic swing
                let q1 = b1.position.x > W/2; let q2 = b2.position.x > W/2; let q3 = b3.position.x > W/2;
                if(q1!==q2 || q2!==q3) playBounceSound(b3.position.y);
            }
        });
    """
})

# SIM 26: Brick Breaker
sims.append({
    "num":"26", "title":"Brick Breaker", "mood":"bouncy",
    "bg":"#FFF8F0", "c1":"#FF006E", "c2":"#3A86FF", "c3":"#FFBE0B",
    "pattern": p_dots(),
    "extra": "let paddle, ball, score=0, levelUp=false;",
    "init": """
        engine.gravity.y = 0;
        let wL = Bodies.rectangle(20, H/2, 40, H, {isStatic:true});
        let wR = Bodies.rectangle(W-20, H/2, 40, H, {isStatic:true});
        let wT = Bodies.rectangle(W/2, 20, W, 40, {isStatic:true});
        paddle = Bodies.rectangle(W/2, H-150, 250, 40, {isStatic:true, render:{fillStyle:color1}});
        World.add(engine.world, [wL,wR,wT,paddle]);
        
        let cols = [color1, color2, color3, color1, color2, color3];
        for(let r=0;r<6;r++){
            for(let c=0;c<8;c++){
                let br = Bodies.rectangle(130 + c*115, 200 + r*50, 100, 35, {isStatic:true, render:{fillStyle:cols[r]}});
                br.isBrick = true; br.row = r;
                World.add(engine.world, br);
            }
        }
        
        ball = Bodies.circle(W/2, H/2, 20, {restitution:1, frictionAir:0, friction:0, density:0.01, render:{fillStyle:'#FFF'}});
        Body.setVelocity(ball, {x:8, y:12});
        World.add(engine.world, ball);
        
        Events.on(engine, 'beforeUpdate', () => {
            let px = ball.position.x;
            if(px<150) px=150; if(px>W-150) px=W-150;
            // smoothly track X
            Body.setPosition(paddle, {x: paddle.position.x + (px - paddle.position.x)*0.1, y:paddle.position.y});
            
            let vel = ball.velocity;
            let spd = Math.sqrt(vel.x*vel.x + vel.y*vel.y);
            if(spd < 15) { Body.applyForce(ball, ball.position, {x:vel.x*0.0001, y:vel.y*0.0001}); }
            
            if(ball.position.y > H+50) {
                Body.setPosition(ball, {x:W/2, y:H/2}); Body.setVelocity(ball, {x:8,y:12});
            }
        });
        
        Events.on(engine, 'collisionStart', e=> {
            e.pairs.forEach(p=>{
                if(p.bodyA.isBrick || p.bodyB.isBrick){
                    let br = p.bodyA.isBrick ? p.bodyA : p.bodyB;
                    World.remove(engine.world, br);
                    playBounceSound(H - br.row*200);
                    score += 10;
                } else if(p.bodyA===paddle || p.bodyB===paddle) {
                    playBounceSound(H);
                }
            });
        });
        
        let oldHUD = window.hudDraw;
        window.hudDraw = function(ctx, w, h){
            if(oldHUD) oldHUD(ctx, w, h);
            ctx.font="900 60px 'Courier New'"; ctx.fillStyle=strokeColor; ctx.fillText("SCORE: "+score, w/2+6, h-80+6);
            ctx.fillStyle=color2; ctx.fillText("SCORE: "+score, w/2, h-80);
        };
    """
})

for i, s in enumerate(sims):
    content = get_html(s["num"], s["title"], s["mood"], s["bg"], s["c1"], s["c2"], s["c3"], s["pattern"], s["init"], s["extra"])
    path = os.path.join(BASE, f"{s['num']}_{s['title'].lower().replace(' ','_')}_v2.html")
    with open(path, 'w', encoding='utf-8') as f: f.write(content)
print("Generated part 3 corresponding files strictly!")
