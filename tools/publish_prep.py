"""Turn rendered videos into upload-ready entries: config/status.v1.json (same format the uploader already reads).
   python tools/publish_prep.py v1        # reads specs/v1/*.json (meta + title) and exports/short/v1_*.mp4
Existing entries keep their uploaded/scheduled flags, so it is safe to re-run after re-rendering."""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ver = sys.argv[1] if len(sys.argv) > 1 else "v1"
status_path = ROOT / "config" / f"status.{ver}.json"
status = json.loads(status_path.read_text(encoding="utf-8")) if status_path.exists() else {}
BASE_TAGS = ["shorts", "physics", "satisfying", "simulation", "codeandgravity"]

for p in sorted((ROOT / "specs" / ver).glob("*.json")):
    spec = json.loads(p.read_text(encoding="utf-8")); num = p.stem.split("_")[0]; meta = spec.get("meta", {})
    video = ROOT / "exports" / "short" / f"{ver}_{p.stem}.mp4"
    tags = list(dict.fromkeys(meta.get("tags", []) + BASE_TAGS))
    hashtags = meta.get("hashtags") or [t.replace(" ", "") for t in tags[:5]]   # 3-5 hashtags only: more looks spammy
    desc = meta.get("description", spec["title"]) + "\n\n" + " ".join("#" + h.lstrip("#") for h in hashtags)
    e = status.setdefault(num, {"uploaded": False, "uploaded_at": ""})
    e.update(title=meta.get("title", spec["title"]), description=desc, tags=tags, file=video.name,
             export_path=f"exports/short/{video.name}", recorded=video.exists() or video.with_name("ig_" + video.name).exists(), spec=f"{ver}/{p.stem}")
    print(num, "ok " if video.exists() else "NO VIDEO", e["title"].encode("ascii", "replace").decode())
status_path.write_text(json.dumps(status, indent=4, ensure_ascii=False), encoding="utf-8")
