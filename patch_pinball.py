
import os

BASE = r"d:\Piyush Dev\Development\Python\Automated Physics\simulations\v2"

# ============================================================
# FIX 17 - Pinball Machine: ball from bottom, centered score,
#           power flipper kicks, no double rAF
# ============================================================
PINBALL = r"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Pinball Machine</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { background: #F0F4FF; display: flex; justify-content: center; align-items: center; width: 100vw; height: 100vh; overflow: hidden; }
        canvas { display: block; max-width: 100vw; max-height: 100vh; object-fit: contain; }
    </style>
</head>
<body>
    <canvas id="c"></canvas>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/matter-js/0.19.0/matter.min.js"></script>
    <script>
        const W=1080, H=1920, DPR=Math.min(window.devicePixelRatio||1,2);
        const canvas=document.getElementById('c'), ctx=canvas.getContext('2d');
        canvas.width=W*DPR; canvas.height=H*DPR; canvas.style.width=W+'px'; canvas.style.height=H+'px';
        ctx.scale(DPR,DPR);

        const color1="#FF006E", color2="#3A86FF", color3="#FFBE0B", bgColor="#F0F4FF";
        const Engine=Matter.Engine, Bodies=Matter.Bodies, Composite=Matter.Composite, Body=Matter.Body;
        const engine=Engine.create();
        engine.gravity.y=1.5;
        window.score=0;

        function drawFlatCircle(x,y,r,col){
            ctx.fillStyle='rgba(0,0,0,0.18)'; ctx.beginPath(); ctx.arc(x+5,y+5,r,0,Math.PI*2); ctx.fill();
            ctx.fillStyle=col; ctx.beginPath(); ctx.arc(x,y,r,0,Math.PI*2); ctx.fill();
            ctx.strokeStyle='#0D0D0D'; ctx.lineWidth=2; ctx.stroke();
        }
        function drawPoly(b,col){
            ctx.fillStyle='rgba(0,0,0,0.18)'; ctx.beginPath(); ctx.moveTo(b.vertices[0].x+5,b.vertices[0].y+5);
            for(let j=1;j<b.vertices.length;j++) ctx.lineTo(b.vertices[j].x+5,b.vertices[j].y+5); ctx.closePath(); ctx.fill();
            ctx.fillStyle=col; ctx.beginPath(); ctx.moveTo(b.vertices[0].x,b.vertices[0].y);
            for(let j=1;j<b.vertices.length;j++) ctx.lineTo(b.vertices[j].x,b.vertices[j].y); ctx.closePath(); ctx.fill();
            ctx.strokeStyle='#0D0D0D'; ctx.lineWidth=2; ctx.stroke();
        }
        function drawRetroBg(){
            ctx.fillStyle=bgColor; ctx.fillRect(0,0,W,H);
            ctx.strokeStyle="rgba(0,0,0,0.07)"; ctx.lineWidth=2;
            for(let i=0;i<24;i++){let a=(i/24)*Math.PI*2; ctx.beginPath(); ctx.moveTo(W/2,H/2); ctx.lineTo(W/2+Math.cos(a)*W,H/2+Math.sin(a)*W); ctx.stroke();}
        }
        function drawTitle(){
            ctx.save(); ctx.font="900 88px 'Courier New',Courier,monospace"; ctx.textAlign="center"; ctx.textBaseline="middle"; ctx.lineJoin="round";
            ctx.fillStyle='rgba(0,0,0,0.18)'; ctx.fillText("Pinball Machine",W/2+6,108);
            ctx.lineWidth=12; ctx.strokeStyle='#0D0D0D'; ctx.strokeText("Pinball Machine",W/2,100);
            ctx.fillStyle=color1; ctx.fillText("Pinball Machine",W/2,100); ctx.restore();
        }
        function drawScore(){
            ctx.save(); ctx.font="900 80px 'Courier New',Courier,monospace"; ctx.textAlign="center"; ctx.textBaseline="bottom";
            let txt="SCORE: "+window.score;
            ctx.fillStyle='rgba(0,0,0,0.18)'; ctx.fillText(txt,W/2+4,H-36);
            ctx.lineWidth=8; ctx.strokeStyle='#0D0D0D'; ctx.strokeText(txt,W/2,H-40);
            ctx.fillStyle=color1; ctx.fillText(txt,W/2,H-40); ctx.restore();
        }

        let lf, rf, bmps=[], ball, particles=[];

        function createParticles(x,y,col){
            for(let i=0;i<6;i++) particles.push({x,y,vx:(Math.random()-.5)*20,vy:(Math.random()-.5)*20,life:1,color:col});
        }
        function spawnBall(){
            if(ball) Composite.remove(engine.world,ball);
            ball=Bodies.circle(W/2,H-230,20,{restitution:.8,friction:.05,frictionAir:.005,plugin:{color:'#FFFFFF'}});
            Body.setVelocity(ball,{x:(Math.random()*4-2),y:-28});
            Composite.add(engine.world,ball);
        }

        function renderScene(){
            drawRetroBg();
            let bodies=Composite.allBodies(engine.world);
            for(let b of bodies){
                if(b.render&&b.render.visible===false) continue;
                let col=(b.plugin&&b.plugin.color)?b.plugin.color:color1;
                if(b.circleRadius) drawFlatCircle(b.position.x,b.position.y,b.circleRadius,col);
                else if(b.vertices&&b.vertices.length>0) drawPoly(b,col);
            }
            // Particles
            for(let i=particles.length-1;i>=0;i--){
                let p=particles[i]; p.x+=p.vx; p.y+=p.vy; p.life-=0.05;
                if(p.life<=0){particles.splice(i,1);continue;}
                ctx.globalAlpha=p.life; drawFlatCircle(p.x,p.y,6,p.color); ctx.globalAlpha=1;
            }
            drawTitle(); drawScore();
            // Ball out of bounds: respawn
            if(ball&&ball.position.y>H+80) spawnBall();
            Engine.update(engine,1000/60);
        }
        function loop(){ renderScene(); requestAnimationFrame(loop); }

        function init(){
            // Walls
            let walls=[
                Bodies.rectangle(W/2,H+30,W,60,{isStatic:true,plugin:{color:'#333'}}),
                Bodies.rectangle(25,H/2,50,H,{isStatic:true,plugin:{color:'#222'}}),
                Bodies.rectangle(W-25,H/2,50,H,{isStatic:true,plugin:{color:'#222'}}),
                Bodies.rectangle(W/2,25,W,50,{isStatic:true,plugin:{color:'#222'}}),
                // Funnel slants
                Bodies.rectangle(W/2-290,H-190,400,28,{isStatic:true,angle:Math.PI/4.8,plugin:{color:'#222'}}),
                Bodies.rectangle(W/2+290,H-190,400,28,{isStatic:true,angle:-Math.PI/4.8,plugin:{color:'#222'}}),
            ];
            Composite.add(engine.world,walls);

            // Flippers
            lf=Bodies.rectangle(W/2-180,H-110,220,28,{plugin:{color:color2},frictionAir:.05});
            rf=Bodies.rectangle(W/2+180,H-110,220,28,{plugin:{color:color1},frictionAir:.05});
            Composite.add(engine.world,[lf,rf,
                Matter.Constraint.create({pointA:{x:W/2-280,y:H-110},bodyB:lf,pointB:{x:-90,y:0},stiffness:1,render:{visible:false}}),
                Matter.Constraint.create({pointA:{x:W/2+280,y:H-110},bodyB:rf,pointB:{x:90,y:0},stiffness:1,render:{visible:false}})
            ]);

            // Bumpers
            bmps=[
                Bodies.circle(W/2,H/2-100,55,{isStatic:true,restitution:1.6,plugin:{color:color1}}),
                Bodies.circle(W/2-220,H/2-280,48,{isStatic:true,restitution:1.6,plugin:{color:color3}}),
                Bodies.circle(W/2+220,H/2-280,48,{isStatic:true,restitution:1.6,plugin:{color:color3}}),
                Bodies.circle(W/2-220,H/2+60,44,{isStatic:true,restitution:1.6,plugin:{color:color2}}),
                Bodies.circle(W/2+220,H/2+60,44,{isStatic:true,restitution:1.6,plugin:{color:color2}}),
                Bodies.circle(W/2,H/2-480,44,{isStatic:true,restitution:1.6,plugin:{color:color1}}),
            ];
            Composite.add(engine.world,bmps);

            // Auto-flipper + power kick logic
            Matter.Events.on(engine,'beforeUpdate',()=>{
                // Return flippers gently
                Body.setAngle(lf, lf.angle + (0 - lf.angle)*0.2);
                Body.setAngle(rf, rf.angle + (0 - rf.angle)*0.2);
                if(!ball) return;
                let bx=ball.position.x, by=ball.position.y;
                // Power kick when ball is near flippers
                if(by>H-300 && by<H-80){
                    if(bx<W/2 && by>H-230){ Body.setAngularVelocity(lf,-0.7); }
                    if(bx>W/2 && by>H-230){ Body.setAngularVelocity(rf,0.7); }
                }
            });
            Matter.Events.on(engine,'collisionStart',e=>{
                e.pairs.forEach(p=>{
                    // Bumper hit
                    if(bmps.includes(p.bodyA)||bmps.includes(p.bodyB)){
                        window.score+=50; createParticles((p.bodyA.position.x+p.bodyB.position.x)/2,(p.bodyA.position.y+p.bodyB.position.y)/2,color3);
                    }
                    // Flipper hit -> power kick upward
                    if(ball&&(p.bodyA===lf||p.bodyA===rf||p.bodyB===lf||p.bodyB===rf)){
                        let vy=-30-Math.random()*8;
                        Body.setVelocity(ball,{x:ball.velocity.x,y:vy});
                    }
                });
            });

            spawnBall();
        }
        init();
        requestAnimationFrame(loop);
        if(window.HUD) window.HUD.init('02','Pinball Machine');
        if(window.initRecordingStudio) window.initRecordingStudio(canvas);
    </script>
</body>
</html>"""

with open(os.path.join(BASE,"17_pinball_machine_v2.html"),'w',encoding='utf-8') as f:
    f.write(PINBALL)
print("Fixed: 17_pinball_machine_v2.html")
