---
name: instagram-analytics
description: Check the Code and Gravity Instagram Reels analytics on their own (no YouTube, no browser): record a dated snapshot of followers and per-Reel likes, comments (and views, reach, saves, shares, watch time when the token allows), rank the Reels and formats, and say what to make next for Instagram. Use when the user says "check Instagram analytics", "how are the Reels doing", "Instagram insights", or runs /instagram-analytics.
---

# Instagram analytics: measure, record, plan

Read-only: nothing here posts, edits or deletes anything on Instagram. It uses the official Graph API with the token in `config/instagram.json` (or the `IG_*` environment variables). No browser, no Chrome window.
For YouTube and Instagram together use `/youtube-analytics` instead; this skill is the Instagram-only shortcut and writes to the same memory.

## The memory
- `config/analytics_log.json` — one entry per day; this skill fills the `instagram` part (followers, following, posts, `insights_available`) and each video's `ig_*` fields (`ig_likes`, `ig_comments`, and `ig_views`, `ig_reach`, `ig_saved`, `ig_shares`, `ig_interactions`, `ig_avg_watch_s` when available). Same-day entries are merged, so running this never erases the YouTube numbers. Never delete old snapshots.
- `docs/PERFORMANCE.md` — its **Instagram** section is regenerated from the log. The block between `<!-- NOTES START -->` and `<!-- NOTES END -->` is yours and survives regeneration.

## Steps
1. **Reachability:** `curl -s -m 8 -o /dev/null -w "%{http_code}" https://graph.facebook.com` — any HTTP code means reachable; `000` means not. If not reachable, say so and stop (the snapshot cannot run offline).
2. **Snapshot:** `python tools/ig_snapshot.py` (a few seconds). It prints followers, posts, how many Reels it matched to our video numbers, whether insights are available, and the top Reels. If the matched count is lower than the number of posted videos, say which are missing (a deleted post, or a caption that was edited).
3. **Report:** `python tools/analytics_report.py`, then read the **Instagram** section of `docs/PERFORMANCE.md` (followers trend, Reels ranked by score, formats compared, YouTube views next to each Reel).
4. **Interpret honestly** (3-5 plain bullets):
   - followers now and change since the previous snapshot (with only a handful of followers, say that one follower is a big percentage);
   - the top and bottom Reels and a likely reason (format, title, hook, post time from `config/status.v1.json`, `ig_posted_at`);
   - the formats on Instagram vs on YouTube: where they disagree (e.g. a Reel strong on Instagram but average on YouTube) and what that suggests for ordering the next videos;
   - if `insights_available` is false: plays, reach, saves and shares are **not readable**; the fix is the `instagram_manage_insights` permission (see `docs/INSTAGRAM_SETUP.md`, "two extra permissions"); until then read plays in the Instagram app -> Professional dashboard -> Insights, and ask the user to paste them if they want them recorded;
   - one thing that looks like noise (a single viral Reel on 6 followers, a Reel under 2 days old).
5. **Write it down:** add dated Instagram decisions inside the NOTES block of `docs/PERFORMANCE.md` (keep earlier notes, append a new dated line); if the user pastes numbers from the app (plays, reach), add them as a note, never invent them.
6. **Plan:** for the next videos, say which formats to put first on Instagram and which timing to try; propose batch changes only as suggestions (`batches/*.json`, `tools/bulk_make.py`), and edit nothing without the user's OK. Never post, schedule or delete on Instagram from here; posting is done by the GitHub workflow (`docs/INSTAGRAM_SETUP.md`).
7. Commit the data files only if the user asks (`config/analytics_log.json`, `docs/PERFORMANCE.md`).

## Reading the numbers
- Score = likes + 2 x comments (+ 3 x saves + 3 x shares when available). It is a rough ranking, not a measure of reach.
- Likes above the follower count mean Instagram showed the Reel to non-followers: the best sign of reach we can see without insights.
- Instagram only counts a post once its media id is known; `ig_snapshot.py` prefers the post we published (`ig_media_id` in `config/status.v1.json`) when a video has duplicates.
- Offline self-check of the tool: `python tools/test_ig_snapshot.py` (no network needed).
