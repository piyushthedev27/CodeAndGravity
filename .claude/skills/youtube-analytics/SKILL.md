---
name: youtube-analytics
description: Check the Code and Gravity YouTube Shorts and Instagram Reels analytics, record a dated snapshot, rank which videos and which formats get the most views, and turn that into the content plan for the next videos. Use when the user says "check the analytics", "which video is performing", "update the performance", "what should we make next", or runs /youtube-analytics.
---

# YouTube + Instagram analytics: measure, record, plan

Goal: keep a running record of how every Short and Reel performs, so the next videos are chosen from data. Nothing here changes anything on YouTube or Instagram (read-only).

## The memory (keep it maintained)
- `config/analytics_log.json` — one entry per day: per-video YouTube views, comments, average % viewed; per-Reel Instagram likes, comments (and views, reach, saves, shares, average watch time once the token has the insights permission); channel totals and Instagram followers. **Append-only history; never delete snapshots.**
- `docs/PERFORMANCE.md` — generated ranking of videos and formats with verdicts. The block between `<!-- NOTES START -->` and `<!-- NOTES END -->` is yours: it survives regeneration.
- `docs/ANALYTICS.md` section 6 — the weekly tracking row (subscribers, views, best video).
- `docs/FORMATS.md` "Tracker" table — the result column per format.
- `docs/IDEAS.md` / `batches/*.json` — where the next videos are queued.

## Steps
1. **Internet check:** `curl -s -m 8 -o /dev/null -w "%{http_code}" https://www.youtube.com` and the same for `https://graph.facebook.com` (Instagram) must print 200 (graph.facebook.com may print 400 or 404, that is fine: any HTTP code means it is reachable; `000` means it is not). If YouTube is unreachable, tell the user and stop; if only Instagram is, do the YouTube part and say Instagram was skipped.
2. **Snapshot:** `python tools/yt_snapshot.py` (opens Chrome for about a minute; tell the user not to touch it; it only reads). It prints the top videos. If it finds fewer videos than are live, say so (YouTube changed its page?) and look at the numbers it did get before trusting them.
2b. **Instagram snapshot:** `python tools/ig_snapshot.py` (no browser, a few seconds; official API; read-only). It prints followers, posts, how many Reels it matched to our videos, and whether the insights permission is present. Both snapshots add to the same dated entry.
3. **Report:** `python tools/analytics_report.py`, then read `docs/PERFORMANCE.md` (it now has an **Instagram** section: followers over time, Reels ranked by score, formats compared).
4. **Interpret honestly** (3-6 bullets to the user, plain words):
   - best and weakest videos and *why* you think so (format, hook, length, topic, posting hour: `config/status.v1.json` has the slot);
   - **Instagram vs YouTube:** does the same video lead on both? Instagram has very few followers, so call its ranking a rough signal; if `insights_available` is false say that plays/reach cannot be read yet and what permission fixes it;
   - which formats are CONTINUE / WATCH / DROP-CANDIDATE, and which have too few videos to judge (say so; do not guess);
   - change since the last snapshot (views gained, subscribers) and the subscribers-per-1,000-views rate;
   - one thing that looks like noise (a video under 3 days old, a single outlier).
5. **Write it down:**
   - replace the text between the NOTES markers in `docs/PERFORMANCE.md` with dated decisions (e.g. "2026-11-04: break-the-core CONTINUE, queue 3 more with 9+ layers; speeding ball WATCH, new hook");
   - add a row to the table in `docs/ANALYTICS.md` section 6 (date, subscribers, views 28 d, views 48 h, avg viewed % of the top video, IG followers, best video, note);
   - update the "Result after 7 days" cell of each format in the `docs/FORMATS.md` Tracker.
6. **Plan the next videos:** for formats marked CONTINUE or lacking videos, propose 3-6 concrete batch items (format, which dials change, title/hook, target second) in the shape of `batches/*.json` (see `tools/bulk_make.py`) and show them to the user. Create or edit a batch file only after they agree. Follow the rules in `docs/FORMATS.md`: at least 3 videos per format, at least two dials different, never the same format back to back, public-domain melodies only.
7. Commit the data files only if the user asks (`config/analytics_log.json`, `docs/PERFORMANCE.md`, `docs/ANALYTICS.md`, `docs/FORMATS.md`).

## Reading the numbers (so you do not over-claim)
- A Short gets most of its views in the first days: compare videos of similar age; the report ranks only videos at least 3 days old and gives views per day.
- Average % viewed above about 60 is healthy for these loops; much lower means the first seconds or the middle drag.
- Subscribers per 1,000 views was about 0.7 on 2026-10-26; a rise after pinned comments / series naming is the thing to look for.
- One format needs at least 3 ranked videos before a verdict; below that, "not enough data" is the correct answer.
- Instagram numbers are likes and comments until the token has the `instagram_manage_insights` permission (see `docs/INSTAGRAM_SETUP.md`, then views, reach, saves, shares and average watch time appear by themselves). The Instagram score is likes + 2 x comments (+ 3 x saves + 3 x shares when available).
- Offline self-check of the Instagram tools: `python tools/test_ig_snapshot.py`.
