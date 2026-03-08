#!/usr/bin/env python3
"""
CodeAndGravity — YouTube Compilation Builder  v3.0

WHAT'S FIXED vs v2:
  ✅ ffmpeg drawbox alpha crash → replaced with Pillow PNG title cards
  ✅ All dynamic expressions removed from ffmpeg filters
  ✅ Tested on Windows + ffmpeg 6.x

REQUIRES:
  pip install Pillow
  ffmpeg on PATH  → https://ffmpeg.org/download.html

USAGE:
  python make_compilation.py
  python make_compilation.py --folder ./recorded_videos --version v1
  python make_compilation.py --preview --max 3
"""

import os, sys, re, json, shutil, argparse, subprocess, tempfile
from pathlib import Path

# ─────────────────────────────────────────────────────────────────────────────
#  CONFIG
# ─────────────────────────────────────────────────────────────────────────────

CONFIG = {
    "input_folder":        "./recorded_videos",
    "metadata_json":       "./recorded_videos/videos_metadata.json",
    "output_file":         "./CodeAndGravity_Compilation.mp4",
    "out_w":               1920,
    "out_h":               1080,
    "channel_name":        "CodeAndGravity",
    "title_card_duration": 4.0,
    "outro_duration":      5.0,
    "crf":                 18,
    "fps":                 60,
    "themes": {
        "RETRO PIXEL ART": {"bg": (240,247,255), "accent": (214,40,40),   "text": (26,26,46),   "label": "RETRO PIXEL ART"},
        "CLEAN MODERN":    {"bg": (250,250,250), "accent": (58,134,255),  "text": (13,13,13),   "label": "CLEAN MODERN"},
        "PAPER SKETCH":    {"bg": (253,246,236), "accent": (202,103,2),   "text": (61,43,31),   "label": "PAPER SKETCH"},
        "BOLD COMIC POP":  {"bg": (255,249,196), "accent": (255,0,110),   "text": (0,0,0),      "label": "BOLD COMIC POP"},
        "default":         {"bg": (248,248,248), "accent": (69,123,157), "text": (26,26,46), "label": "PHYSICS SIM"},
    },
}

# ─────────────────────────────────────────────────────────────────────────────
#  TITLE / FILENAME PARSING
# ─────────────────────────────────────────────────────────────────────────────

def clean_title(stem: str) -> str:
    """
    "02_ball_multiplying_v1_20260223_204135"  →  "Ball Multiplying"
    "01_chain_wrecking_ball_v2"               →  "Chain Wrecking Ball"
    """
    s = stem
    s = re.sub(r'^\d+_', '', s)                   # remove "02_"
    s = re.sub(r'_v\d+', '', s, flags=re.IGNORECASE)    # remove "_v1"
    s = re.sub(r'_\d{8}_\d{6}', '', s)            # remove "_20260223_204135"
    s = re.sub(r'_\d{8}$', '', s)                 # remove "_20260223"
    s = s.strip('_').replace('_', ' ')
    s = re.sub(r' +', ' ', s).strip()
    return s.title()

def parse_num(stem: str) -> str:
    m = re.match(r'^(\d+)', stem)
    return m.group(1).zfill(2) if m else "01"

def detect_version(stem: str) -> str:
    m = re.search(r'_(v\d+)', stem, re.IGNORECASE)
    return m.group(1).lower() if m else "v1"

# ─────────────────────────────────────────────────────────────────────────────
#  MANIFEST
# ─────────────────────────────────────────────────────────────────────────────

def load_metadata(path: str) -> dict:
    """Load metadata mapping filename -> details."""
    if not Path(path).exists():
        print(f"  [WARNING] Metadata file not found: {path}")
        return {}
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    # Convert list to dict for fast lookup by filename
    out = {item["filename"]: item for item in data}
    print(f"  [OK] Metadata: {len(out)} entries found")
    return out

