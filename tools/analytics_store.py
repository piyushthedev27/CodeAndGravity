"""Shared helper for config/analytics_log.json: yt_snapshot.py (YouTube) and ig_snapshot.py (Instagram) each add their part to TODAY's entry, so running one never erases the other.
Append-only history: one entry per day, older days are never touched."""
import datetime, json
from pathlib import Path

LOG = Path(__file__).resolve().parent.parent / "config" / "analytics_log.json"

def load(path=LOG):
    return json.loads(Path(path).read_text(encoding="utf-8")) if Path(path).exists() else {"snapshots": []}

def merge_today(channel=None, instagram=None, videos=None, path=LOG, day=None):
    """Add values to today's snapshot (created if missing). Video fields are merged field by field."""
    log = load(path); day = day or datetime.date.today().isoformat()
    snap = next((s for s in log["snapshots"] if s["date"] == day), None)
    if snap is None: snap = {"date": day, "channel": {}, "instagram": {}, "videos": {}}; log["snapshots"].append(snap)
    snap.setdefault("channel", {}).update(channel or {}); snap.setdefault("instagram", {}).update(instagram or {})
    for n, fields in (videos or {}).items(): snap.setdefault("videos", {}).setdefault(n, {}).update({k: v for k, v in fields.items() if v is not None})
    log["snapshots"].sort(key=lambda s: s["date"])
    Path(path).write_text(json.dumps(log, indent=1, ensure_ascii=False), encoding="utf-8", newline="\n")
    return snap, len(log["snapshots"])
