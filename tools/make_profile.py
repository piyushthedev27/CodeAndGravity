"""Brand profile picture: a glowing ring with a gap and a ball escaping through it (the 'Loop Physics' look).
   python tools/make_profile.py   -> assets/profile_instagram.png (1080x1080 square; Instagram crops it to a circle)"""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
S = 2160; C = S // 2                                   # draw at 2x, downscale for smooth edges
MINT, BLUE, PINK, GOLD = (124, 255, 203), (76, 201, 240), (255, 107, 203), (255, 209, 102)

def layer(): return Image.new("RGBA", (S, S), (0, 0, 0, 0))
def glow(img, radius, strength=1.0):
    g = img.filter(ImageFilter.GaussianBlur(radius)); return Image.blend(Image.new("RGBA", (S, S), (0, 0, 0, 0)), g, 1.0) if strength == 1 else g
def arc(d, r, a0, a1, w, col):
    d.arc([C - r, C - r, C + r, C + r], a0, a1, fill=col + (255,), width=w)

# background: navy gradient (same as the videos)
bg = Image.new("RGBA", (S, S))
px = bg.load()
for y in range(S):
    t = y / S; col = (int(14 + (4 - 14) * t), int(21 + (6 - 21) * t), int(48 + (13 - 48) * t), 255)
    for x in range(S): px[x, y] = col

gap = 56                                              # gap centred at the upper right (-40 deg)
gc = -40
rings = [(300, BLUE, 200 + 0), (560, MINT, gc), (820, PINK, gc + 170)]    # (radius, colour, gap centre angle)
art = layer(); d = ImageDraw.Draw(art)
for r, col, g0 in rings:
    arc(d, r, g0 + gap / 2, g0 + 360 - gap / 2, 46, col)
# the ball escaping through the middle ring's gap, with a fading trail
ba = math.radians(gc); bx, by = C + math.cos(ba) * 700, C + math.sin(ba) * 700
trail = layer(); td = ImageDraw.Draw(trail)
for i in range(18):
    k = i / 18; tx, ty = C + math.cos(ba) * (700 - 330 * (1 - k) - 20), C + math.sin(ba) * (700 - 330 * (1 - k) - 20)
    rr = 22 + 52 * k; td.ellipse([tx - rr, ty - rr, tx + rr, ty + rr], fill=(255, 255, 255, int(20 + 110 * k)))
ball = layer(); bd = ImageDraw.Draw(ball); R = 92
bd.ellipse([bx - R, by - R, bx + R, by + R], fill=(255, 255, 255, 255))

out = bg
for im, rad in ((art, 46), (art, 14)):                # glow passes under the crisp art
    out = Image.alpha_composite(out, im.filter(ImageFilter.GaussianBlur(rad)))
out = Image.alpha_composite(out, art)
out = Image.alpha_composite(out, trail.filter(ImageFilter.GaussianBlur(6)))
out = Image.alpha_composite(out, ball.filter(ImageFilter.GaussianBlur(40)))
out = Image.alpha_composite(out, ball)
out = out.convert("RGB").resize((1080, 1080), Image.LANCZOS)
dest = ROOT / "assets" / "profile_instagram.png"; out.save(dest, optimize=True); print("saved", dest)

# preview exactly how Instagram shows it: circular crop at small size
m = Image.new("L", (1080, 1080), 0); ImageDraw.Draw(m).ellipse([0, 0, 1079, 1079], fill=255)
circ = Image.new("RGB", (1080, 1080), (255, 255, 255)); circ.paste(out, (0, 0), m)
prev = Image.new("RGB", (1000, 420), (255, 255, 255))
for i, sz in enumerate((380, 150, 64)): prev.paste(circ.resize((sz, sz), Image.LANCZOS), (20 + [0, 420, 600][i], 20))
prev.save(ROOT / "qa_out" / "profile_preview.png")
