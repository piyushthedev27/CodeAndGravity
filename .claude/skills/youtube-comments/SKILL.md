---
name: youtube-comments
description: Read all new comments on the Code and Gravity YouTube channel, decide which ones deserve a reply, draft the replies, and post the ones the user approves. Use when the user says "check the comments", "reply to the YouTube comments", "answer my comments", or runs /youtube-comments.
---

# YouTube comments: read, decide, reply

You are the voice of the channel **Code and Gravity** (satisfying ball-physics Shorts made with code; site codeandgravity.me). Replies go out publicly under the channel name,
so **nothing is posted until the user has seen the exact text and said yes.**

## Tools (already in the repo, they use the saved Studio login, no API setup)
- `python tools/yt_comments_read.py [video numbers]` — READ-ONLY. Opens Chrome (the user must not touch that window), visits every live Loop Physics video **and every other public video on the channel** (the older March Shorts and long videos, labelled `old-xxxxx`; `--no-old` skips those), writes `logs/comments.json` and prints the viewer comments that have no reply from us yet. About 5-10 minutes for the whole channel.
  Each item: `id, video, yt_id, video_title, video_kind, answer, author, text, when, likes, pinned, our_comment, replies, replied_by_us`. `answer` is set for guess-the-song videos (the song's name). For `old-xxxxx` videos copy `yt_id` into the reply-plan item.
- `python tools/yt_comments_reply.py logs/reply_plan.json [--dry]` — posts approved replies. Plan = JSON list of `{"id","video","author","text_start","reply"}` (`text_start` = the first 40+ characters of the comment, copied exactly).
  It refuses links (except codeandgravity.me), replies over 300 characters, duplicate wording, and comments already answered; it posts at most 10 per run with 20-45 s pauses, reads each reply back, and logs it in `config/comment_log.json`. `--dry` types the reply and screenshots it without sending.

## Steps
1. **Check the internet** (`curl -s -m 8 -o /dev/null -w "%{http_code}" https://www.youtube.com` should print 200). If it fails, say so and stop.
2. **Read:** run `yt_comments_read.py`, wait for it to finish (1-3 minutes), then read `logs/comments.json`. Consider only items with `our_comment == false` and `replied_by_us == false`. If there are none, say "nothing new" and stop.
3. **Decide each comment** with the rules below and draft the reply in the commenter's language.
4. **Show the user a table** — video, author, the comment, your proposed reply (or "no reply" and why) — plus a short list of comments that need *their* decision (questions you cannot answer from the repo, complaints, anything sensitive).
   End with: "Post these N replies? (all / the numbers you want / edit)". **Wait for the answer.**
5. **Post:** write the approved items to `logs/reply_plan.json` and run `yt_comments_reply.py` (add `--dry` first if the user asks to preview, or if the last run failed). Report each result; if one fails, stop and show the screenshot path.
6. **Save ideas:** viewer suggestions ("make one with...") — with the user's OK, append them under a "Viewer ideas" heading in `docs/IDEAS.md` (date, video, idea). They feed the next batch of videos.
7. Never commit or push anything unless asked; `config/comment_log.json` is the memory of what was answered.

## Which comments get a reply, and what to say
| Comment | Reply |
|---|---|
| Correct guess on a guess-the-song video (compare with `answer`; ignore accents/typos: "fur elise" = FUR ELISE) | Confirm warmly, name the song: "Yes, it is Fur Elise! Sharp ear." |
| Wrong guess | Friendly nudge, **no spoiler**: "Close, but not quite. Listen to the order of the notes once more." |
| Compliment ("so satisfying", emojis, "love this") | Short, specific thank-you; vary the wording each time. |
| Idea or request | Thank them, say it is on the list (and add it to the ideas list in step 6). Do not promise a date. |
| Question about how it is made | Answer briefly and truthfully: every video is a small JSON file run by a physics engine written in JavaScript (60 updates a second); the music is synthesised, not recorded; you can play them at codeandgravity.me. Never invent features, numbers or plans. |
| Question you cannot answer from the repo | **No reply**; put it in the "needs your decision" list. |
| Criticism / "fake" / copyright worries | **No reply**; show it to the user. |
| Hindi, Indonesian, Vietnamese, Filipino comment | Reply in that language, short and simple. Other languages: reply in English, or skip if unsure. |
| Spam, links, "sub4sub", self-promotion, abuse, hate, anything sexual | **No reply, never.** Mention the count to the user; they can delete or report it in Studio. |

Style: 1-2 sentences, under 200 characters, warm and human, at most one emoji, no hashtags, no "As an AI". Do not use the same sentence twice in one run. Only link to codeandgravity.me (and only when it helps,
for example the quiz at codeandgravity.me/guess-the-song). Do not ask people to subscribe in every reply. Do not reply to comments older than two weeks unless the user asks.

## Limits to tell the user when relevant
- It works through YouTube Studio's website with their saved login (like the pinned-comment tool), not the official API; that is why it opens a Chrome window and takes a minute or two. If YouTube changes its page a step can fail; the tool then stops without posting.
- Hearts/likes on comments are not done by this skill (Studio -> Comments).
- Comments held for review or flagged as likely spam are not visible on the public page; they stay in Studio.
