"""READ-ONLY: collect the comments on every live video of the channel (public watch pages, with the saved upload login) and write them to logs/comments.json.
   python tools/yt_comments_read.py            # all live videos
   python tools/yt_comments_read.py 02 05      # only these video numbers
   python tools/yt_comments_read.py --no-old   # only the numbered Loop Physics videos (default also reads the older March Shorts and long videos, labelled old-<id>)
Each comment: video number/title/kind/answer, author, text, age, like count, pinned?, our_comment? (written by the channel), replied_by_us? (we already answered).
It never clicks Reply or posts anything. Used by the Claude skill `youtube-comments` (.claude/skills/youtube-comments/SKILL.md)."""
import datetime, hashlib, json, os, re, sys, time
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from chrome_driver import service as chrome_service

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent; (ROOT / "logs").mkdir(exist_ok=True)
OURS = "codeandgravity"
status = json.loads((ROOT / "config" / "status.v1.json").read_text(encoding="utf-8")); now = datetime.datetime.now()
log = json.loads((ROOT / "config" / "comment_log.json").read_text(encoding="utf-8")) if (ROOT / "config" / "comment_log.json").exists() else {"replied": {}}

def info(k, v):
    spec = json.loads((ROOT / "specs" / f"{v['spec']}.json").read_text(encoding="utf-8")) if v.get("spec") else {}
    p = spec.get("params", {}); song = spec.get("physics") == "ray" and "growth" not in p and "accel" not in p
    return {"num": k, "title": v["title"], "kind": "guess-the-song" if song else spec.get("physics", "?"), "answer": p.get("banner") if song else None}

def live(v): return v.get("yt_id") and v.get("scheduled_at") and datetime.datetime.strptime(v["scheduled_at"], "%Y-%m-%d %H:%M") <= now - datetime.timedelta(minutes=30)
want = [a for a in sys.argv[1:] if not a.startswith("--")]
vids = [(k, v) for k, v in sorted(status.items()) if live(v) and (not want or k in want)]

o = Options(); o.add_argument(f"--user-data-dir={ROOT / 'automation_profile'}"); o.add_argument("--profile-directory=AutomatedUpload")
for a in ("--no-sandbox", "--disable-dev-shm-usage", "--remote-debugging-port=9251", "--window-size=1400,1300"): o.add_argument(a)
o.add_experimental_option("excludeSwitches", ["enable-automation"]); o.add_experimental_option("useAutomationExtension", False)
d = webdriver.Chrome(service=chrome_service(), options=o)

JS = r"""return [...document.querySelectorAll('ytd-comment-thread-renderer')].map((t, i) => {
  const q = s => { const e = t.querySelector(s); return e ? e.innerText.trim() : ''; };
  const pin = t.querySelector('ytd-pinned-comment-badge-renderer');
  const main = t.querySelector('#comment, ytd-comment-view-model');
  const rep = t.querySelector('ytd-comment-replies-renderer');
  return {i, author: q('#author-text'), text: q('#content-text'), when: q('#published-time-text'), likes: q('#vote-count-middle'),
          pinned: !!(pin && pin.offsetParent !== null), reply_label: rep ? (rep.querySelector('#more-replies, #expander-header') ? rep.querySelector('#more-replies, #expander-header').innerText.trim() : '') : ''};
});"""
JS_REPLIES = r"""const t = document.querySelectorAll('ytd-comment-thread-renderer')[arguments[0]];
return [...t.querySelectorAll('ytd-comment-replies-renderer ytd-comment-view-model, ytd-comment-replies-renderer ytd-comment-renderer')].map(e => (e.querySelector('#author-text') || {innerText: ''}).innerText.trim());"""

JS_ROWS = r"""return [...document.querySelectorAll('ytcp-video-row')].map(r => { const a = r.querySelector('a[href*="/video/"]'); const m = a ? a.href.match(/video\/([\w-]{11})/) : null;
  const t = r.querySelector('#video-title'); return {id: m ? m[1] : null, title: t ? t.innerText.trim() : '', published: /Published/.test(r.innerText)}; });"""

def other_videos(known):
    """Every PUBLIC video/Short on the channel that is not one of our numbered Loop Physics videos (the March Shorts, the long videos)."""
    found = {}
    for tab in ("short", "upload"):
        d.get(f"https://studio.youtube.com/channel/UCBdYaXe_y7O38bzZJSzQxTA/videos/{tab}"); time.sleep(8)
        for _ in range(8):
            for r in d.execute_script(JS_ROWS):
                if r["id"] and r["published"] and r["id"] not in known: found[r["id"]] = r["title"]
            nxt = [e for e in d.find_elements(By.CSS_SELECTOR, "#navigate-after, ytcp-icon-button[aria-label='Next page']") if e.is_displayed() and e.get_attribute("aria-disabled") != "true"]
            if not nxt: break
            d.execute_script("arguments[0].click()", nxt[0]); time.sleep(3)
    return found

out = []
try:
    jobs = [(k, v["yt_id"], info(k, v)) for k, v in vids]
    if not want and "--no-old" not in sys.argv:                  # no numbers given: also the older videos of the channel
        for vid, title in other_videos({v["yt_id"] for v in status.values() if v.get("yt_id")}).items():
            jobs.append((f"old-{vid[:5]}", vid, {"num": f"old-{vid[:5]}", "title": title, "kind": "old video", "answer": None, "yt_id": vid}))
    print(f"{len(jobs)} videos to read", flush=True)
    for k, yid, meta in jobs:
        d.get(f"https://www.youtube.com/watch?v={yid}"); time.sleep(5)
        for _ in range(8):                                        # scroll so the comment list loads
            d.execute_script("window.scrollBy(0, 900)"); time.sleep(1.2)
        threads = d.execute_script(JS)
        for t in threads:
            if not t["author"] or not t["text"]: continue
            n = re.search(r"(\d+)", t["reply_label"] or ""); n = int(n.group(1)) if n else 0
            by_us = False
            if n:                                                 # open the replies to see whether the channel already answered
                try:
                    btn = d.execute_script("const t=document.querySelectorAll('ytd-comment-thread-renderer')[arguments[0]]; const b=t.querySelector('ytd-comment-replies-renderer #more-replies button, ytd-comment-replies-renderer #more-replies'); if(b){b.click(); return true} return false", t["i"])
                    if btn: time.sleep(2.5); by_us = any(OURS in a.lower() for a in d.execute_script(JS_REPLIES, t["i"]))
                except Exception: pass
            cid = hashlib.sha1(f"{k}|{t['author']}|{t['text'][:80]}".encode()).hexdigest()[:10]
            out.append({"id": cid, "video": k, "yt_id": yid, "video_title": meta["title"], "video_kind": meta["kind"], "answer": meta["answer"], "author": t["author"], "text": t["text"],
                        "when": t["when"], "likes": t["likes"] or "0", "pinned": t["pinned"], "our_comment": OURS in t["author"].lower(),
                        "replies": n, "replied_by_us": by_us or cid in log["replied"]})
        print(f"{k}: {len(threads)} comment threads", flush=True)
finally:
    d.quit()

(ROOT / "logs" / "comments.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
todo = [c for c in out if not c["our_comment"] and not c["replied_by_us"]]
print(f"\n{len(out)} comments in total; {sum(c['our_comment'] for c in out)} are ours; {len(todo)} from viewers still without our reply -> logs/comments.json")
for c in todo[:40]: print(f"  [{c['id']}] video {c['video']} {c['author']} ({c['when']}): {c['text'][:110]!r}")
