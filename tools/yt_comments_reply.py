"""Post replies that a human approved, as the channel, with the saved upload login (the same way yt_pin_comment.py works).
   python tools/yt_comments_reply.py logs/reply_plan.json --dry     # opens each comment, types the reply, takes a screenshot, does NOT send
   python tools/yt_comments_reply.py logs/reply_plan.json           # really posts
Plan file = JSON list: [{"id": "<id from comments.json>", "video": "02", "yt_id": "<only for old-xxxxx videos>", "author": "@name", "text_start": "first 40+ chars of the comment", "reply": "the reply text"}]
Safety: at most 10 replies per run; a 20-45 s pause between posts; stops at the first failure; refuses replies with links (except codeandgravity.me), over 300 characters,
duplicated wording inside the run, or to a comment already in config/comment_log.json; reads the page back (the reply must appear under the comment) before it is logged.
Undo: delete the reply in YouTube Studio -> Comments. Emoji are typed through the page (execCommand), not send_keys."""
import datetime, json, random, re, sys, time
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from chrome_driver import service as chrome_service

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent; (ROOT / "logs").mkdir(exist_ok=True)
args = [a for a in sys.argv[1:] if not a.startswith("--")]; DRY = "--dry" in sys.argv; MAX = 10
if not args: raise SystemExit(__doc__)
plan = json.loads(Path(args[0]).read_text(encoding="utf-8"))
status = json.loads((ROOT / "config" / "status.v1.json").read_text(encoding="utf-8"))
LOGF = ROOT / "config" / "comment_log.json"; log = json.loads(LOGF.read_text(encoding="utf-8")) if LOGF.exists() else {"replied": {}}

def check(plan):
    seen, bad = set(), []
    for p in plan:
        why = None; r = p.get("reply", "")
        if not all(p.get(k) for k in ("id", "video", "author", "text_start", "reply")): why = "missing field"
        elif not (p.get("yt_id") or status.get(p["video"], {}).get("yt_id")): why = "unknown video (old videos need \"yt_id\" in the plan item)"
        elif len(r) > 300: why = "reply longer than 300 characters"
        elif re.search(r"https?://|www\.|\.(com|org|net|ru|io)\b", r.replace("codeandgravity.me", "")): why = "contains a link"
        elif r.strip().lower() in seen: why = "same wording as another reply in this run"
        elif p["id"] in log["replied"]: why = "already replied (config/comment_log.json)"
        seen.add(r.strip().lower())
        if why: bad.append((p.get("id"), why))
    return bad
bad = check(plan)
if bad: raise SystemExit("Plan rejected, nothing was posted: " + "; ".join(f"{i}: {w}" for i, w in bad))
plan = plan[:MAX]

o = Options(); o.add_argument(f"--user-data-dir={ROOT / 'automation_profile'}"); o.add_argument("--profile-directory=AutomatedUpload")
for a in ("--no-sandbox", "--disable-dev-shm-usage", "--remote-debugging-port=9252", "--window-size=1400,1300"): o.add_argument(a)
o.add_experimental_option("excludeSwitches", ["enable-automation"]); o.add_experimental_option("useAutomationExtension", False)
d = webdriver.Chrome(service=chrome_service(), options=o)
vis = lambda root, css: [e for e in root.find_elements(By.CSS_SELECTOR, css) if e.is_displayed()]
FIND = r"""const [a, s] = arguments; const ts = [...document.querySelectorAll('ytd-comment-thread-renderer')];
for (const t of ts) { const au = (t.querySelector('#author-text') || {innerText: ''}).innerText.trim(), tx = (t.querySelector('#content-text') || {innerText: ''}).innerText.trim();
  if (au === a && tx.startsWith(s)) return t; } return null;"""

def reply_one(p):
    yid = p.get("yt_id") or status[p["video"]]["yt_id"]; d.get(f"https://www.youtube.com/watch?v={yid}"); time.sleep(5)
    th = None
    for _ in range(10):                                           # scroll until the comment is loaded
        th = d.execute_script(FIND, p["author"], p["text_start"][:40])
        if th: break
        d.execute_script("window.scrollBy(0, 900)"); time.sleep(1.5)
    if not th: raise RuntimeError("comment not found on the page (deleted or too far down)")
    d.execute_script("arguments[0].scrollIntoView({block:'center'})", th); time.sleep(1)
    btn = th.find_element(By.CSS_SELECTOR, "#reply-button-end button, #reply-button-end"); d.execute_script("arguments[0].click()", btn); time.sleep(2)
    box = vis(th, "ytd-comment-reply-dialog-renderer #contenteditable-root, #contenteditable-root")
    if not box: raise RuntimeError("reply box did not open")
    d.execute_script("arguments[0].focus(); document.execCommand('insertText', false, arguments[1]);", box[0], p["reply"]); time.sleep(1)
    if DRY:
        d.save_screenshot(str(ROOT / "logs" / f"reply_dry_{p['id']}.png")); return "DRY: typed, not sent (logs/reply_dry_%s.png)" % p["id"]
    sub = vis(th, "ytd-comment-reply-dialog-renderer #submit-button button, ytd-comment-reply-dialog-renderer #submit-button")
    if not sub: raise RuntimeError("no send button")
    d.execute_script("arguments[0].click()", sub[0]); time.sleep(5)
    th = d.execute_script(FIND, p["author"], p["text_start"][:40]) or th                   # read back: our reply must be under the comment
    ok = d.execute_script("""const t = arguments[0]; const b = t.querySelector('ytd-comment-replies-renderer #more-replies button'); if (b) b.click();
        return null;""", th); time.sleep(3)
    body = d.execute_script("return arguments[0].innerText", th)
    if p["reply"][:30] not in body: raise RuntimeError("read-back: our reply is not visible under the comment")
    log["replied"][p["id"]] = {"video": p["video"], "author": p["author"], "reply": p["reply"], "at": datetime.datetime.now().isoformat(timespec="seconds")}
    LOGF.write_text(json.dumps(log, indent=2, ensure_ascii=False), encoding="utf-8")
    return "posted and verified"

try:
    for n, p in enumerate(plan):
        try:
            print(f"[{p['id']}] video {p['video']} {p['author']}: {reply_one(p)}", flush=True)
            if not DRY and n < len(plan) - 1: time.sleep(random.uniform(20, 45))
        except Exception as e:
            d.save_screenshot(str(ROOT / "logs" / f"reply_fail_{p['id']}.png")); print(f"[{p['id']}] FAILED - {e} (screenshot in logs/); stopping."); break
finally:
    d.quit()
