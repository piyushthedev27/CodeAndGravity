"""Join finished videos into one longer video (a compilation).
   python tools/compile.py exports/long/best_of_1.mp4 02 03 08 09          # vertical 1080x1920 (a Short, up to 3 minutes)
   python tools/compile.py exports/long/best_of_1.mp4 02 03 08 09 --wide   # 1920x1080 for long-form: the vertical video sits on a blurred copy of itself
The numbers are video numbers (exports/short/v1_<NN>_*.mp4). Videos play in the order given. Upload the result as a normal video (long-form for --wide) and use
YouTube's 'Related video' link on Shorts to point to it."""
import subprocess, sys, tempfile
from pathlib import Path
import imageio_ffmpeg

ROOT = Path(__file__).resolve().parent.parent; FF = imageio_ffmpeg.get_ffmpeg_exe()
out, *nums = [a for a in sys.argv[1:] if not a.startswith("--")]; wide = "--wide" in sys.argv
files = [next((ROOT / "exports" / "short").glob(f"*v1_{int(n):02d}_*.mp4")) for n in nums]
inputs = [x for f in files for x in ("-i", str(f))]
n = len(files)
v = "".join(f"[{i}:v]scale=1080:1920,setsar=1,fps=30[v{i}];" for i in range(n)) + "".join(f"[v{i}][{i}:a]" for i in range(n)) + f"concat=n={n}:v=1:a=1[v][a]"
if wide: v += ";[v]split[a1][b1];[a1]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,boxblur=40:6[bg];[b1]scale=-2:1080[fg];[bg][fg]overlay=(W-w)/2:0[vout]"
else: v += ";[v]null[vout]"
subprocess.run([FF, "-y", "-loglevel", "error", *inputs, "-filter_complex", v, "-map", "[vout]", "-map", "[a]", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out], check=True)
print("wrote", out, f"({Path(out).stat().st_size / 1e6:.1f} MB, {n} videos)")
