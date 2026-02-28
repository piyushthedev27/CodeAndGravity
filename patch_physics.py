
import os, re

BASE = r"d:\Piyush Dev\Development\Python\Automated Physics\simulations\v2"

# ===== FIX 21 - Avalanche: friction .1 not .8, better slope flow =====
AVALANCHE_INIT = '''        function init(){
            engine.gravity.y=1.5; window.score=0;
            let slope=Bodies.rectangle(W*0.35,H*0.43,W*0.88,40,{isStatic:true,angle:-0.28,friction:0.05,plugin:{color:'#222'}});
            let retainWall=Bodies.rectangle(W*0.72,H*0.6,60,350,{isStatic:true,angle:0.35,plugin:{color:'#333'}});
            let floor=Bodies.rectangle(W/2,H+30,W+200,60,{isStatic:true,plugin:{color:'#EAEAEA'}});
            Composite.add(engine.world,[slope,retainWall,floor]);
            for(let i=0;i<80;i++){
                let x=W*0.15+Math.random()*W*0.52, y=H*0.22+Math.random()*H*0.14;
                let r=18+Math.random()*26;
                let col=[color1,color2,color3][i%3];
                let b;
                if(Math.random()<0.5) b=Bodies.circle(x,y-500,r,{restitution:.3,friction:0.1,frictionStatic:0.05,density:.04,plugin:{color:col}});
                else b=Bodies.rectangle(x,y-500,r*1.8,r*1.8,{restitution:.3,friction:0.1,frictionStatic:0.05,density:.04,plugin:{color:col}});
                boulders.push(b); Composite.add(engine.world,b);
            }
            trigger=Bodies.circle(W/2-80,60,38,{density:.25,restitution:.35,friction:.05,plugin:{color:'#FFFFFF'}});
            Body.setVelocity(trigger,{x:4,y:5});
            Composite.add(engine.world,trigger);
            Matter.Events.on(engine,'collisionStart',e=>{
                if(e.pairs.length>0){ window.score+=e.pairs.length; if(window.playSound) window.playSound('hit',.3+Math.random()*.4); }
            });
            requestAnimationFrame(loop);
        }'''

avpath = os.path.join(BASE, "21_avalanche_v2.html")
with open(avpath,'r',encoding='utf-8') as f: av = f.read()
av = re.sub(r'function init\(\)\{.*?\}(\s*init\(\);)', AVALANCHE_INIT + r'\n        \1', av, flags=re.DOTALL)
with open(avpath,'w',encoding='utf-8') as f: f.write(av)
print("Fixed: 21_avalanche_v2.html")

# ===== FIX 20 - Bead Curtain: circular beads, 30 strands x 28 beads, mover at H/2 =====
BEAD_INIT = '''        function init(){
            engine.gravity.y=1.0; window.score=0;
            let numStrings=30, beadsPerString=28, gap=(W-160)/(numStrings-1), startX=80;
            let topRail=Bodies.rectangle(W/2,180,W-100,24,{isStatic:true,plugin:{color:'#333'}});
            Composite.add(engine.world,topRail);
            let colors=["#E63946","#2196F3","#4CAF50","#FF9800"];
            for(let s=0;s<numStrings;s++){
                let sx=startX+s*gap; let prev=null;
                for(let b=0;b<beadsPerString;b++){
                    let by=220+b*60;
                    let bead=Bodies.circle(sx,by,10,{frictionAir:.05,collisionFilter:{group:-1},density:.008,restitution:.2,plugin:{color:colors[s%colors.length]}});
                    Composite.add(engine.world,bead);
                    if(b===0) Composite.add(engine.world,Matter.Constraint.create({pointA:{x:sx,y:196},bodyB:bead,stiffness:.9,length:24,render:{visible:false}}));
                    else Composite.add(engine.world,Matter.Constraint.create({bodyA:prev,bodyB:bead,stiffness:.65,length:60,render:{visible:false}}));
                    prev=bead;
                }
            }
            swinger=Bodies.circle(-80,H/2,48,{frictionAir:.008,restitution:.5,density:.25,plugin:{color:'#111'}});
            Body.setVelocity(swinger,{x:16,y:0});
            Composite.add(engine.world,swinger);
            Matter.Events.on(engine,'afterUpdate',()=>{
                if(swinger.position.x>W+100){ Body.setPosition(swinger,{x:-80,y:H/2}); Body.setVelocity(swinger,{x:16,y:0}); }
                window.score=Composite.allBodies(engine.world).filter(x=>!x.isStatic).length;
            });
            requestAnimationFrame(loop);
        }'''

bdpath = os.path.join(BASE, "20_bead_curtain_v2.html")
with open(bdpath,'r',encoding='utf-8') as f: bd = f.read()
bd = re.sub(r'function init\(\)\{.*?\}(\s*init\(\);)', BEAD_INIT + r'\n        \1', bd, flags=re.DOTALL)
with open(bdpath,'w',encoding='utf-8') as f: f.write(bd)
print("Fixed: 20_bead_curtain_v2.html")

# ===== FIX 18 - Rope Bridge: larger BRIDGE LOAD display 72px =====
BRIDGE_SCORE = '''        function drawScore(){
            ctx.save(); ctx.font="900 72px 'Courier New',Courier,monospace"; ctx.textAlign="center"; ctx.textBaseline="bottom";
            let label="BRIDGE LOAD"; let val=typeof window.score!=='undefined'?window.score:0;
            let txt=label+": "+val+" KG";
            ctx.fillStyle='rgba(0,0,0,0.18)'; ctx.fillText(txt,W/2+4,H-36);
            ctx.lineWidth=8; ctx.strokeStyle='#0D0D0D'; ctx.strokeText(txt,W/2,H-40);
            ctx.fillStyle=color2; ctx.fillText(txt,W/2,H-40); ctx.restore();
        }'''

brpath = os.path.join(BASE, "18_rope_bridge_v2.html")
with open(brpath,'r',encoding='utf-8') as f: br = f.read()
br = re.sub(r'function drawScore\(\)\{.*?\}\s*', BRIDGE_SCORE + '\n        ', br, flags=re.DOTALL)
with open(brpath,'w',encoding='utf-8') as f: f.write(br)
print("Fixed: 18_rope_bridge_v2.html")

print("\nPhysics fixes done!")
