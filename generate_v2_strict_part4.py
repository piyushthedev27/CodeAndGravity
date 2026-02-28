
import os
BASE = r"d:\Piyush Dev\Development\Python\Automated Physics\simulations\v2"

from generate_v2_strict_part2 import get_html, p_horiz, p_rings, p_vert, p_zigzag, p_plus
from generate_v2_strict_part3 import p_scattered, p_triangles, p_crosshatch, p_dots

def p_concentric_sq():
    return "ctx.lineWidth=2; for(let s=80; s<=H; s+=80){ ctx.beginPath(); ctx.rect(W/2-s, H/2-s, s*2, s*2); ctx.stroke(); }"

def p_diag():
    return "ctx.lineWidth=2; for(let i=-H; i<=W; i+=60){ ctx.beginPath(); ctx.moveTo(i, 0); ctx.lineTo(i+H, H); ctx.stroke(); }"

def p_hex():
    return "function drawHex(x,y,r){ctx.beginPath(); for(let i=0;i<6;i++){ctx.lineTo(x+r*Math.cos(i*Math.PI/3), y+r*Math.sin(i*Math.PI/3));} ctx.closePath(); ctx.stroke();} ctx.lineWidth=2; let r=50, h=r*Math.sqrt(3); for(let x=0; x<=W/1.5/r; x++) for(let y=0; y<=H/h; y++){ let px=x*r*1.5, py=y*h+(x%2?h/2:0); drawHex(px,py,r); }"

def p_wavy():
    return "ctx.lineWidth=2; for(let y=0; y<=H; y+=70){ ctx.beginPath(); for(let x=0; x<=W; x+=20){ ctx.lineTo(x, y+Math.sin(x*0.05)*12); } ctx.stroke(); }"

sims = []

# SIM 27: Pendulum Wave
sims.append({
    "num":"27", "title":"Pendulum Wave", "mood":"minimal",
    "bg":"#F0FFF4", "c1":"#E63946", "c2":"#2A9D8F", "c3":"#E9C46A",
    "pattern": p_wavy(),
    "extra": "",
    "init": """
        engine.gravity.y = 1;
        let bar = Bodies.rectangle(W/2, 100, W, 40, {isStatic:true, render:{fillStyle:'#333'}});
        World.add(engine.world, bar);
        
        let pends = 15;
        let sx = 200, step = (W-400)/(pends-1);
        for(let i=0;i<pends;i++){
            let L = 250 + i*45;
            let b = Bodies.circle(sx + i*step + Math.sin(1)*L, 100 + Math.cos(1)*L, 15, {frictionAir:0, restitution:1, render:{fillStyle:[color1,color2,color3][i%3]}});
            World.add(engine.world, b);
            World.add(engine.world, Constraint.create({pointA:{x:sx+i*step, y:100}, bodyB:b, length:L, stiffness:1}));
        }
        
        Events.on(engine, 'beforeUpdate', () => {
            if(Math.random()<0.005) playBounceSound(H/2);
        });
    """
})

# SIM 28: Tower of Blocks
sims.append({
    "num":"28", "title":"Tower of Blocks", "mood":"epic",
    "bg":"#FFF0E8", "c1":"#D62828", "c2":"#457B9D", "c3":"#F4A261",
    "pattern": p_concentric_sq(),
    "extra": "let blocks=[];",
    "init": """
        engine.gravity.y = 1;
        let floor = Bodies.rectangle(W/2, H-100, W, 200, {isStatic:true, render:{fillStyle:'#333'}});
        World.add(engine.world, floor);
        
        for(let i=0;i<20;i++){
            let isVert = i%2 === 0;
            if(isVert){
                let b1 = Bodies.rectangle(W/2-40, H-220 - i*40, 30, 110, {friction:0.8, density:0.05, render:{fillStyle:color1}});
                let b2 = Bodies.rectangle(W/2+40, H-220 - i*40, 30, 110, {friction:0.8, density:0.05, render:{fillStyle:color2}});
                blocks.push(b1,b2); World.add(engine.world, [b1,b2]);
            } else {
                let b1 = Bodies.rectangle(W/2, H-220 - i*40, 110, 30, {friction:0.8, density:0.05, render:{fillStyle:color3}});
                blocks.push(b1); World.add(engine.world, b1);
            }
        }
        
        setTimeout(()=>{
            let ball = Bodies.circle(-100, H-150, 40, {density:0.8, render:{fillStyle:color1}});
            Body.setVelocity(ball, {x:35, y:-5});
            World.add(engine.world, ball);
        }, 5000);
        
        Events.on(engine, 'collisionStart', e=> { e.pairs.forEach(p=>{ if(p.collision.depth>2) playDestroy(); }); });
    """
})

