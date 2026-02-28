
import os

BASE = r"d:\Piyush Dev\Development\Python\Automated Physics\simulations\v2"
os.makedirs(BASE, exist_ok=True)

def html(num_str, title, bg, c1, c2, c3, hud_id, init_code, extra_draw="", extra_vars="", title_y=150):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ background: {bg}; display: flex; justify-content: center; align-items: center; width: 100vw; height: 100vh; overflow: hidden; font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif; }}
        canvas {{ display: block; max-width: 100vw; max-height: 100vh; object-fit: contain; }}
        body.rotated canvas {{ transform: rotate(90deg); }}
    </style>
</head>
<body>
    <canvas id="c"></canvas>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/animejs/3.2.1/anime.min.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.2/gsap.min.js"></script>
    <script src="../ambient.js"></script>
    <script src="../bg.js"></script>
    <script src="../hud.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/matter-js/0.19.0/matter.min.js"></script>
    <script>
        const W = 1080, H = 1920;
        const DPR = Math.min(window.devicePixelRatio || 1, 2);
        const canvas = document.getElementById('c');
        const ctx = canvas.getContext('2d');
        canvas.width = W * DPR; canvas.height = H * DPR;
        canvas.style.width = W + 'px'; canvas.style.height = H + 'px';
        ctx.scale(DPR, DPR);

        const color1 = "{c1}", color2 = "{c2}", color3 = "{c3}", bgColor = "{bg}";
        const Engine = Matter.Engine, Bodies = Matter.Bodies, Composite = Matter.Composite, Body = Matter.Body, Vector = Matter.Vector;
        const engine = Engine.create();
        window.score = 0;
        {extra_vars}

        function drawFlatRect(x, y, w, h, col) {{
            ctx.fillStyle = 'rgba(0,0,0,0.15)'; ctx.fillRect(x+4, y+4, w, h);
            ctx.fillStyle = col; ctx.fillRect(x, y, w, h);
            ctx.strokeStyle = '#0D0D0D'; ctx.lineWidth = 2; ctx.strokeRect(x, y, w, h);
        }}
        function drawPoly(b, col) {{
            ctx.fillStyle = 'rgba(0,0,0,0.15)'; ctx.beginPath(); ctx.moveTo(b.vertices[0].x+4, b.vertices[0].y+4);
            for(let j=1;j<b.vertices.length;j++) ctx.lineTo(b.vertices[j].x+4, b.vertices[j].y+4); ctx.closePath(); ctx.fill();
            ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(b.vertices[0].x, b.vertices[0].y);
            for(let j=1;j<b.vertices.length;j++) ctx.lineTo(b.vertices[j].x, b.vertices[j].y); ctx.closePath(); ctx.fill();
            ctx.strokeStyle = '#0D0D0D'; ctx.lineWidth = 2; ctx.stroke();
        }}
        function drawFlatCircle(x, y, r, col) {{
            ctx.fillStyle = 'rgba(0,0,0,0.15)'; ctx.beginPath(); ctx.arc(x+4,y+4,r,0,Math.PI*2); ctx.fill();
            ctx.fillStyle = col; ctx.beginPath(); ctx.arc(x,y,r,0,Math.PI*2); ctx.fill();
            ctx.strokeStyle = '#0D0D0D'; ctx.lineWidth = 2; ctx.stroke();
        }}
        function drawRetroBg() {{
            ctx.fillStyle = bgColor; ctx.fillRect(0,0,W,H);
            ctx.strokeStyle = "rgba(0,0,0,0.08)"; ctx.lineWidth = 2;
            for(let i=0;i<24;i++){{ let a=(i/24)*Math.PI*2; ctx.beginPath(); ctx.moveTo(W/2,H/2); ctx.lineTo(W/2+Math.cos(a)*W,H/2+Math.sin(a)*W); ctx.stroke(); }}
        }}
        function drawTitle() {{
            ctx.save();
            ctx.font = "bold 80px 'Helvetica Neue', Helvetica, Arial, sans-serif";
            ctx.textAlign = "center"; ctx.textBaseline = "middle";
            ctx.fillStyle = 'rgba(0,0,0,0.15)'; ctx.fillText("{title}", W/2+4, 100+4);
            ctx.fillStyle = color1; ctx.fillText("{title}", W/2, 100);
            ctx.restore();
        }}
        function drawScore() {{
            ctx.save();
            ctx.font = "bold 60px 'Helvetica Neue', Helvetica, Arial, sans-serif";
            ctx.textAlign = "left"; ctx.textBaseline = "bottom";
            let label = typeof window.getHudLabel!=='undefined' ? window.getHudLabel() : "SCORE";
            let val = typeof window.score!=='undefined' ? window.score : 0;
            let txt = label + ": " + val;
            if(label==="LOAD"||label==="BRIDGE LOAD") txt += " KG";
            ctx.fillStyle = color1; ctx.fillText(txt, 40, H - 40);
            ctx.restore();
        }}

        {extra_draw}

        function renderScene() {{
            drawRetroBg();
            let bodies = Composite.allBodies(engine.world);
            for(let b of bodies) {{
                if(b.render && b.render.visible===false) continue;
                let col = (b.plugin && b.plugin.color) ? b.plugin.color : color1;
                if(b.circleRadius) drawFlatCircle(b.position.x, b.position.y, b.circleRadius, col);
                else if(b.vertices && b.vertices.length>0) drawPoly(b, col);
            }}
            let cons = Composite.allConstraints(engine.world);
            for(let c of cons) {{
                if(c.render && c.render.visible===false) continue;
                let bA=c.bodyA, bB=c.bodyB, pA=c.pointA, pB=c.pointB;
                let sx=bA?bA.position.x+pA.x:pA.x, sy=bA?bA.position.y+pA.y:pA.y;
                let ex=bB?bB.position.x+pB.x:pB.x, ey=bB?bB.position.y+pB.y:pB.y;
                ctx.beginPath(); ctx.moveTo(sx,sy); ctx.lineTo(ex,ey); ctx.strokeStyle='#0D0D0D'; ctx.lineWidth=4; ctx.stroke();
            }}
            drawTitle();
            drawScore();
            Engine.update(engine, 1000/60);
        }}
        function loop() {{ renderScene(); requestAnimationFrame(loop); }}

        function init() {{
            {init_code}
            requestAnimationFrame(loop);
        }}
        init();
        if(window.HUD) window.HUD.init('{hud_id}', '{title}');
        if(window.initRecordingStudio) window.initRecordingStudio(canvas);
    </script>