# ─────────────────────────────────────────────────────────────────────────────
#  VIDEO DISCOVERY
# ─────────────────────────────────────────────────────────────────────────────

def find_videos(folder: str, metadata: dict) -> list:
    """Find all videos and enrich with metadata."""
    p = Path(folder)
    if not p.exists():
        print(f"❌  Folder not found: {folder}"); sys.exit(1)

    exts = {'.mp4', '.webm', '.mov', '.avi', '.mkv', '.flv', '.wmv'}
    videos = []
    
    # We'll use the metadata file as the primary list if available,
    # otherwise we'll scan the folder.
    if metadata:
        for filename, info in metadata.items():
            fp = p / filename
            if fp.exists():
                videos.append({
                    "filepath": str(fp),
                    "filename": filename,
                    "title": info.get("title", clean_title(fp.stem)),
                    "version": info.get("version", detect_version(fp.stem)),
                    "design_style": info.get("design_style", "default"),
                    "num": parse_num(fp.stem)
                })
    else:
        # Fallback to scanning folder
        for f in sorted(p.iterdir()):
            if f.suffix.lower() in exts:
                videos.append({
                    "filepath": str(f),
                    "filename": f.name,
                    "title": clean_title(f.stem),
                    "version": detect_version(f.stem),
                    "design_style": "default",
                    "num": parse_num(f.stem)
                })

    if not videos:
        print(f"❌  No videos found in {folder}"); sys.exit(1)
    return videos

# ─────────────────────────────────────────────────────────────────────────────
#  FFPROBE
# ─────────────────────────────────────────────────────────────────────────────

def ffprobe(fp: str) -> dict:
    r = subprocess.run(
        ["ffprobe", "-v", "quiet", "-print_format", "json",
         "-show_streams", "-show_format", fp],
        capture_output=True, text=True
    )
    info = {"w": 1080, "h": 1920, "duration": 30.0, "has_audio": False, "fps": 60}
    if r.returncode != 0:
        return info
    try:
        d = json.loads(r.stdout)
        for s in d.get("streams", []):
            if s.get("codec_type") == "video":
                info["w"] = int(s.get("width",  1080))
                info["h"] = int(s.get("height", 1920))
                fr = s.get("r_frame_rate", "60/1").split("/")
                if len(fr) == 2 and int(fr[1]) > 0:
                    info["fps"] = round(int(fr[0]) / int(fr[1]))
                if "duration" in s:
                    info["duration"] = float(s["duration"])
            if s.get("codec_type") == "audio":
                info["has_audio"] = True
        if "duration" in d.get("format", {}):
            info["duration"] = float(d["format"]["duration"])
    except Exception:
        pass
    return info

def run_ff(args: list, label: str = ""):
    """Run ffmpeg command. Exit on failure."""
    if label:
        print(f"    ⚙  {label}")
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"] + args
    # Use subprocess.DEVNULL for stdin to prevent issues in some environments
    r = subprocess.run(cmd, stdin=subprocess.DEVNULL)
    if r.returncode != 0:
        print(f"\n❌  ffmpeg failed on: {label}")
        # Re-run with full output for debugging
        subprocess.run(["ffmpeg", "-y"] + args)
        sys.exit(1)

# ─────────────────────────────────────────────────────────────────────────────
#  TITLE CARD  — drawn with Pillow, converted to video by ffmpeg
#  This avoids ALL complex ffmpeg filter expressions
# ─────────────────────────────────────────────────────────────────────────────

def load_fonts(size_big=96, size_med=64, size_sm=36, size_xs=26):
    """Load fonts, fall back to default if none found."""
    from PIL import ImageFont
    candidates = [
        "C:/Windows/Fonts/arialbd.ttf",
        "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/segoeui.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/Library/Fonts/Arial Bold.ttf",
    ]
    def try_load(size):
        for c in candidates:
            if os.path.exists(c):
                try:
                    return ImageFont.truetype(c, size)
                except:
                    pass
        return ImageFont.load_default()

    return {
        "big":  try_load(size_big),
        "med":  try_load(size_med),
        "sm":   try_load(size_sm),
        "xs":   try_load(size_xs),
    }