# SIM 29: Magnetic Balls
sims.append({
    "num":"29", "title":"Magnetic Balls", "mood":"relaxed",
    "bg":"#F0FAFF", "c1":"#FF4D6D", "c2":"#06D6A0", "c3":"#FFD166",
    "pattern": p_diag(),
    "extra": "let balls=[];",
    "init": """
        engine.gravity.y = 0;
        let w = [
            Bodies.rectangle(20, H/2, 40, H, {isStatic:true}), Bodies.rectangle(W-20, H/2, 40, H, {isStatic:true}),
            Bodies.rectangle(W/2, 20, W, 40, {isStatic:true}), Bodies.rectangle(W/2, H-20, W, 40, {isStatic:true})
        ];
        World.add(engine.world, w);
        
        for(let i=0;i<30;i++){
            let type = i%2; // 0=red, 1=blue
            let b = Bodies.circle(W/2+(Math.random()*600-300), H/2+(Math.random()*600-300), 20, {
                frictionAir:0.02, render:{fillStyle: type===0?color1:color2}
            });
            b.mType = type;
            balls.push(b); World.add(engine.world, b);
        }
        
        Events.on(engine, 'beforeUpdate', () => {
            for(let i=0;i<balls.length;i++){
                for(let j=i+1;j<balls.length;j++){
                    let b1 = balls[i], b2 = balls[j];
                    let dx = b2.position.x - b1.position.x, dy = b2.position.y - b1.position.y;
                    let dsq = dx*dx + dy*dy;
                    if(dsq > 900 && dsq < 90000){
                        let d = Math.sqrt(dsq);
                        let force = 0.5 / dsq; 
                        if(b1.mType !== b2.mType) force *= -1; // repel if diff? no, red attracts blue in description.
                        Body.applyForce(b1, b1.position, {x: force*(dx/d), y: force*(dy/d)});
                        Body.applyForce(b2, b2.position, {x: -force*(dx/d), y: -force*(dy/d)});
                    }
                }
            }
        });
        
        Events.on(engine, 'collisionStart', e=> { e.pairs.forEach(p=>{ if(p.collision.depth>2) playBounceSound(p.bodyA.position.y); }); });
    """
})

# SIM 30: Spiral Cascade
sims.append({
    "num":"30", "title":"Spiral Cascade", "mood":"bouncy",
    "bg":"#FFF0F5", "c1":"#FF6B35", "c2":"#4ECDC4", "c3":"#45B7D1",
    "pattern": p_hex(),
    "extra": "let balls=[];",
    "init": """
        engine.gravity.y = 1;
        let w = [
            Bodies.rectangle(20, H/2, 40, H, {isStatic:true, friction:0}), 
            Bodies.rectangle(W-20, H/2, 40, H, {isStatic:true, friction:0})
        ];
        World.add(engine.world, w);
        
        for(let i=0;i<12;i++){
            let isLeft = i%2===0;
            let ang = isLeft ? 0.2 : -0.2;
            let cx = isLeft ? 300 : W-300;
            let rp = Bodies.rectangle(cx, 250 + i*130, 500, 30, {isStatic:true, angle:ang, friction:0, render:{fillStyle: [color1,color2,color3][i%3]}});
            rp.rampIdx = i;
            World.add(engine.world, rp);
        }
        
        setInterval(()=>{
            if(balls.length>10) return;
            let b = Bodies.circle(W/2, 80, 25, {restitution:0.6, friction:0, render:{fillStyle:'#FFF'}});
            balls.push(b); World.add(engine.world, b);
        }, 3000);
        
        Events.on(engine, 'beforeUpdate', () => {
            for(let i=balls.length-1; i>=0; i--){
                let b = balls[i];
                if(b.position.y > H+50) {
                    Body.setPosition(b, {x:W/2, y:80}); Body.setVelocity(b, {x:0, y:-5});
                }
            }
        });
        
        Events.on(engine, 'collisionStart', e=> { 
            e.pairs.forEach(p=>{ 
                if((p.bodyA.rampIdx!==undefined || p.bodyB.rampIdx!==undefined) && p.collision.depth>1) {
                    let rx = p.bodyA.rampIdx !== undefined ? p.bodyA.rampIdx : p.bodyB.rampIdx;
                    playBounceSound(H - rx*100);
                    if(p.bodyA.circleRadius) p.bodyA.render.fillStyle = [color1,color2,color3][rx%3];
                    if(p.bodyB.circleRadius) p.bodyB.render.fillStyle = [color1,color2,color3][rx%3];
                }
            }); 
        });
    """
})

for i, s in enumerate(sims):
    content = get_html(s["num"], s["title"], s["mood"], s["bg"], s["c1"], s["c2"], s["c3"], s["pattern"], s["init"], s["extra"])
    path = os.path.join(BASE, f"{s['num']}_{s['title'].lower().replace(' ','_')}_v2.html")
    with open(path, 'w', encoding='utf-8') as f: f.write(content)
print("Generated part 4 final V2 corresponding files strictly!")
