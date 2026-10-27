"""Comment bot for the YouTube channel (official YouTube Data API v3, no browser). Reads new top-level comments on all videos and replies to the safe ones.
   python tools/yt_comment_bot.py              # DRY RUN (default): shows what it would do, posts nothing
   python tools/yt_comment_bot.py --post       # really post replies (at most --max per run, default 8, with a pause between posts)
What it replies to (templates, varied by comment id so replies do not repeat word for word):
   * a correct guess on a guess-the-song video  -> "Yes, it is <song>!"        * a wrong short guess -> a friendly nudge (no spoiler)
   * a short compliment ("nice", "love it", emojis) -> a thank-you             * an idea / request ("make one with...") -> thanks + saved to config/comment_state.json ("ideas")
What it never replies to: its own comments, threads that already have replies, comments with links, anything that looks like spam or abuse, questions and long comments
(those go into the 'needs a human' list printed at the end and written to the GitHub job summary).
Setup + safety notes: COMMENT_BOT.md. Credentials: env YT_CLIENT_ID / YT_CLIENT_SECRET / YT_REFRESH_TOKEN, or config/youtube_oauth.json (gitignored, made by tools/yt_auth.py).
Quota: listing costs 1 unit, each reply 50 units (default allowance 10,000 units a day)."""
import argparse, difflib, hashlib, json, os, random, re, sys, time, unicodedata
from datetime import datetime, timedelta, timezone
from pathlib import Path

try: import requests
except ImportError: requests = None

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
CHANNEL = os.environ.get("YT_CHANNEL_ID", "UCBdYaXe_y7O38bzZJSzQxTA")
STATE = ROOT / "config" / "comment_state.json"
API = os.environ.get("YT_API_BASE", "https://www.googleapis.com/youtube/v3")

# ---------- reply templates ----------
T = {
 "correct": ["Yes, that is it! It is {song}. Well done!", "Correct, it is {song}! Your ear is sharp. More guess-the-song loops are coming.", "You got it, {song}! Try the quiz on codeandgravity.me/guess-the-song"],
 "wrong": ["Good try! Listen to the order of the notes once more, it is a very famous tune. The answer is on codeandgravity.me/guess-the-song", "Close to something, but not quite! Replay it and focus on the notes, not the rhythm. Thanks for guessing!"],
 "thanks": ["Thank you! A new physics loop comes every day.", "Glad you like it! Which kind of loop should we make next?", "Thanks for watching! More ball physics soon.", "Appreciate it! Tell us what the ball should do next."],
 "idea": ["Great idea, thank you! We added it to our list.", "Love this suggestion, thanks! It is on our list now.", "Thanks for the idea! We will try to make it."],
 "thanks_hi": ["धन्यवाद! रोज़ एक नया फिज़िक्स लूप आता है।", "शुक्रिया! आगे और वीडियो आएँगे।"],
}
POS = {"nice", "cool", "love", "loved", "great", "awesome", "amazing", "satisfying", "beautiful", "wow", "good", "best", "perfect", "fire", "relaxing", "oddly", "addictive", "hypnotic", "mesmerizing"}
POS_EMOJI = set("😍❤💙💚💜🔥👍👏😮🤯😳🥰✨💯")
IDEA = re.compile(r"\b(make|do|try|add|can you|could you|please|next video|part 2|more like|what if|what about)\b", re.I)
SPAM = re.compile(r"(https?://|www\.|\.com\b|\.ru\b|telegram|whatsapp|sub4sub|subscribe to my|check my channel|my channel|follow me|dm me|crypto|bitcoin|giveaway|earn \$)", re.I)
ABUSE = re.compile(r"\b(fuck|shit|bitch|asshole|stupid|idiot|dumb|trash|garbage|hate|kill yourself|kys)\b", re.I)
STOP = {"the", "a", "an", "in", "of", "and", "is", "it", "to", "song", "little"}

def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()        # "Für Elise" -> "fur elise"
    return re.sub(r"[^a-z0-9 ]+", " ", s)

def is_correct_guess(text, answer):
    sig = [w for w in norm(answer).split() if w not in STOP and len(w) >= 3] or norm(answer).split()
    words = norm(text).split()
    hit = sum(1 for w in sig if any(difflib.SequenceMatcher(None, w, x).ratio() >= 0.8 for x in words))
    return hit / len(sig) >= 0.6

def classify(text, video):
    """-> (kind, reply or None). kind: correct|wrong|thanks|idea|review|skip."""
    t = text.strip(); words = t.split()
    if not t or SPAM.search(t) or ABUSE.search(t): return "skip", None
    if len(t) > 280: return "review", None
    if re.search(r"[ऀ-ॿ]", t) and len(words) <= 12: return "thanks_hi", None       # Hindi: short thanks only
    if video.get("kind") == "song" and video.get("answer"):
        if is_correct_guess(t, video["answer"]): return "correct", None
        if len(words) <= 6 and "?" not in t and not (POS & set(norm(t).split())): return "wrong", None
    if "?" in t and re.search(r"(?<![a-z])(how|what|why|which|where|who|when)(?![a-z])", t, re.I): return "review", None          # real questions need a human
    if IDEA.search(t): return "idea", None
    if "?" in t: return "review", None
    if len(words) <= 12 and (POS & set(norm(t).split()) or POS_EMOJI & set(t)): return "thanks", None
    return "review", None

