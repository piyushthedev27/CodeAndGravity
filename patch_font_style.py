
import os, re

BASE = r"d:\Piyush Dev\Development\Python\Automated Physics\simulations\v2"

for fn in os.listdir(BASE):
    if not fn.endswith('.html'): continue
    path = os.path.join(BASE, fn)
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()

    # We need to replace the drawTitle and drawScore functions.
    # The current ones have "900 88px 'Courier New', Courier, monospace" and "900 80px 'Courier New', Courier, monospace"
    # Or in the case of Rope Bridge, 72px for score.
    # We will just replace the font strings inside them.

    # 1. Replace Title font: make it Arial Black, and smaller (e.g. 78px instead of 80/88)
    content = re.sub(r'ctx\.font\s*=\s*"[^"]+?(\d+)px[^"]+";\s*ctx\.textAlign\s*=\s*"center";\s*ctx\.textBaseline\s*=\s*"middle";', 
                     r'ctx.font = "900 78px \'Arial Black\', Impact, sans-serif"; ctx.textAlign = "center"; ctx.textBaseline = "middle";', content)

    # 2. Replace Score font: make it Arial Black, and smaller (e.g. 58px instead of 60/80, but for rope bridge maybe a bit larger if it was 72px, let's just make it 60px generally)
    content = re.sub(r'ctx\.font\s*=\s*"[^"]+?(\d+)px[^"]+";\s*ctx\.textAlign\s*=\s*"center";\s*ctx\.textBaseline\s*=\s*"bottom";', 
                     r'ctx.font = "900 60px \'Arial Black\', Impact, sans-serif"; ctx.textAlign = "center"; ctx.textBaseline = "bottom";', content)

    # Also fix left-aligned scores just in case any survived
    content = re.sub(r'ctx\.font\s*=\s*"[^"]+?(\d+)px[^"]+";\s*ctx\.textAlign\s*=\s*"left";\s*ctx\.textBaseline\s*=\s*"bottom";', 
                     r'ctx.font = "900 60px \'Arial Black\', Impact, sans-serif"; ctx.textAlign = "center"; ctx.textBaseline = "bottom";', content)

    # Specific fix for Rope Bridge score which was 72px in the patch, let's make it 70px
    if "18_rope_bridge" in fn:
         content = content.replace('"900 60px \'Arial Black\'', '"900 70px \'Arial Black\'')

    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
        
print("Updated fonts to Arial Black / Impact and reduced size!")