</body>
</html>"""

# ===== SIMULATION DEFINITIONS =====

sims = {}

# 16 - Chain Wrecking Ball
sims["16_chain_wrecking_ball_v2.html"] = html(
    "16", "Chain Wrecking Ball", "#FFF5F0", "#C77DFF", "#06D6A0", "#FF9F1C", "01",
    extra_vars="let chainLinks=[],chainConsts=[],ball,anchor,bricks=[],particles=[],rebuilding=false,moveDir=1;",
    extra_draw="""
        function createParticles(x,y,col){for(let i=0;i<6;i++) particles.push({x,y,vx:(Math.random()-.5)*18,vy:(Math.random()-.5)*18,life:1,color:col});}
        function buildWall(){
            rebuilding=true;
            let cols=10,rows=5,bw=44,bh=68,startX=W-cols*bw-60,startY=100;
            for(let c=0;c<cols;c++) for(let r=0;r<rows;r++){
                let col=[color1,color2,color3][(c+r)%3];
                let brick=Bodies.rectangle(startX+c*bw+bw/2,startY+r*bh+bh/2-Math.random()*600,bw-3,bh-3,{friction:.8,restitution:.1,density:.05,plugin:{color:col,row:r}});
                bricks.push(brick); Composite.add(engine.world,brick);
            }
            setTimeout(()=>{rebuilding=false;},3000);
        }
    """,
    init_code="""
        engine.gravity.y=1.0; window.score=0;
        let floor=Bodies.rectangle(W/2,H,W+200,100,{isStatic:true,plugin:{color:'#EAEAEA'}});
        anchor=Bodies.rectangle(W/2,80,100,40,{isStatic:true,plugin:{color:'#222'}});
        Composite.add(engine.world,[floor,anchor]);
        let prev=anchor;
        for(let i=0;i<10;i++){
            let link=Bodies.circle(W/2,80+i*50+30,10,{collisionFilter:{group:-1},density:.05,plugin:{color:'#555'}});
            chainLinks.push(link); Composite.add(engine.world,link);
            let c=Matter.Constraint.create({bodyA:prev,bodyB:link,stiffness:.1,length:50});
            chainConsts.push(c); Composite.add(engine.world,c); prev=link;
        }
        ball=Bodies.circle(W/2,80+10*50+80,80,{collisionFilter:{group:-1},density:.5,restitution:.2,frictionAir:.005,plugin:{color:color1}});
        Composite.add(engine.world,ball);
        Composite.add(engine.world,Matter.Constraint.create({bodyA:prev,bodyB:ball,stiffness:.1,length:80}));
        buildWall();
        Body.setPosition(ball,{x:W/2-450,y:350});
        Matter.Events.on(engine,'beforeUpdate',()=>{
            let ax=anchor.position.x+moveDir*9; if(ax>W/2+120) moveDir=-1; else if(ax<W/2-450) moveDir=1;
            Body.setPosition(anchor,{x:ax,y:80});
        });
        Matter.Events.on(engine,'collisionStart',e=>{
            e.pairs.forEach(p=>{
                let b=bricks.find(x=>x===p.bodyA||x===p.bodyB);
                if(b&&!b.isStatic&&(p.bodyA===ball||p.bodyB===ball)){
                    createParticles(b.position.x,b.position.y,b.plugin.color);
                    if(window.playSound) window.playSound('hit',.5+(b.plugin.row||0)*.1);
                    window.score+=10;
                }
            });
        });
        // extra: render particles on top
        const origRender=renderScene;
        renderScene=function(){
            origRender();
            for(let i=particles.length-1;i>=0;i--){
                let pt=particles[i]; pt.x+=pt.vx; pt.y+=pt.vy; pt.life-=.04;
                if(pt.life<=0){particles.splice(i,1);continue;}
                ctx.globalAlpha=pt.life; drawFlatRect(pt.x-5,pt.y-5,10,10,pt.color); ctx.globalAlpha=1;
            }
            for(let i=bricks.length-1;i>=0;i--) if(bricks[i].position.y>H+100){Composite.remove(engine.world,bricks[i]);bricks.splice(i,1);}
            if(!rebuilding&&bricks.length===0) buildWall();
        };
    """
)

# 17 - Pinball Machine
sims["17_pinball_machine_v2.html"] = html(
    "17","Pinball Machine","#F0F4FF","#FF006E","#3A86FF","#FFBE0B","02",
    extra_vars="let lf,rf,bmps=[];",
    init_code="""
        engine.gravity.y=1.2; window.score=0;
        let walls=[
            Bodies.rectangle(W/2,H+25,W,50,{isStatic:true,plugin:{color:'#EAEAEA'}}),
            Bodies.rectangle(-25,H/2,50,H,{isStatic:true,plugin:{color:'#222'}}),
            Bodies.rectangle(W+25,H/2,50,H,{isStatic:true,plugin:{color:'#222'}}),
            Bodies.rectangle(W/2,25,W,50,{isStatic:true,plugin:{color:'#222'}}),
            Bodies.rectangle(W/2-280,H-160,380,30,{isStatic:true,angle:Math.PI/5,plugin:{color:'#222'}}),
            Bodies.rectangle(W/2+280,H-160,380,30,{isStatic:true,angle:-Math.PI/5,plugin:{color:'#222'}})
        ];
        Composite.add(engine.world,walls);
        lf=Bodies.rectangle(W/2-160,H-80,200,28,{plugin:{color:color2}});
        rf=Bodies.rectangle(W/2+160,H-80,200,28,{plugin:{color:color1}});
        Composite.add(engine.world,[lf,rf,
            Matter.Constraint.create({pointA:{x:W/2-250,y:H-80},bodyB:lf,pointB:{x:-80,y:0},stiffness:1,render:{visible:false}}),
            Matter.Constraint.create({pointA:{x:W/2+250,y:H-80},bodyB:rf,pointB:{x:80,y:0},stiffness:1,render:{visible:false}})
        ]);
        bmps=[
            Bodies.circle(W/2,H/2-200,55,{isStatic:true,restitution:1.5,plugin:{color:color1}}),
            Bodies.circle(W/2-200,H/2-350,45,{isStatic:true,restitution:1.5,plugin:{color:color3}}),
            Bodies.circle(W/2+200,H/2-350,45,{isStatic:true,restitution:1.5,plugin:{color:color3}}),
            Bodies.circle(W/2-200,H/2-100,40,{isStatic:true,restitution:1.5,plugin:{color:color2}}),
            Bodies.circle(W/2+200,H/2-100,40,{isStatic:true,restitution:1.5,plugin:{color:color2}}),
            Bodies.circle(W/2,H/2-500,40,{isStatic:true,restitution:1.5,plugin:{color:color1}})
        ];
        Composite.add(engine.world,bmps);
        setInterval(()=>{
            let b=Bodies.circle(W/2+(Math.random()*100-50),H*.2,18,{restitution:.8,plugin:{color:'#FFFFFF'}});
            Body.setVelocity(b,{x:(Math.random()*4-2),y:-12});
            Composite.add(engine.world,b);
            let all=Composite.allBodies(engine.world).filter(x=>!x.isStatic);
            if(all.length>12) Composite.remove(engine.world,all[0]);
        },2000);
        Matter.Events.on(engine,'beforeUpdate',()=>{
            Body.setAngle(lf,Math.max(-0.5,lf.angle-0.1));
            Body.setAngle(rf,Math.min(0.5,rf.angle+0.1));
            let moving=Composite.allBodies(engine.world).filter(x=>!x.isStatic&&!bmps.includes(x));
            moving.forEach(b=>{
                if(b.position.y>H-280&&b.position.y<H-100){
                    if(b.position.x<W/2) Body.setAngularVelocity(lf,-0.5);
                    else Body.setAngularVelocity(rf,0.5);
                }
            });
        });
        Matter.Events.on(engine,'collisionStart',e=>{
            e.pairs.forEach(p=>{
                if(bmps.includes(p.bodyA)||bmps.includes(p.bodyB)){ window.score+=50; if(window.playSound) window.playSound('pop',0.8); }
            });
        });
    """
)

# 18 - Rope Bridge
sims["18_rope_bridge_v2.html"] = html(
    "18","Rope Bridge","#F5FFF5","#E63946","#2A9D8F","#E9C46A","03",
    extra_vars="let planks=[],totalLoad=0; window.getHudLabel=()=>'BRIDGE LOAD';",
    init_code="""
        engine.gravity.y=1.2; window.score=0; totalLoad=0;
        let anchorL=Bodies.rectangle(60,H*0.5,40,400,{isStatic:true,plugin:{color:'#555'}}),
            anchorR=Bodies.rectangle(W-60,H*0.5,40,400,{isStatic:true,plugin:{color:'#555'}});
        Composite.add(engine.world,[anchorL,anchorR]);
        let floor=Bodies.rectangle(W/2,H+25,W+200,50,{isStatic:true,plugin:{color:'#EAEAEA'}});
        Composite.add(engine.world,floor);
        let numPlanks=20,plankW=46,plankH=20,startX=90,endX=W-90,spanY=H*0.5;
        let plankSpacing=(endX-startX)/(numPlanks-1);
        let prev=anchorL;
        for(let i=0;i<numPlanks;i++){
            let px=startX+i*plankSpacing;
            let py=spanY + Math.sin(Math.PI*i/(numPlanks-1))*120;
            let p=Bodies.rectangle(px,py,plankW,plankH,{friction:.8,frictionAir:.03,restitution:.1,density:.02,plugin:{color:color2}});
            planks.push(p); Composite.add(engine.world,p);
            let pB=i===0?anchorL:planks[i-1];
            Composite.add(engine.world,Matter.Constraint.create({bodyA:pB,bodyB:p,pointA:{x:(i===0?20:plankW/2-2),y:0},pointB:{x:-plankW/2+2,y:0},stiffness:.6,length:4}));
            if(i===numPlanks-1) Composite.add(engine.world,Matter.Constraint.create({bodyA:p,bodyB:anchorR,pointA:{x:plankW/2-2,y:0},pointB:{x:-20,y:0},stiffness:.6,length:4}));
        }
        setInterval(()=>{
            let bx=planks[Math.floor(Math.random()*planks.length)].position.x;
            let mass=20+Math.floor(Math.random()*80);
            let ball=Bodies.circle(bx,200,18,{restitution:.3,density:.05,plugin:{color:color1}});
            Composite.add(engine.world,ball);
            totalLoad+=mass; window.score=totalLoad;
            if(window.playSound) window.playSound('hit',.5);
        },2000);
    """
)

# 19 - Orbital Gravity
sims["19_orbital_gravity_v2.html"] = html(
    "19","Orbital Gravity","#FAF0FF","#F72585","#4CC9F0","#FFBE0B","04",
    extra_vars="let planets=[],trails=[]; window.getHudLabel=()=>'ORBITS';",
    extra_draw="""
        function drawTrails(){ planets.forEach((p,i)=>{ let t=trails[i]; if(!t||t.length<2) return; ctx.beginPath(); ctx.moveTo(t[0].x,t[0].y); for(let j=1;j<t.length;j++) ctx.lineTo(t[j].x,t[j].y); ctx.strokeStyle=[color1,color2,color3,color1,color2][i%3]; ctx.lineWidth=2; ctx.globalAlpha=.5; ctx.stroke(); ctx.globalAlpha=1; }); }
    """,
    init_code="""
        engine.gravity.y=0; engine.gravity.x=0; window.score=0;
        let G=6e-5;
        let sun=Bodies.circle(W/2,H/2,55,{isStatic:true,plugin:{color:color3}});
        Composite.add(engine.world,sun);
        let planetData=[
            {r:220,speed:5.0,radius:22,col:color1},
            {r:380,speed:3.8,radius:18,col:color2},
            {r:520,speed:3.0,radius:25,col:color1},
            {r:680,speed:2.4,radius:16,col:color3},
            {r:820,speed:2.0,radius:20,col:color2},
        ];
        planetData.forEach((pd,i)=>{
            let ang=Math.random()*Math.PI*2;
            let px=W/2+Math.cos(ang)*pd.r, py=H/2+Math.sin(ang)*pd.r;
            let p=Bodies.circle(px,py,pd.radius,{frictionAir:0,restitution:1,plugin:{color:pd.col}});
            let vx=pd.speed*Math.sin(ang)*-1, vy=pd.speed*Math.cos(ang);
            Body.setVelocity(p,{x:vx,y:vy});
            planets.push(p); trails.push([]);
            Composite.add(engine.world,p);
        });
        // Asteroids
        for(let i=0;i<8;i++){
            let ang=Math.random()*Math.PI*2, r=900+Math.random()*200;
            let px=W/2+Math.cos(ang)*r, py=H/2+Math.sin(ang)*r;
            let p=Bodies.circle(px,py,8,{frictionAir:0,restitution:1,plugin:{color:'#888'}});
            let spd=1.5+Math.random();
            Body.setVelocity(p,{x:spd*Math.sin(ang)*-1,y:spd*Math.cos(ang)});
            planets.push(p); trails.push([]);
            Composite.add(engine.world,p);
        }
        Matter.Events.on(engine,'beforeUpdate',()=>{
            let sunM=1e8;
            planets.forEach((p,i)=>{
                let dx=sun.position.x-p.position.x, dy=sun.position.y-p.position.y;
                let d=Math.sqrt(dx*dx+dy*dy)+1;
                let f=G*sunM/(d*d);
                Body.applyForce(p,p.position,{x:dx/d*f,y:dy/d*f});
                // Record trail
                if(!trails[i]) trails[i]=[];
                trails[i].push({x:p.position.x,y:p.position.y});
                if(trails[i].length>180) trails[i].shift();
                // Remove if too far
                if(d>1300) { Body.setPosition(p,{x:W/2+(Math.random()*200-100),y:H/4}); trails[i]=[]; }
            });
            window.score=planets.length;
        });
        // Override renderScene to draw trails
        const _orig=renderScene;
        renderScene=function(){ _orig(); drawTrails(); };
    """
)

# 20 - Bead Curtain
sims["20_bead_curtain_v2.html"] = html(
    "20","Bead Curtain","#FFFBF0","#FF4D6D","#06D6A0","#FFD166","05",
    extra_vars="let swinger; window.getHudLabel=()=>'BEADS';",
    init_code="""
        engine.gravity.y=1.0; window.score=0;
        let numStrings=12,beadsPerString=10,bw=30,bh=H*0.6,startX=160,gap=(W-320)/(numStrings-1);
        let topRail=Bodies.rectangle(W/2,200,W-200,20,{isStatic:true,plugin:{color:'#333'}});
        Composite.add(engine.world,topRail);
        for(let s=0;s<numStrings;s++){
            let sx=startX+s*gap; let prev=null;
            for(let b=0;b<beadsPerString;b++){
                let by=240+b*80;
                let beadCol=[color1,color2,color3][s%3];
                let bead=Bodies.circle(sx,by,14,{frictionAir:.04,collisionFilter:{group:-1},density:.01,plugin:{color:beadCol}});
                Composite.add(engine.world,bead);
                if(b===0) Composite.add(engine.world,Matter.Constraint.create({pointA:{x:sx,y:220},bodyB:bead,stiffness:.8,length:20}));
                else Composite.add(engine.world,Matter.Constraint.create({bodyA:prev,bodyB:bead,stiffness:.6,length:80}));
                prev=bead;
            }
        }
        swinger=Bodies.circle(-100,H*.45,40,{frictionAir:.01,restitution:.4,density:.2,plugin:{color:'#111'}});
        Composite.add(engine.world,swinger);
        Body.setVelocity(swinger,{x:14,y:0});
        Matter.Events.on(engine,'afterUpdate',()=>{
            if(swinger.position.x>W+100){ Body.setPosition(swinger,{x:-100,y:H*.45}); Body.setVelocity(swinger,{x:14,y:0}); }
            window.score=Composite.allBodies(engine.world).filter(x=>!x.isStatic).length;
        });
    """
)

# 21 - Avalanche
sims["21_avalanche_v2.html"] = html(
    "21","Avalanche","#FFF0F5","#D62828","#457B9D","#F4A261","06",
    extra_vars="let boulders=[],trigger; window.getHudLabel=()=>'IMPACTS'; ",
    init_code="""
        engine.gravity.y=1.2; window.score=0;
        let slope=Bodies.rectangle(W*0.35,H*0.45,W*0.85,40,{isStatic:true,angle:-0.28,plugin:{color:'#222'}});
        let wall=Bodies.rectangle(W-30,H*0.6,60,H*0.8,{isStatic:true,plugin:{color:'#111'}});
        let floor=Bodies.rectangle(W/2,H,W+200,60,{isStatic:true,plugin:{color:'#EAEAEA'}});
        let stopwall=Bodies.rectangle(W*0.65,H*0.62,60,300,{isStatic:true,angle:0.4,plugin:{color:'#333'}});
        Composite.add(engine.world,[slope,wall,floor,stopwall]);
        // Build pile of boulders on slope
        for(let i=0;i<80;i++){
            let x=W*0.2+Math.random()*W*0.55, y=H*0.25+Math.random()*H*0.15;
            let r=20+Math.random()*28;
            let col=[color1,color2,color3][i%3];
            let b;
            if(Math.random()<0.5) b=Bodies.circle(x,y-400,r,{restitution:.25,friction:.6,density:.04,plugin:{color:col}});
            else b=Bodies.rectangle(x,y-400,r*1.8,r*1.8,{restitution:.25,friction:.6,density:.04,plugin:{color:col}});
            boulders.push(b); Composite.add(engine.world,b);
        }
        // Trigger boulder
        trigger=Bodies.circle(W/2,100,35,{density:.2,restitution:.3,plugin:{color:'#FFFFFF'}});
        Composite.add(engine.world,trigger);
        Body.setVelocity(trigger,{x:2,y:4});
        Matter.Events.on(engine,'collisionStart',e=>{
            if(e.pairs.length>0) window.score+=e.pairs.length;
            if(window.playSound) window.playSound('hit',.3+Math.random()*.5);
        });
    """
)

# 22 - Harmonograph
sims["22_harmonograph_v2.html"] = html(
    "22","Harmonograph","#F0FFFC","#E76F51","#2EC4B6","#FFBF69","07",
    extra_vars="let pen=[],penTrail=[],t=0,maxTrail=4000; window.getHudLabel=()=>'TRACES';",
    extra_draw="""
        function drawHarmoTrails(){
            if(penTrail.length<2) return;
            ctx.beginPath(); ctx.moveTo(penTrail[0].x,penTrail[0].y);
            for(let i=1;i<penTrail.length;i++){
                let alpha=i/penTrail.length;
                ctx.strokeStyle=color1; ctx.globalAlpha=alpha*.8; ctx.lineWidth=2;
                ctx.lineTo(penTrail[i].x,penTrail[i].y); ctx.stroke();
                ctx.beginPath(); ctx.moveTo(penTrail[i].x,penTrail[i].y);
            }
            ctx.globalAlpha=1;
        }
    """,
    init_code="""
        engine.gravity.y=0; window.score=0;
        // Pure mathematical harmonograph - no physics bodies needed
        // Override renderScene
        renderScene=function(){
            drawRetroBg();
            t+=0.02;
            let A1=W*0.38,A2=H*0.38;
            let f1=2.5,f2=3.0,f3=1.5,f4=2.0;
            let d1=0.0004,d2=0.0003,d3=0.0005,d4=0.0002;
            let px=W/2+A1*Math.exp(-d1*t)*Math.sin(f1*t)+A2*0.3*Math.exp(-d3*t)*Math.sin(f3*t+1.2);
            let py=H/2+A1*Math.exp(-d2*t)*Math.sin(f2*t+0.8)+A2*0.3*Math.exp(-d4*t)*Math.sin(f4*t);
            penTrail.push({x:px,y:py});
            if(penTrail.length>maxTrail) penTrail.shift();
            window.score=penTrail.length;
            // Draw trail
            if(penTrail.length>=2){
                for(let i=1;i<penTrail.length;i++){
                    let alpha=i/penTrail.length;
                    ctx.globalAlpha=alpha*.85; ctx.lineWidth=2;
                    let hue=(t*2+i*0.3)%360;
                    ctx.strokeStyle='hsl('+hue+',80%,50%)';
                    ctx.beginPath(); ctx.moveTo(penTrail[i-1].x,penTrail[i-1].y); ctx.lineTo(penTrail[i].x,penTrail[i].y); ctx.stroke();
                }
                ctx.globalAlpha=1;
            }
            // Dot at pen tip
            drawFlatCircle(px,py,8,color1);
            if(t>400){ t=0; penTrail=[]; }
            drawTitle(); drawScore();
        };
    """
)

# 23 - Fluid Balls
sims["23_fluid_balls_v2.html"] = html(
    "23","Fluid Balls","#F0F7FF","#FF6B35","#4ECDC4","#45B7D1","08",
    extra_vars="let fluidBalls=[]; window.getHudLabel=()=>'BALLS';",
    init_code="""
        engine.gravity.y=0.3; window.score=0;
        let walls=[
            Bodies.rectangle(W/2,80,W,60,{isStatic:true,plugin:{color:'#222'}}),
            Bodies.rectangle(W/2,H-80,W,60,{isStatic:true,plugin:{color:'#222'}}),
            Bodies.rectangle(80,H/2,60,H,{isStatic:true,plugin:{color:'#222'}}),
            Bodies.rectangle(W-80,H/2,60,H,{isStatic:true,plugin:{color:'#222'}}),
        ];
        Composite.add(engine.world,walls);
        let cols=[color1,color2,color3];
        for(let i=0;i<60;i++){
            let x=120+Math.random()*(W-240), y=120+Math.random()*(H-240);
            let r=14+Math.random()*12;
            let b=Bodies.circle(x,y,r,{restitution:.92,friction:0,frictionAir:.003,density:.05,plugin:{color:cols[i%3]}});
            Body.setVelocity(b,{x:(Math.random()-0.5)*8,y:(Math.random()-0.5)*8});
            fluidBalls.push(b); Composite.add(engine.world,b);
        }
        let disturber=Bodies.rectangle(W/2,H*0.4,60,400,{isStatic:false,density:.5,frictionAir:.02,plugin:{color:'#333'}});
        Composite.add(engine.world,disturber);
        let dDir=1;
        Matter.Events.on(engine,'beforeUpdate',()=>{
            Body.setPosition(disturber,{x:disturber.position.x,y:H*0.4+Math.sin(Date.now()*.001)*300});
            // Buoyancy
            fluidBalls.forEach(b=>{ 
                let yFrac=b.position.y/H;
                Body.applyForce(b,b.position,{x:0,y:yFrac>0.5?-0.0008:0.0002});
            });
            window.score=fluidBalls.length;
        });
    """
)

# 24 - Xylophone Drop  
sims["24_xylophone_drop_v2.html"] = html(
    "24","Xylophone Drop","#F5F0FF","#FC3A52","#08D9D6","#F9B208","09",
    extra_vars="let xyBars=[],xyBalls=[],barNotes=['C','D','E','F','G','A','B','C2']; window.getHudLabel=()=>'NOTES';",
    init_code="""
        engine.gravity.y=1.2; window.score=0;
        let walls=[
            Bodies.rectangle(W/2,H+25,W,50,{isStatic:true,plugin:{color:'#EAEAEA'}}),
            Bodies.rectangle(25,H/2,50,H,{isStatic:true,plugin:{color:'#222'}}),
            Bodies.rectangle(W-25,H/2,50,H,{isStatic:true,plugin:{color:'#222'}})
        ];
        Composite.add(engine.world,walls);
        let cols=[color1,color2,color3];
        let barH=350;
        for(let i=0;i<8;i++){
            let barW=120+i*40;
            let bx=160+i*94, by=400+i*180;
            let bar=Bodies.rectangle(bx,by,barW,24,{isStatic:true,angle:(i%2===0?-0.08:0.08),restitution:.9,plugin:{color:cols[i%3],idx:i}});
            xyBars.push(bar); Composite.add(engine.world,bar);
        }
        setInterval(()=>{
            let bx=100+Math.random()*(W-200);
            let b=Bodies.circle(bx,60,16,{restitution:.85,friction:.2,density:.05,plugin:{color:color1}});
            xyBalls.push(b); Composite.add(engine.world,b);
            if(xyBalls.length>12){ Composite.remove(engine.world,xyBalls[0]); xyBalls.shift(); }
        },1400);
        Matter.Events.on(engine,'collisionStart',e=>{
            e.pairs.forEach(p=>{
                let bar=xyBars.find(b=>b===p.bodyA||b===p.bodyB);
                if(bar){ window.score++; if(window.playSound) window.playSound('pop',.5+(bar.plugin.idx||0)*.1); }
            });
        });
        Matter.Events.on(engine,'afterUpdate',()=>{
            for(let i=xyBalls.length-1;i>=0;i--) if(xyBalls[i].position.y>H+100){ Composite.remove(engine.world,xyBalls[i]); xyBalls.splice(i,1); }
        });
    """
)

# 25 - Triple Pendulum
sims["25_triple_pendulum_v2.html"] = html(
    "25","Triple Pendulum","#FFFFF0","#C77DFF","#06D6A0","#FF9F1C","10",
    extra_vars="let pBalls=[],pTrails=[[],[],[]], pAncs=[]; window.getHudLabel=()=>'CHAOS';",
    extra_draw="""
        function drawPendTrails(){
            [0,1,2].forEach(i=>{
                let t=pTrails[i], col=[color1,color2,color3][i];
                if(t.length<2) return;
                ctx.beginPath(); ctx.moveTo(t[0].x,t[0].y);
                for(let j=1;j<t.length;j++) ctx.lineTo(t[j].x,t[j].y);
                ctx.strokeStyle=col; ctx.lineWidth=2; ctx.globalAlpha=.6; ctx.stroke();
                ctx.globalAlpha=1;
            });
        }
    """,
    init_code="""
        engine.gravity.y=1.0; window.score=0;
        let ancX=W/2, ancY=300;
        let anc=Bodies.rectangle(ancX,ancY,60,20,{isStatic:true,plugin:{color:'#333'}});
        Composite.add(engine.world,anc);
        let lengths=[300,260,230], masses=[.2,.1,.05], offsets=[0.008,0,-.008];
        let prev=anc;
        for(let i=0;i<3;i++){
            let angle=Math.PI/2+offsets[i];
            let bx=ancX+Math.cos(angle)*lengths[i], by=ancY+Math.sin(angle)*lengths[i];
            let b=Bodies.circle(bx,by,20-i*3,{density:masses[i],frictionAir:.001,restitution:.0,plugin:{color:[color1,color2,color3][i]}});
            pBalls.push(b); Composite.add(engine.world,b);
            let c=Matter.Constraint.create({bodyA:prev,bodyB:b,length:lengths[i],stiffness:.9});
            Composite.add(engine.world,c); prev=b;
        }
        pAncs.push(anc);
        let frame=0;
        Matter.Events.on(engine,'afterUpdate',()=>{
            pBalls.forEach((b,i)=>{ pTrails[i].push({x:b.position.x,y:b.position.y}); if(pTrails[i].length>500) pTrails[i].shift(); });
            window.score=frame++;
        });
        // override renderScene
        const _orig=renderScene;
        renderScene=function(){ _orig(); drawPendTrails(); };
    """
)

# 26 - Brick Breaker
sims["26_brick_breaker_v2.html"] = html(
    "26","Brick Breaker","#FFF8F0","#FF006E","#3A86FF","#FFBE0B","11",
    extra_vars="let bricks=[],brBall,paddle,rebuilding=false; window.getHudLabel=()=>'SCORE';",
    init_code="""
        engine.gravity.y=0; window.score=0;
        let walls=[
            Bodies.rectangle(W/2,25,W,50,{isStatic:true,plugin:{color:'#222'}}),
            Bodies.rectangle(25,H/2,50,H,{isStatic:true,plugin:{color:'#222'}}),
            Bodies.rectangle(W-25,H/2,50,H,{isStatic:true,plugin:{color:'#222'}})
        ];
        Composite.add(engine.world,walls);
        function buildBricks(){
            rebuilding=true;
            let cols=8,rows=6,bw=110,bh=50,startX=90,startY=250;
            for(let c=0;c<cols;c++) for(let r=0;r<rows;r++){
                let col=[color1,color2,color3][(c+r)%3];
                let b=Bodies.rectangle(startX+c*(bw+8)+bw/2,startY+r*(bh+8)+bh/2,bw,bh,{isStatic:false,restitution:1,friction:0,frictionAir:0,plugin:{color:col}});
                b.isBrick=true; bricks.push(b); Composite.add(engine.world,b);
            }
            setTimeout(()=>{rebuilding=false;},1000);
        }
        paddle=Bodies.rectangle(W/2,H-200,260,30,{isStatic:true,restitution:1,plugin:{color:color2}});
        Composite.add(engine.world,paddle);
        brBall=Bodies.circle(W/2,H-280,16,{restitution:1,friction:0,frictionAir:0,plugin:{color:'#FFFFFF'}});
        Body.setVelocity(brBall,{x:4,y:-12});
        Composite.add(engine.world,brBall);
        buildBricks();
        Matter.Events.on(engine,'beforeUpdate',()=>{
            // Paddle follows ball
            let tx=Math.max(180,Math.min(W-180,brBall.position.x));
            Body.setPosition(paddle,{x:paddle.position.x+(tx-paddle.position.x)*.12,y:H-200});
            // Speed cap
            let spd=Math.hypot(brBall.velocity.x,brBall.velocity.y);
            if(spd<10) Body.setVelocity(brBall,{x:brBall.velocity.x*1.05,y:brBall.velocity.y*1.05});
            if(spd>20) Body.setVelocity(brBall,{x:brBall.velocity.x*.9,y:brBall.velocity.y*.9});
            // Reset if fell
            if(brBall.position.y>H){ Body.setPosition(brBall,{x:W/2,y:H-280}); Body.setVelocity(brBall,{x:4,y:-12}); }
        });
        Matter.Events.on(engine,'collisionStart',e=>{
            e.pairs.forEach(p=>{
                let br=bricks.find(b=>b===p.bodyA||b===p.bodyB);
                if(br){ Composite.remove(engine.world,br); bricks=bricks.filter(b=>b!==br); window.score+=10; if(window.playSound) window.playSound('pop',.8); }
            });
            if(!rebuilding&&bricks.length===0) buildBricks();
        });
    """
)

# 27 - Pendulum Wave
sims["27_pendulum_wave_v2.html"] = html(
    "27","Pendulum Wave","#F0FFF4","#E63946","#2A9D8F","#E9C46A","12",
    extra_vars="let pends=[],pConsts=[]; window.getHudLabel=()=>'WAVE';",
    init_code="""
        engine.gravity.y=1.0; window.score=0;
        let numP=15, topY=280, barX=W/2;
        let topBar=Bodies.rectangle(barX,topY,W-100,20,{isStatic:true,plugin:{color:'#333'}});
        Composite.add(engine.world,topBar);
        for(let i=0;i<numP;i++){
            let len=220+i*16; // 220 to 454
            let xPos=120+i*58;
            let b=Bodies.circle(xPos,topY+len,16,{frictionAir:.001,restitution:.0,density:.05,plugin:{color:'hsl('+(i*16)+',80%,55%)'}});
            pends.push(b); Composite.add(engine.world,b);
            let c=Matter.Constraint.create({pointA:{x:xPos,y:topY},bodyB:b,stiffness:.95,length:len});
            pConsts.push(c); Composite.add(engine.world,c);
            // Displace same angle
            Body.setPosition(b,{x:xPos+Math.cos(-Math.PI/2+0.45)*len,y:topY+Math.sin(-Math.PI/2+0.45)*len});
        }
        let frame=0;
        Matter.Events.on(engine,'afterUpdate',()=>{window.score=frame++;});
    """
)

# 28 - Tower of Blocks
sims["28_tower_of_blocks_v2.html"] = html(
    "28","Tower of Blocks","#FFF0E8","#D62828","#457B9D","#F4A261","13",
    extra_vars="let towerBlocks=[],wrecker; window.getHudLabel=()=>'SCORE';",
    init_code="""
        engine.gravity.y=1.2; window.score=0;
        let floor=Bodies.rectangle(W/2,H,W+200,60,{isStatic:true,plugin:{color:'#EAEAEA'}});
        Composite.add(engine.world,floor);
        let bw=120,bh=50,cx=W/2-100;
        for(let lvl=0;lvl<20;lvl++){
            let y=H-60-lvl*(bh+4);
            let horizontal=(lvl%2===0);
            let col=[color1,color2,color3][lvl%3];
            for(let j=0;j<3;j++){
                let x=cx+(j-1)*(horizontal? bw+6: 20);
                if(!horizontal){ let tmp=bw; bw=bh; bh=tmp; }
                let b=Bodies.rectangle(x,y,bw,bh,{density:.05,friction:.8,restitution:.05,plugin:{color:col}});
                if(!horizontal){ let tmp=bw; bw=bh; bh=tmp; }
                towerBlocks.push(b); Composite.add(engine.world,b);
            }
        }
        // Wrecker ball rolls from left side
        wrecker=Bodies.circle(-100,H-350,55,{density:.3,restitution:.3,frictionAir:.005,plugin:{color:'#111'}});
        Body.setVelocity(wrecker,{x:10,y:0});
        Composite.add(engine.world,wrecker);
        setInterval(()=>{
            if(wrecker.position.x>W+200){
                Body.setPosition(wrecker,{x:-100,y:H-350});
                Body.setVelocity(wrecker,{x:10,y:0});
                // Rebuild
                towerBlocks.forEach(b=>Composite.remove(engine.world,b));
                towerBlocks=[];
                let bw2=120,bh2=50,cx2=W/2-100;
                for(let lvl=0;lvl<20;lvl++){
                    let y=H-60-lvl*(bh2+4);
                    let horizontal=(lvl%2===0);
                    let col=[color1,color2,color3][lvl%3];
                    for(let j=0;j<3;j++){
                        let x=cx2+(j-1)*(horizontal?bw2+6:20);
                        if(!horizontal){let tmp=bw2;bw2=bh2;bh2=tmp;}
                        let b=Bodies.rectangle(x,y,bw2,bh2,{density:.05,friction:.8,restitution:.05,plugin:{color:col}});
                        if(!horizontal){let tmp=bw2;bw2=bh2;bh2=tmp;}
                        towerBlocks.push(b); Composite.add(engine.world,b);
                    }
                }
            }
        },5000);
        Matter.Events.on(engine,'collisionStart',e=>{ window.score+=e.pairs.length; if(window.playSound) window.playSound('hit',.4); });
    """
)

# 29 - Magnetic Balls
sims["29_magnetic_balls_v2.html"] = html(
    "29","Magnetic Balls","#F0FAFF","#FF4D6D","#06D6A0","#FFD166","14",
    extra_vars="let mBalls=[]; window.getHudLabel=()=>'CLUSTERS';",
    init_code="""
        engine.gravity.y=0; engine.gravity.x=0; window.score=0;
        let walls=[
            Bodies.rectangle(W/2,50,W,100,{isStatic:true,plugin:{color:'#222'}}),
            Bodies.rectangle(W/2,H-50,W,100,{isStatic:true,plugin:{color:'#222'}}),
            Bodies.rectangle(50,H/2,100,H,{isStatic:true,plugin:{color:'#222'}}),
            Bodies.rectangle(W-50,H/2,100,H,{isStatic:true,plugin:{color:'#222'}})
        ];
        Composite.add(engine.world,walls);
        for(let i=0;i<20;i++){
            let x=150+Math.random()*(W-300), y=150+Math.random()*(H-300);
            let charge=i%2===0?1:-1;
            let col=charge>0?color1:color2;
            let b=Bodies.circle(x,y,22,{frictionAir:.03,restitution:.5,plugin:{color:col,charge:charge}});
            Body.setVelocity(b,{x:(Math.random()-0.5)*5,y:(Math.random()-0.5)*5});
            mBalls.push(b); Composite.add(engine.world,b);
        }
        Matter.Events.on(engine,'beforeUpdate',()=>{
            let G=8e5;
            for(let i=0;i<mBalls.length;i++) for(let j=i+1;j<mBalls.length;j++){
                let a=mBalls[i], b=mBalls[j];
                let dx=b.position.x-a.position.x, dy=b.position.y-a.position.y;
                let d=Math.max(Math.sqrt(dx*dx+dy*dy),40);
                let attract=a.plugin.charge!==b.plugin.charge?1:-1;
                let f=attract*G*a.mass*b.mass/(d*d*d);
                let fx=f*dx, fy=f*dy;
                Body.applyForce(a,a.position,{x:fx,y:fy});
                Body.applyForce(b,b.position,{x:-fx,y:-fy});
            }
            window.score=mBalls.length;
        });
    """
)

# 30 - Spiral Cascade
sims["30_spiral_cascade_v2.html"] = html(
    "30","Spiral Cascade","#FFF0F5","#FF6B35","#4ECDC4","#45B7D1","15",
    extra_vars="let ramps=[],cascBalls=[]; window.getHudLabel=()=>'BOUNCES';",
    init_code="""
        engine.gravity.y=1.2; window.score=0;
        let walls=[
            Bodies.rectangle(W/2,H+25,W,50,{isStatic:true,plugin:{color:'#EAEAEA'}}),
            Bodies.rectangle(25,H/2,50,H,{isStatic:true,plugin:{color:'#222'}}),
            Bodies.rectangle(W-25,H/2,50,H,{isStatic:true,plugin:{color:'#222'}})
        ];
        Composite.add(engine.world,walls);
        let rampCols=[color1,color2,color3];
        for(let i=0;i<12;i++){
            let tiltDir=i%2===0?1:-1;
            let cx=(i%2===0)?W*0.35:W*0.65;
            let cy=300+i*140;
            let r=Bodies.rectangle(cx,cy,380,22,{isStatic:true,angle:tiltDir*0.28,restitution:.7,plugin:{color:rampCols[i%3]}});
            ramps.push(r); Composite.add(engine.world,r);
        }
        setInterval(()=>{
            let b=Bodies.circle(W/2+(Math.random()*100-50),80,16,{restitution:.75,friction:.1,density:.05,plugin:{color:[color1,color2,color3][Math.floor(Math.random()*3)]}});
            cascBalls.push(b); Composite.add(engine.world,b);
            if(cascBalls.length>8){ Composite.remove(engine.world,cascBalls[0]); cascBalls.shift(); }
        },1200);
        Matter.Events.on(engine,'collisionStart',e=>{
            e.pairs.forEach(p=>{
                if(ramps.find(r=>r===p.bodyA||r===p.bodyB)){ window.score++; }
            });
        });
        Matter.Events.on(engine,'afterUpdate',()=>{
            for(let i=cascBalls.length-1;i>=0;i--){
                if(cascBalls[i].position.y>H+60){
                    // Teleport back to top
                    Body.setPosition(cascBalls[i],{x:W/2+(Math.random()*100-50),y:80});
                    Body.setVelocity(cascBalls[i],{x:0,y:0});
                }
            }
        });
    """
)

# Write all files
for filename, content in sims.items():
    path = os.path.join(BASE, filename)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"Written: {filename}")

print(f"\\nDone! {len(sims)} files written.")
