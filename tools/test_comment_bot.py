"""Self-check for the comment bot's rules (no network, no credentials): python tools/test_comment_bot.py"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import yt_comment_bot as b

song = {"num": "05", "kind": "song", "answer": "FUR ELISE"}; other = {"num": "02", "kind": "other", "answer": None}
cases = [
    ("It's Für Elise!", song, "correct"), ("fur elise", song, "correct"), ("Fur elize??", song, "correct"),
    ("Happy birthday", song, "wrong"), ("canon", song, "wrong"),
    ("this is so satisfying 😍", other, "thanks"), ("love it", other, "thanks"), ("🔥🔥🔥", other, "thanks"),
    ("make one with 1000 balls", other, "idea"), ("Can you make a version with squares?", other, "idea"),
    ("how do you make these?", other, "review"),                                   # a real question: a human answers
    ("what software did you use", other, "review"),
    ("check my channel https://x.com", other, "skip"), ("subscribe to my channel", other, "skip"), ("you are stupid", other, "skip"),
    ("धन्यवाद बहुत अच्छा", other, "thanks_hi"),
    ("x" * 400, other, "review"),
]
bad = 0
for text, v, want in cases:
    got, _ = b.classify(text, v)
    print(("PASS" if got == want else "FAIL"), repr(text[:40]), "->", got, "" if got == want else f"(wanted {want})"); bad += got != want
r1, r2 = b.make_reply("thanks", "abc", other), b.make_reply("thanks", "abc", other)
assert r1 == r2, "same comment id must always give the same reply"
assert "Fur Elise" in b.make_reply("correct", "id1", song)
threads = [{"id": "1", "video": "v1", "text": "nice", "author": "A", "author_channel": "x", "replies": 0},
           {"id": "2", "video": "v1", "text": "nice", "author": "B", "author_channel": b.CHANNEL, "replies": 0},      # our own comment
           {"id": "3", "video": "v1", "text": "nice", "author": "C", "author_channel": "y", "replies": 2},          # already has replies
           {"id": "4", "video": "v1", "text": "nice", "author": "D", "author_channel": "z", "replies": 0}]
todo, human = b.plan_actions(threads, {"v1": other}, {"replied": {"4": "done"}})
assert [t[0]["id"] for t in todo] == ["1"] and not human, [t[0]["id"] for t in todo]
print("plan_actions skips own / already-replied / answered-before comments: PASS")
sys.exit(1 if bad else 0)
