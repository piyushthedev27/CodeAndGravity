"""YouTube channel banner, 2048x1152 (YouTube minimum for all devices, max 6 MB). 'Loop Physics' look: spinning rings with gaps on the left,
a plinko triangle on the right, name + tagline in the centre.
   python tools/make_banner.py        -> assets/youtube_banner.png   (+ assets/youtube_banner_safe_area.png, a check image with the safe areas drawn)
Safe areas (YouTube): text/logos must stay inside the centre 1235x338 px (phones/all devices); desktop shows a 2560x423 band, i.e. 423 px of height."""
import math, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
W, H, K = 2048, 1152, 2                                   # draw at 2x, downscale for smooth edges
CY = H // 2
MINT, SKY, VIOLET, PINK, GOLD = (124, 255, 203), (76, 201, 240), (179, 136, 255), (255, 107, 203), (255, 209, 102)
FONTS = Path("C:/Windows/Fonts")

def layer(): return Image.new("RGBA", (W * K, H * K), (0, 0, 0, 0))
def font(name, size): return ImageFont.truetype(str(FONTS / name), size * K)

# background: the videos' navy gradient + soft vignette
grad = Image.linear_gradient("L").resize((W * K, H * K))
bg = Image.composite(Image.new("RGB", grad.size, (4, 6, 13)), Image.new("RGB", grad.size, (14, 21, 48)), grad).convert("RGBA")

art = layer(); d = ImageDraw.Draw(art)

# --- left: rings with gaps, a ball escaping through one ---
LX = 250                                                     # rings stay left of the title (title starts at x~510)
faint = layer(); fd = ImageDraw.Draw(faint)                   # big dim rings: only visible on TVs, where the whole canvas shows
for r, col in ((330, SKY), (430, VIOLET), (530, PINK), (640, MINT)):
    fd.arc([(LX - r) * K, (CY - r) * K, (LX + r) * K, (CY + r) * K], 0, 360, fill=col + (46,), width=4 * K)
for r, col in ((300, GOLD), (420, SKY), (540, VIOLET)):
    fd.arc([(1718 - r) * K, (CY - r) * K, (1718 + r) * K, (CY + r) * K], 0, 360, fill=col + (40,), width=4 * K)
rings = [(52, MINT, 200), (92, SKY, 330), (132, VIOLET, 120), (172, PINK, 250), (212, GOLD, 40)]
for r, col, g0 in rings:
    gap = 74 - r / 9
    bb = [(LX - r) * K, (CY - r) * K, (LX + r) * K, (CY + r) * K]
    d.arc(bb, g0 + gap / 2, g0 + 360 - gap / 2, fill=col + (255,), width=8 * K)
    for a in (g0 + gap / 2, g0 + 360 - gap / 2):             # rounded ends
        x, y = LX + r * math.cos(math.radians(a)), CY + r * math.sin(math.radians(a)); e = 4
        d.ellipse([(x - e) * K, (y - e) * K, (x + e) * K, (y + e) * K], fill=col + (255,))
ba = math.radians(120)                                       # ball in the gap of the violet ring, heading outward
bx, by = LX + math.cos(ba) * 132, CY + math.sin(ba) * 132
trail = layer(); td = ImageDraw.Draw(trail)
for i in range(16):
    k = i / 16; tx, ty = bx - math.cos(ba) * (1 - k) * 90, by - math.sin(ba) * (1 - k) * 90; rr = 3 + 11 * k
    td.ellipse([(tx - rr) * K, (ty - rr) * K, (tx + rr) * K, (ty + rr) * K], fill=(255, 255, 255, int(25 + 120 * k)))
R = 15; d.ellipse([(bx - R) * K, (by - R) * K, (bx + R) * K, (by + R) * K], fill=(255, 255, 255, 255))

# --- right: plinko triangle, falling balls, a small bell curve ---
random.seed(7)
PX, rows, gp = 1760, 7, 46
top = CY - 170
for r in range(rows):
    for k in range(r + 1):
        x = PX + (k - r / 2) * gp; y = top + r * gp * 0.87; e = 5
        d.ellipse([(x - e) * K, (y - e) * K, (x + e) * K, (y + e) * K], fill=(255, 255, 255, 190))