def make_reply(kind, cid, video):
    pool = T[kind]; r = pool[int(hashlib.sha1(cid.encode()).hexdigest(), 16) % len(pool)]
    return r.format(song=(video.get("answer") or "").title())

# ---------- videos known to us (id -> kind, answer) ----------
def load_videos():
    st = json.loads((ROOT / "config" / "status.v1.json").read_text(encoding="utf-8")); out = {}
    for k, v in st.items():
        if not v.get("yt_id"): continue
        spec = json.loads((ROOT / "specs" / f"{v['spec']}.json").read_text(encoding="utf-8")) if v.get("spec") else {}
        p = spec.get("params", {}); song = spec.get("physics") == "ray" and "growth" not in p and "accel" not in p
        out[v["yt_id"]] = {"num": k, "title": v["title"], "kind": "song" if song else "other", "answer": p.get("banner") if song else None}
    return out

# ---------- API ----------
def creds():
    f = ROOT / "config" / "youtube_oauth.json"; c = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    return {k: os.environ.get(f"YT_{k.upper()}", c.get(k, "")) for k in ("client_id", "client_secret", "refresh_token")}

def access_token():
    c = creds()
    if not all(c.values()): raise SystemExit("Missing credentials (YT_CLIENT_ID / YT_CLIENT_SECRET / YT_REFRESH_TOKEN or config/youtube_oauth.json). See COMMENT_BOT.md.")
    r = requests.post("https://oauth2.googleapis.com/token", data={**c, "grant_type": "refresh_token"}, timeout=60)
    if r.status_code != 200: raise SystemExit(f"token refresh failed: {r.status_code} {r.text[:200]}")
    return r.json()["access_token"]

def list_threads(tok, days=14):
    r = requests.get(f"{API}/commentThreads", headers={"Authorization": f"Bearer {tok}"}, timeout=60,
                     params={"part": "snippet,replies", "allThreadsRelatedToChannelId": CHANNEL, "maxResults": 100, "order": "time", "textFormat": "plainText"})
    r.raise_for_status(); cut = datetime.now(timezone.utc) - timedelta(days=days); out = []
    for it in r.json().get("items", []):
        s = it["snippet"]; top = s["topLevelComment"]; ts = datetime.fromisoformat(top["snippet"]["publishedAt"].replace("Z", "+00:00"))
        if ts < cut: continue
        out.append({"id": top["id"], "video": s.get("videoId"), "text": top["snippet"]["textDisplay"], "author": top["snippet"].get("authorDisplayName", "?"),
                    "author_channel": (top["snippet"].get("authorChannelId") or {}).get("value"), "replies": s.get("totalReplyCount", 0)})
    return out

def post_reply(tok, parent, text):
    r = requests.post(f"{API}/comments?part=snippet", headers={"Authorization": f"Bearer {tok}"}, timeout=60, json={"snippet": {"parentId": parent, "textOriginal": text}})
    if r.status_code >= 400: raise RuntimeError(f"{r.status_code} {r.text[:200]}")
    return r.json()["id"]

# ---------- main ----------
def plan_actions(threads, videos, state):
    todo, human = [], []
    for th in threads:
        if th["author_channel"] == CHANNEL or th["replies"] > 0 or th["id"] in state["replied"]: continue
        v = videos.get(th["video"], {"num": "?", "title": "?", "kind": "other", "answer": None})
        kind, _ = classify(th["text"], v)
        if kind in ("review",): human.append((th, v)); continue
        if kind == "skip": continue
        todo.append((th, v, kind, make_reply("thanks_hi" if kind == "thanks_hi" else kind, th["id"], v)))
    return todo, human

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--post", action="store_true"); ap.add_argument("--max", type=int, default=8); a = ap.parse_args()
    state = json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {"replied": {}, "ideas": []}
    tok = access_token(); videos = load_videos(); threads = list_threads(tok)
    todo, human = plan_actions(threads, videos, state)
    print(f"{len(threads)} recent comments, {len(todo)} to answer, {len(human)} need a human. Mode: {'POST' if a.post else 'DRY RUN'}")
    lines = [f"## YouTube comment bot ({'post' if a.post else 'dry run'})", f"{len(threads)} recent comments · {len(todo)} answered or planned · {len(human)} need a human", ""]
    for th, v, kind, reply in todo[: a.max]:
        line = f"- video {v['num']} · **{kind}** · {th['author']}: “{th['text'][:90]}” → “{reply}”"; print(line)
        if a.post:
            try:
                post_reply(tok, th["id"], reply); state["replied"][th["id"]] = datetime.now(timezone.utc).isoformat(timespec="seconds")
                if kind == "idea": state["ideas"].append({"video": v["num"], "text": th["text"][:200], "author": th["author"], "date": state["replied"][th["id"]]})
                STATE.write_text(json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8"); time.sleep(random.uniform(20, 60))
            except Exception as e: line += f"  **FAILED: {e}**"; print("FAILED:", e); break
        lines.append(line)
    if human:
        lines += ["", "### Needs a human (questions, long or unclear comments)"] + [f"- video {v['num']} · {th['author']}: “{th['text'][:200]}” (comment id `{th['id']}`)" for th, v in human]
        print("\nNeeds a human:"); [print(f"  video {v['num']} {th['author']}: {th['text'][:100]!r}") for th, v in human]
    if os.environ.get("GITHUB_STEP_SUMMARY"): Path(os.environ["GITHUB_STEP_SUMMARY"]).open("a", encoding="utf-8").write("\n".join(lines) + "\n")

if __name__ == "__main__": main()
