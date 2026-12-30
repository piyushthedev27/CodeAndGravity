"""Offline check (no network, nothing posted): `instagram_publish.py next` must name the video with the OLDEST ig_slot, not the lowest number as text.
   python tools/test_ig_order.py"""
import json, subprocess, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT / "tools")); import instagram_publish as I
d = {"89": {"ig_slot": "2026-12-30 17:00", "export_path": "exports/short/v1_89_x.mp4"}, "100": {"ig_slot": "2026-12-28 17:00", "export_path": "exports/short/v1_100_y.mp4"},
     "9": {"ig_slot": "2026-12-29 17:00", "export_path": "exports/short/v1_9_z.mp4"}, "101": {"ig_slot": "2027-01-04 17:00", "export_path": "exports/short/v1_101_w.mp4"},
     "95": {"ig_slot": "2026-12-20 17:00", "ig_media_id": "x", "export_path": "exports/short/v1_95_p.mp4"}}
for v in d.values(): v.setdefault("title", "t")
tmp = Path(tempfile.mkdtemp()) / "status.v1.json"; tmp.write_text(json.dumps(d), encoding="utf-8"); I.STATUS = tmp
sys.argv = ["x", "next"]; import io, contextlib
out = io.StringIO()
with contextlib.redirect_stdout(out): I.main()
assert out.getvalue().strip() == "ig_v1_100_y.mp4", out.getvalue()        # oldest unposted slot (28 Dec)
d["100"]["ig_media_id"] = "y"; tmp.write_text(json.dumps(d), encoding="utf-8"); out = io.StringIO()
with contextlib.redirect_stdout(out): I.main()
assert out.getvalue().strip() == "ig_v1_9_z.mp4", out.getvalue()          # next oldest is video 9 (29 Dec); text order would have picked 89 (sorted "89" < "9")
print("order ok")
