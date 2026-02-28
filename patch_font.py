
import os, re

BASE = r"d:\Piyush Dev\Development\Python\Automated Physics\simulations\v2"

# === PATCH 1: Fix font/title/score across ALL files ===
OLD_DRAW_TITLE = '''        function drawTitle() {
            ctx.save();
            ctx.font = "bold 80px 'Helvetica Neue', Helvetica, Arial, sans-serif";
            ctx.textAlign = "center"; ctx.textBaseline = "middle";
            ctx.fillStyle = 'rgba(0,0,0,0.15)'; ctx.fillText("{title}", W/2+4, 100+4);
            ctx.fillStyle = color1; ctx.fillText("{title}", W/2, 100);
            ctx.restore();
        }
        function drawScore() {
            ctx.save();
            ctx.font = "bold 60px 'Helvetica Neue', Helvetica, Arial, sans-serif";
            ctx.textAlign = "left"; ctx.textBaseline = "bottom";
            let label = typeof window.getHudLabel!=='undefined' ? window.getHudLabel() : "SCORE";
            let val = typeof window.score!=='undefined' ? window.score : 0;
            let txt = label + ": " + val;
            if(label==="LOAD"||label==="BRIDGE LOAD") txt += " KG";
            ctx.fillStyle = color1; ctx.fillText(txt, 40, H - 40);
            ctx.restore();
        }'''

for fn in os.listdir(BASE):
    if not fn.endswith('.html'): continue
    path = os.path.join(BASE, fn)
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Extract the title from the <title> tag
    m = re.search(r'<title>(.*?)</title>', content)
    title = m.group(1) if m else "Simulation"

    # New title/score drawing functions
    new_funcs = f'''        function drawTitle() {{
            ctx.save();
            ctx.font = "900 88px 'Courier New', Courier, monospace";
            ctx.textAlign = "center"; ctx.textBaseline = "middle";
            ctx.lineJoin = "round";
            let text = "{title}";
            // Shadow
            ctx.fillStyle = 'rgba(0,0,0,0.18)'; ctx.fillText(text, W/2+6, 108);
            // Stroke
            ctx.lineWidth = 12; ctx.strokeStyle = '#0D0D0D'; ctx.strokeText(text, W/2, 100);
            // Fill color
            ctx.fillStyle = color1; ctx.fillText(text, W/2, 100);
            // Highlight offset
            ctx.fillStyle = 'rgba(255,255,255,0.25)'; ctx.fillText(text, W/2-3, 97);
            ctx.restore();
        }}
        function drawScore() {{
            ctx.save();
            ctx.font = "900 80px 'Courier New', Courier, monospace";
            ctx.textAlign = "center"; ctx.textBaseline = "bottom";
            let label = typeof window.getHudLabel!=='undefined' ? window.getHudLabel() : "SCORE";
            let val = typeof window.score!=='undefined' ? window.score : 0;
            let txt = label + ": " + val;
            if(label==="LOAD"||label==="BRIDGE LOAD") txt += " KG";
            // Shadow
            ctx.fillStyle = 'rgba(0,0,0,0.18)'; ctx.fillText(txt, W/2+4, H-36);
            // Stroke
            ctx.lineWidth = 8; ctx.strokeStyle = '#0D0D0D'; ctx.strokeText(txt, W/2, H-40);
            // Fill
            ctx.fillStyle = color1; ctx.fillText(txt, W/2, H-40);
            ctx.restore();
        }}'''

    # Try replacing the old drawTitle/drawScore block
    old_title_pat = r'function drawTitle\(\) \{.*?\}\s*function drawScore\(\) \{.*?\}\s*'
    new_content = re.sub(old_title_pat, new_funcs + '\n        ', content, flags=re.DOTALL)
    
    if new_content != content:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f"[FONT FIXED] {fn}")
    else:
        print(f"[SKIP-no match] {fn}")

print("\nFont + Score patch done!")