def draw_title_card_png(info: dict, card_n: int, total: int,
                         out_png: str, W: int, H: int, channel_name: str):
    """
    Draw a static title card PNG using Pillow.
    Clean design: left color bar, style badge, channel name, number, title.
    """
    from PIL import Image, ImageDraw

    style   = info.get("design_style", "default")
    st      = CONFIG["themes"].get(style, CONFIG["themes"]["default"])
    BG      = st["bg"]
    AC      = st["accent"]
    TX      = st["text"]
    LB      = st["label"]

    title = info.get("title", "Simulation")
    num   = info.get("num",   "01")
    version = info.get("version", "v1")

    fonts = load_fonts(size_big=90, size_med=60, size_sm=34, size_xs=24)

    img  = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    # ── Subtle grid lines ──────────────────────────────────────────
    grid_col = tuple(max(0, c - 10) for c in BG)
    for gy in range(0, H, 70):
        draw.line([(0, gy), (W, gy)], fill=grid_col, width=1)

    # ── Thick left accent bar ──────────────────────────────────────
    draw.rectangle([(0, 0), (14, H)], fill=AC)

    # ── Thin bottom accent line ────────────────────────────────────
    draw.rectangle([(0, H - 8), (W, H)], fill=AC)

    # ── Outer border ──────────────────────────────────────────────
    border_col = tuple(max(0, c - 20) for c in TX)
    draw.rectangle([(8, 8), (W - 8, H - 8)], outline=border_col, width=4)

    # ── Progress counter "01 / 15" — top left ────────────────────
    prog_text = f"{card_n:02d}  /  {total:02d}"
    draw.text((36, 40), prog_text, font=fonts["sm"], fill=TX)

    # ── Style badge — top right ─────────────────────────────────
    badge_text = f" {LB} "
    bw, bh = 340, 48
    bx, by = W - bw - 36, 24
    # Badge fill
    draw.rectangle([(bx, by), (bx + bw, by + bh)], fill=AC)
    # Badge border
    draw.rectangle([(bx, by), (bx + bw, by + bh)], outline=TX, width=2)
    # Badge text — centered
    bbox = draw.textbbox((0, 0), badge_text, font=fonts["xs"])
    btw  = bbox[2] - bbox[0]
    draw.text((bx + (bw - btw) // 2, by + 12), badge_text,
              font=fonts["xs"], fill=(255, 255, 255))

    # ── Channel name — centered ────────────────────────────────────
    cy_chan = int(H * 0.36)
    chan_up = channel_name.upper()
    bbox    = draw.textbbox((0, 0), chan_up, font=fonts["xs"])
    ctw     = bbox[2] - bbox[0]
    draw.text(((W - ctw) // 2, cy_chan), chan_up, font=fonts["xs"], fill=TX)
    # Underline
    ul_y = cy_chan + (bbox[3] - bbox[1]) + 6
    draw.line([((W - ctw) // 2, ul_y), ((W + ctw) // 2, ul_y)], fill=AC, width=2)

    # ── Number "#01" ───────────────────────────────────────────────
    cy_num   = int(H * 0.44)
    num_text = f"#{num}"
    bbox     = draw.textbbox((0, 0), num_text, font=fonts["med"])
    ntw      = bbox[2] - bbox[0]
    # Shadow
    draw.text(((W - ntw) // 2 + 3, cy_num + 3), num_text,
              font=fonts["med"], fill=(0, 0, 0, 30))
    # Main
    draw.text(((W - ntw) // 2, cy_num), num_text, font=fonts["med"], fill=AC)

    # ── Main title ─────────────────────────────────────────────────
    cy_title = int(H * 0.54)
    # Wrap if needed
    words    = title.split()
    lines    = []
    line_cur = ""
    for w in words:
        test = (line_cur + " " + w).strip()
        bbox = draw.textbbox((0, 0), test, font=fonts["big"])
        if (bbox[2] - bbox[0]) > W - 120 and line_cur:
            lines.append(line_cur)
            line_cur = w
        else:
            line_cur = test
    if line_cur:
        lines.append(line_cur)

    line_h = 100
    total_title_h = len(lines) * line_h
    ty = cy_title - total_title_h // 2

    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=fonts["big"])
        ltw  = bbox[2] - bbox[0]
        lx   = (W - ltw) // 2
        # Shadow
        draw.text((lx + 4, ty + 4), line, font=fonts["big"],
                  fill=tuple(max(0, c - 60) for c in BG))
        # Main text
        draw.text((lx, ty), line, font=fonts["big"], fill=TX)
        ty += line_h

    # ── Version tag ───────────────────────────────────────────────────
    cy_ver = int(H * 0.72)
    v_text  = f"BUILD: {version.upper()}"
    bbox    = draw.textbbox((0, 0), v_text, font=fonts["sm"])
    vtw     = bbox[2] - bbox[0]
    draw.text(((W - vtw) // 2, cy_ver), v_text, font=fonts["sm"], fill=AC)

    img.save(out_png, "PNG")


def png_to_video(png_path: str, out_path: str, duration: float,
                  W: int, H: int, fps: int):
    """
    Convert a static PNG to a video with simple fade in/out.
    Uses only basic ffmpeg filters — no expressions.
    """
    fade = min(0.35, duration / 5)
    fade_out_start = duration - fade

    run_ff([
        "-loop", "1",
        "-framerate", str(fps),
        "-i", png_path,
        "-f", "lavfi", "-i", "anullsrc=cl=stereo:sr=48000", # Forced standardized audio
        "-vf", (
            f"scale={W}:{H}:force_original_aspect_ratio=decrease,"
            f"pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color=black," # Use black background for padding
            f"fade=t=in:st=0:d={fade:.2f},"
            f"fade=t=out:st={fade_out_start:.2f}:d={fade:.2f},"
            f"format=yuv420p"
        ),
        "-t", str(duration),
        "-r", str(fps),
        "-c:v", "libx264", "-preset", "fast", "-crf", "18",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-pix_fmt", "yuv420p",
        out_path,
    ], f"PNG → video  {Path(out_path).name}")


def make_title_card(info: dict, card_n: int, total: int,
                     tmp_dir: str, W: int, H: int, fps: int,
                     duration: float, channel_name: str) -> str:
    """Full pipeline: draw PNG → convert to video → add silent audio."""
    num     = info.get("num", "01")
    prefix  = f"{card_n:02d}_tc"
    png_p   = os.path.join(tmp_dir, f"{prefix}.png")
    vid_raw = os.path.join(tmp_dir, f"{prefix}_raw.mp4")
    vid_fin = os.path.join(tmp_dir, f"{prefix}.mp4")

    draw_title_card_png(info, card_n, total, png_p, W, H, channel_name)
    png_to_video(png_p, vid_raw, duration, W, H, fps)
    add_silence(vid_raw, vid_fin)

    # Clean up intermediate files
    try:
        os.remove(png_p)
        os.remove(vid_raw)
    except:
        pass

    return vid_fin

# ─────────────────────────────────────────────────────────────────────────────
#  OUTRO CARD
# ─────────────────────────────────────────────────────────────────────────────

def draw_outro_png(channel_name: str, total: int, out_png: str, W: int, H: int, style: str = "default"):
    from PIL import Image, ImageDraw

    st     = CONFIG["themes"].get(style, CONFIG["themes"]["default"])
    BG     = st["bg"]
    AC     = st["accent"]
    TX     = st["text"]
    WHITE  = (255, 255, 255)
    LIGHT  = tuple(int((c + 255) / 2) for c in TX) # Lighter version of text color

    fonts = load_fonts(size_big=110, size_med=52, size_sm=34, size_xs=26)

    img  = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    # Dot grid
    grid_col = tuple(max(0, c - 20) for c in BG)
    for gx in range(40, W, 80):
        for gy in range(40, H, 80):
            draw.ellipse([(gx - 2, gy - 2), (gx + 2, gy + 2)], fill=grid_col)

    # Borders
    draw.rectangle([(10, 10), (W - 10, H - 10)], outline=AC, width=6)
    draw.rectangle([(0, 0), (14, H)], fill=AC)

    # Channel name
    bbox = draw.textbbox((0, 0), channel_name.upper(), font=fonts["big"])
    tw   = bbox[2] - bbox[0]
    cy   = H // 2 - 100
    draw.text(((W - tw) // 2 + 6, cy + 6), channel_name.upper(),
              font=fonts["big"], fill=(0, 0, 0, 50))
    draw.text(((W - tw) // 2, cy), channel_name.upper(),
              font=fonts["big"], fill=TX)

    # Count
    count_text = f"{total} videos compiled"
    bbox = draw.textbbox((0, 0), count_text, font=fonts["med"])
    tw   = bbox[2] - bbox[0]
    draw.text(((W - tw) // 2, H // 2 + 30), count_text,
              font=fonts["med"], fill=AC)

    # Subscribe
    sub_text = "Like  ·  Subscribe  ·  Comment"
    bbox = draw.textbbox((0, 0), sub_text, font=fonts["sm"])
    tw   = bbox[2] - bbox[0]
    draw.text(((W - tw) // 2, H // 2 + 110), sub_text,
              font=fonts["sm"], fill=TX)

    img.save(out_png, "PNG")


def make_outro(channel_name: str, total: int,
               tmp_dir: str, W: int, H: int, fps: int, duration: float, style: str = "default") -> str:
    png_p   = os.path.join(tmp_dir, "outro.png")
    vid_raw = os.path.join(tmp_dir, "outro_raw.mp4")
    vid_fin = os.path.join(tmp_dir, "outro.mp4")

    draw_outro_png(channel_name, total, png_p, W, H, style)
    png_to_video(png_p, vid_raw, duration, W, H, fps)
    add_silence(vid_raw, vid_fin)

    try:
        os.remove(png_p)
        os.remove(vid_raw)
    except:
        pass

    return vid_fin

# ─────────────────────────────────────────────────────────────────────────────
#  SIM VIDEO → LANDSCAPE  (portrait letterbox + audio passthrough)
# ─────────────────────────────────────────────────────────────────────────────

def process_sim(in_fp: str, out_fp: str, W: int, H: int, fps: int, preview: bool):
    vi        = ffprobe(in_fp)
    vw, vh    = vi["w"], vi["h"]
    dur       = vi["duration"]
    has_audio = vi["has_audio"]

    # Fit portrait into output height
    fit_h = H
    fit_w = int(vw * (H / vh))
    if fit_w > W:
        fit_w = W
        fit_h = int(vh * (W / vw))
    # Ensure even dimensions (h264 requirement)
    fit_w -= fit_w % 2
    fit_h -= fit_h % 2
    ox = (W - fit_w) // 2
    oy = (H - fit_h) // 2

    fd  = 0.3
    fos = max(0.0, dur - fd)  # fade out start

    quality = "ultrafast" if preview else "medium"
    crf     = 28 if preview else CONFIG["crf"]

    # Background: stretch, blur, darken
    # Foreground: scale to fit
    # Overlay fg centered on bg
    fc = (
        f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,"
        f"crop={W}:{H},"
        f"boxblur=20:4,"
        f"eq=brightness=-0.22:saturation=0.5"
        f"[bg];"
        f"[0:v]scale={fit_w}:{fit_h}"
        f"[fg];"
        f"[bg][fg]overlay=x={ox}:y={oy},"
        f"fade=t=in:st=0:d={fd:.2f},"
        f"fade=t=out:st={fos:.2f}:d={fd:.2f}"
        f"[v]"
    )

    if has_audio:
        audio_extra  = []
        audio_map    = ["-map", "0:a"]
        audio_filter = [
            "-af",
            f"aresample=48000," # Standardization
            f"afade=t=in:st=0:d={fd:.2f},"
            f"afade=t=out:st={fos:.2f}:d={fd:.2f}",
        ]
        audio_codec  = ["-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]
        audio_label  = "audio=YES (standardized)"
    else:
        audio_extra  = ["-f", "lavfi", "-i",
                        "anullsrc=channel_layout=stereo:sample_rate=48000"]
        audio_map    = ["-map", "2:a"]
        audio_filter = []
        audio_codec  = ["-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]
        audio_label  = "audio=none (silent added)"

    run_ff([
        "-i", in_fp,
        *audio_extra,
        "-filter_complex", fc,
        "-map", "[v]",
        *audio_map,
        *audio_filter,
        *audio_codec,
        "-r", str(fps),
        "-c:v", "libx264", "-preset", quality, "-crf", str(crf),
        "-pix_fmt", "yuv420p",
        "-t", str(dur),
        out_fp,
    ], f"{Path(in_fp).name}  ({vw}×{vh}, {dur:.0f}s, {audio_label})")

# ─────────────────────────────────────────────────────────────────────────────
#  SILENT AUDIO HELPER
# ─────────────────────────────────────────────────────────────────────────────

def add_silence(in_fp: str, out_fp: str):
    """Add a silent AAC audio track to a video-only file."""
    vi  = ffprobe(in_fp)
    dur = vi["duration"]
    run_ff([
        "-i", in_fp,
        "-f", "lavfi", "-i",
        "anullsrc=channel_layout=stereo:sample_rate=48000",
        "-map", "0:v",
        "-map", "1:a",
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-shortest",
        out_fp,
    ])

# ─────────────────────────────────────────────────────────────────────────────
#  FINAL CONCAT
# ─────────────────────────────────────────────────────────────────────────────

def concat_clips(clips: list, out: str):
    lst = out.replace(".mp4", "_list.txt")
    with open(lst, "w") as f:
        for c in clips:
            # Use forward slashes — ffmpeg concat needs them
            abs_p = os.path.abspath(c).replace("\\", "/")
            f.write(f"file '{abs_p}'\n")

    run_ff([
        "-f", "concat", "-safe", "0",
        "-i", lst,
        "-c:v", "libx264", "-preset", "fast", "-crf", str(CONFIG["crf"]),
        "-c:a", "aac", "-b:a", "192k",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        out,
    ], f"Final concat ({len(clips)} clips) → {Path(out).name}")

    try:
        os.remove(lst)
    except:
        pass

# ─────────────────────────────────────────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────────────────────────────────────────

def main():
    ap = argparse.ArgumentParser(
        description="CodeAndGravity — YouTube Compilation Builder v4.0"
    )
    ap.add_argument("--folder",   default=CONFIG["input_folder"])
    ap.add_argument("--output",   default=CONFIG["output_file"])
    ap.add_argument("--metadata", default=CONFIG["metadata_json"])
    ap.add_argument("--preview",  action="store_true",
                    help="Fast draft — low quality, quick render")
    ap.add_argument("--no-title", action="store_true",
                    help="Skip title cards")
    ap.add_argument("--no-outro", action="store_true",
                    help="Skip outro")
    ap.add_argument("--fps",      type=int, default=CONFIG["fps"])
    ap.add_argument("--max",      type=int, default=None,
                    help="Only process first N videos")
    args = ap.parse_args()

    print()
    print("╔══════════════════════════════════════════════════╗")
    print("║  CodeAndGravity — Compilation Builder  v4.0    ║")
    print("╚══════════════════════════════════════════════════╝")
    print(f"  Folder  : {args.folder}")
    print(f"  Output  : {args.output}")
    print(f"  Preview : {args.preview}")
    print()

    # ── Check tools ──────────────────────────────────────────────
    for tool in ["ffmpeg", "ffprobe"]:
        if not shutil.which(tool):
            print(f"❌  '{tool}' not found on PATH.")
            print(f"    Install from: https://ffmpeg.org/download.html")
            sys.exit(1)
    try:
        from PIL import Image
        print("  ✅ ffmpeg + Pillow ready")
    except ImportError:
        print("❌  Pillow not installed.  Run:  pip install Pillow")
        sys.exit(1)

    # ── Load data ────────────────────────────────────────────────
    metadata = load_metadata(args.metadata)
    videos   = find_videos(args.folder, metadata)
    
    available_count = len(videos)
    print(f"  [INFO] Found {available_count} available videos.")
    
    # ── Interactive Input ────────────────────────────────────────
    if args.max:
        total = min(args.max, available_count)
    else:
        try:
            user_input = input(f"  [?] How many videos do you want for this compilation? (1-{available_count}, default={available_count}): ").strip()
            if not user_input:
                total = available_count
            else:
                total = min(int(user_input), available_count)
        except ValueError:
            print("  [!] Invalid input. Using all available videos.")
            total = available_count

    videos = videos[:total]

    print(f"\n  Processing {total} video(s):")
    for v in videos:
        print(f"    [{v['num']}] {v['title']:<32} {v['design_style']}")

    W, H, fps = CONFIG["out_w"], CONFIG["out_h"], args.fps
    tmp = tempfile.mkdtemp(prefix="cag_")
    print(f"\n  Temp folder: {tmp}\n")

    clips = []

    try:
        for i, vid in enumerate(videos):
            n = i + 1
            print(f"\n  ─────────────────────────────────────────────")
            print(f"  [{n}/{total}]  #{vid['num']}  {vid['title']} ({vid['design_style']})")
            print(f"  ─────────────────────────────────────────────")

            # Title card
            if not args.no_title:
                tc = make_title_card(
                    vid, n, total, tmp, W, H, fps,
                    CONFIG["title_card_duration"],
                    CONFIG["channel_name"]
                )
                clips.append(tc)

            # Sim video
            sim_out = os.path.join(tmp, f"{n:02d}_sim.mp4")
            process_sim(vid["filepath"], sim_out, W, H, fps, args.preview)
            clips.append(sim_out)

        # Outro
        if not args.no_outro:
            last_style = videos[-1]["design_style"] if videos else "default"
            print(f"\n  ─────────────────────────────────────────────")
            print(f"  Outro card ({last_style})")
            print(f"  ─────────────────────────────────────────────")
            outro = make_outro(
                CONFIG["channel_name"], total,
                tmp, W, H, fps,
                CONFIG["outro_duration"],
                style=last_style
            )
            clips.append(outro)

        # Final merge
        print(f"\n  ─────────────────────────────────────────────")
        print(f"  Merging {len(clips)} clips...")
        print(f"  ─────────────────────────────────────────────")
        concat_clips(clips, args.output)

        size_mb = Path(args.output).stat().st_size / 1024 / 1024
        print()
        print("  ╔══════════════════════════════════════════╗")
        print(f"  ║  ✅  DONE                               ║")
        print(f"  ║  Output : {Path(args.output).name:<30}║")
        print(f"  ║  Size   : {size_mb:>6.1f} MB                     ║")
        print(f"  ║  Clips  : {len(clips):<3} ({total} sims + cards)      ║")
        print(f"  ║  Res    : {W}×{H} @ {fps}fps           ║")
        print("  ╚══════════════════════════════════════════╝")
        print()

    finally:
        shutil.rmtree(tmp, ignore_errors=True)
        print("  [cleanup] Temp files removed")


if __name__ == "__main__":
    main()