base = top + rows * gp * 0.87 + 36
pal = [MINT, SKY, VIOLET, PINK, GOLD]
counts = [1, 3, 6, 9, 9, 6, 3, 1]                            # shape of a bell
bins = rows + 1
for b in range(bins):
    x = PX + (b - (bins - 1) / 2) * gp
    for j in range(counts[b]):
        y = base + 36 - j * 14
        d.ellipse([(x - 6) * K, (y - 6) * K, (x + 6) * K, (y + 6) * K], fill=pal[(b + j) % 5] + (255,))
for i in range(5):                                           # balls still falling between the pegs
    x = PX + random.uniform(-60, 60); y = top - 40 + i * 52 + random.uniform(-8, 8)
    d.ellipse([(x - 8) * K, (y - 8) * K, (x + 8) * K, (y + 8) * K], fill=pal[i] + (255,))

# glow under the crisp art
out = Image.alpha_composite(bg, faint)
for rad, a in ((40, 0.85), (12, 0.9)):
    g = art.filter(ImageFilter.GaussianBlur(rad * K)); g.putalpha(g.getchannel("A").point(lambda v: int(v * a))); out = Image.alpha_composite(out, g)
out = Image.alpha_composite(out, art); out = Image.alpha_composite(out, trail)

# --- centre: name + tagline (inside the 1235x338 safe area) ---
txt = layer(); t = ImageDraw.Draw(txt)
def spaced(text, f, y, fill, gap, shadow=None):
    widths = [t.textlength(c, font=f) for c in text]; total = sum(widths) + gap * K * (len(text) - 1)
    x = (W * K - total) / 2
    for c, w in zip(text, widths):
        if shadow: t.text((x + 4 * K, y + 4 * K), c, font=f, fill=shadow, anchor="lm")
        t.text((x, y), c, font=f, fill=fill, anchor="lm"); x += w + gap * K
title_f = font("ariblk.ttf", 88)
a, b2 = "CODE AND ", "GRAVITY"
wa = sum(t.textlength(c, font=title_f) for c in a) + 3 * K * len(a); wb = sum(t.textlength(c, font=title_f) for c in b2) + 3 * K * (len(b2) - 1)
x0 = (W * K - (wa + wb)) / 2; y0 = (CY - 50) * K
for text, col, x in ((a, (255, 255, 255, 255), x0), (b2, MINT + (255,), x0 + wa)):
    for c in text:
        t.text((x + 4 * K, y0 + 4 * K), c, font=title_f, fill=(4, 6, 13, 255), anchor="lm"); t.text((x, y0), c, font=title_f, fill=col, anchor="lm"); x += t.textlength(c, font=title_f) + 3 * K
spaced("SATISFYING BALL PHYSICS  ·  MADE WITH CODE", font("consolab.ttf", 29), (CY + 36) * K, (210, 220, 245, 255), 3)
spaced("PLAY THEM FREE  ·  codeandgravity.me", font("consolab.ttf", 25), (CY + 92) * K, MINT + (255,), 3)
glow = txt.filter(ImageFilter.GaussianBlur(14 * K)); glow.putalpha(glow.getchannel("A").point(lambda v: int(v * 0.35)))
out = Image.alpha_composite(out, glow); out = Image.alpha_composite(out, txt)

final = out.convert("RGB").resize((W, H), Image.LANCZOS)
dst = ROOT / "assets" / "youtube_banner.png"; final.save(dst, optimize=True)
chk = final.copy(); cd = ImageDraw.Draw(chk)                  # check image: safe areas
cd.rectangle([(W - 1235) / 2, (H - 338) / 2, (W + 1235) / 2, (H + 338) / 2], outline=(255, 60, 60), width=4)
cd.rectangle([0, (H - 423) / 2, W, (H + 423) / 2], outline=(255, 209, 102), width=4)
chk.save(ROOT / "assets" / "youtube_banner_safe_area.png")
print(dst, f"{dst.stat().st_size / 1e6:.1f} MB", final.size)
