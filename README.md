# CodeAndGravity — Loop Physics

Satisfying physics Shorts, made entirely with code: a short **JSON spec** goes in, a finished **mp4 with music** comes out, the same file is
posted to **YouTube Shorts** and **Instagram Reels**, and every simulation is also **playable on the website**.

- YouTube: channel *Code and Gravity* · Instagram: `@codeandgravity` · Website: `codeandgravity.me` (`web/`, hosted on Vercel)
- Series **v1 "Loop Physics"**: **100 videos** in `specs/v1/` (state on 2026-12-26: 79 live on YouTube, 5 scheduled to 30 Dec, 16 not uploaded; Instagram 71 posted, 8 behind schedule; current numbers in `docs/SCHEDULE.md`, plan in `docs/PLAN.md` and `docs/RELAUNCH_2027-01-01.md`).
- **17 formats** (`engine/physics/`): ball escape (rings, swarm), ball in a shape (ray: growth, speed-up, guess the song), plinko and multiplier gates, break the core, paint the picture (flags), teams / pick a side, split to dust, dominoes, pendulum wave, basketball, doors, sorting race, marble race, orbit, focus (many balls, one spot) and the flag race (two flags, first full wins).
- Three **Claude skills** (`/youtube-comments`, `/youtube-analytics`, `/instagram-analytics`) read the channel's comments and numbers for you — see *Claude skills* below.
- The earlier experiments (old v1–v5, 75 hand-written HTML sims) are retired; see *Archive* at the bottom.

## How a video is made

```
specs/v1/NN_name.json        what to show: title, hook, physics, colours, music, SEO title/description   (the only thing you write)
engine/runtime.js            fixed 60 Hz loop, seeded randomness, sound effects, recorder, ?seed= and ?params= overrides
engine/music.js              backing track (chords, bass, drums, arp) + bounce notes snapped to key and beat
engine/themes/loop.js        the look: background, title, counters, payoff banner; `look: clean` = one line of text, answer replaces it at the payoff
engine/physics/*.js          17 formats, one file each: rings · swarm · plinko · ray · breaker · paint · teams · split · dominoes · pendulum · basket · doors · sort · marble · orbit · focus · flagrace
player.html?spec=v1/NN_name  plays any spec in a browser (with REC button)      embed.html?spec=...  clean version used by the website
```

Every spec is deterministic: the same seed always gives the same animation, in the browser, in QA, in the final render and on the website.

**New-format videos (11 onward)** have a `"hook"` line in the spec (a question shown for the first 3 s) and a progress bar under the title.
Videos 01–10 were uploaded before this and have no `hook`, so re-rendering them gives exactly what is on YouTube — don't add one to them.

## Everyday commands

| Goal | Command |
|---|---|
| Check specs (errors, ball escaping, blank frames, payoff timing) | `python tools/qa.py v1` (`--frames N` to run longer) |
| Pick a seed so the payoff lands at the right second | `python tools/seed_search.py v1/01_escape_five_rings --target 28 --write` |
| Render one video to mp4 (video + music, loudness-normalised) | `python tools/render.py v1/01_escape_five_rings` → `exports/short/v1_*.mp4` |
| Make upload entries (titles, descriptions, hashtags) | `python tools/publish_prep.py v1` → `config/status.v1.json` |
| Schedule on YouTube (Chrome, saved login) | `python tools/youtube_upload.py v1 08 09` |
| Change title/description of videos already on YouTube | `python tools/yt_update_meta.py v1` |
| Instagram: check token / see plan / next due | `python tools/instagram_publish.py check` / `plan` / `next` |
| Run the website locally | `cd web && npm run dev` → http://localhost:3000 (`npm run build` to test a production build) |
| Make a batch of videos (spec, seed, QA, render, upload entries, Instagram file) | `python tools/bulk_make.py batches/<file>.json [--slots auto]` (see `docs/IDEAS.md`) |
| Join videos into a compilation (vertical or 16:9) | `python tools/compile.py exports/long/best_of.mp4 02 03 08 [--wide]` (long-video plan: `docs/archive/LONGFORM.md`) |
| Upload one long video (unlisted by default) | `python tools/upload_long.py exports/long/best_of_1_wide.mp4 "Title" description.txt [--public]` |
| Set the YouTube channel description from `assets/youtube_channel_description.txt` (`--dry` to preview) | `python tools/yt_channel_description.py [--dry]` |
| Check that no backing track repeats within 3 videos (rule in `docs/MUSIC.md`) | `python tools/music_check.py [first_number]` |
| Offline self-check of the Instagram analytics tools | `python tools/test_ig_snapshot.py` |
| Add translated titles (hi, id, vi, fil) in Studio | `python tools/yt_translate.py v1 all` |
| Facebook Reels: check / schedule | `python tools/facebook_publish.py check` / `schedule` (needs `pages_manage_posts`) |
| Pin a question comment on each published Short | `python tools/yt_pin_comment.py v1 all` (run after new videos go live) |
| Put Shorts into playlists by format (creates missing playlists, checks the selection before saving) | `python tools/yt_playlists.py --dry`, then `python tools/yt_playlists.py` (`--only song`, `--delete song` to rebuild one) |
| Set up the channel Home tab (trailer, Most Watched, by-format sections; dry run unless `--publish`) | `python tools/yt_home_tab.py`, then `python tools/yt_home_tab.py --publish` |
| Read every comment on the channel (read-only) | `python tools/yt_comments_read.py` → `logs/comments.json` (used by `/youtube-comments`) |
| Post replies you approved | `python tools/yt_comments_reply.py logs/reply_plan.json [--dry]` (used by `/youtube-comments`) |
| Record a dated performance snapshot (views, avg % viewed, comments, IG likes per video) | `python tools/yt_snapshot.py` → `config/analytics_log.json` (used by `/youtube-analytics`) |
| Instagram Reels snapshot (followers, per-Reel likes/comments; plus views/reach/saves/shares/watch time once the insights permission is added) | `python tools/ig_snapshot.py` → `config/analytics_log.json` (used by `/youtube-analytics`) |
| Rank videos and formats (YouTube and Instagram), give verdicts | `python tools/analytics_report.py` → `docs/PERFORMANCE.md` (used by `/youtube-analytics`) |
| Quick channel numbers: YouTube Studio / Instagram | `python tools/yt_analytics.py` / `python tools/instagram_publish.py stats` (log them in `docs/ANALYTICS.md`) |

New video: copy a spec in `specs/v1/`, change title / hook / params / music / `meta`, then **qa → seed_search → render → publish_prep → upload**,
and add it to the Instagram queue (see `docs/INSTAGRAM_SETUP.md`, "Adding a new video"). A new kind of motion = one new file in `engine/physics/`
(`rings.js` is the smallest example); an option on an existing one is often enough (plinko's multiplier gates are ~15 lines).
The website picks up a new spec automatically (page, sitemap entry, quiz round for song videos).

## Clean look and flag race (added 2026-12-26)
Optional spec settings, off by default (videos 01-92 are unchanged): `"look": "clean"` (one line of text visible on frame 1; the answer replaces it at the payoff; `"number": true` adds the one moving number), `"view": {"zoom", "x", "y", "toY"}` (enlarges the action), `"bg": {"top": "#07080d", "bottom": "#000000"}`, and in `params` `"winHold": 45` (end 0.8 s after the payoff; `seed_search.py --tail 0.8`). Dominoes: `fill`, `done`; pendulum: `early`. `render.py` now defaults to 60 fps (`--fps 30` still works). Video numbers above 99 work.
New tool: `python tools/flagrace_make.py <num> <flag video A> <flag video B>` makes a two-flag race ("who fills first?", physics `flagrace`) from two existing flag videos and picks the closest seed; see `docs/NEW_FORMATS.md` section E. Design rules: `docs/ENGINE_AND_DESIGN_GUIDE.md`.
Long 16:9 flag tournament (8 or 16 countries, bracket, one soundtrack, chapters, thumbnail, matches as Shorts): `python tools/tournament_make.py <name> <flags...> [--plan] [--shorts 101]`; plan in `docs/LONG_VIDEO_PLAN.md`.

## Posting (how videos reach the platforms)

| Platform | How | State |
|---|---|---|
| YouTube | `tools/youtube_upload.py` drives Studio in Chrome, one video at a time, scheduled | 01–16 live/scheduled; 17, 18, 20, 21 scheduled Oct 30–31; **19, 22–25 not scheduled yet**; 26 held for December (details in `docs/PLAN.md`) |
| Instagram | **GitHub Actions** (`.github/workflows/instagram-due.yml`) posts each video at its `ig_slot` time; works with the PC off | 01–10 and 16 posted at the last check; the rest queued through Nov 8. The video file must be attached to the `ig-videos` release before its slot (`docs/INSTAGRAM_SETUP.md`) |
| Website | Vercel builds from `main` (Root Directory `web`) | live; auto-rebuilds on every push to `main` |

Instagram details, the schedule rules, adding a video and troubleshooting: **`docs/INSTAGRAM_SETUP.md`**.
The old Windows Task Scheduler timer is **disabled** — running it and the cloud together posts a video twice.

## Claude skills (run them from Claude Code in this folder)
Three skills live in `.claude/skills/`. You do not type commands: you start Claude Code in the project and say what you want, or type the skill name. Claude runs the tools, reads the results,
thinks about them, and writes up what it found. **Read-only steps run by themselves; anything public (a reply on YouTube) waits for your "yes".**

### `/youtube-comments` — "check the comments and reply"
1. **Read:** Claude runs `tools/yt_comments_read.py`. It opens Chrome with the saved Studio login, visits every public video of the channel (the Loop Physics videos *and* the older March Shorts / long videos),
   and writes `logs/comments.json`: author, text, age, likes, whether it is our own pinned comment, whether we already answered. Takes about 5–10 minutes; don't touch the Chrome window.
2. **Decide:** Claude goes through every viewer comment that has no reply yet, with the rules in `.claude/skills/youtube-comments/SKILL.md`: confirm a correct song guess, nudge a wrong one without spoiling,
   thank compliments, note ideas, answer simple questions truthfully from this repo, reply in Hindi / Indonesian / Vietnamese / Filipino when the comment is in that language. It never replies to spam, links, abuse,
   criticism or questions it cannot answer — those go to a "needs your decision" list.
3. **Show you the list:** a table with each comment and the exact reply it proposes. **Nothing is posted yet.**
4. **You approve** ("all", the numbers you want, or edits). Claude writes `logs/reply_plan.json` and runs `tools/yt_comments_reply.py`: it opens the comment, types the reply, sends it, reads the page back to confirm the
   reply is there, and records it in `config/comment_log.json` so nothing is answered twice. Up to 10 replies per run, 20–45 s apart, stops at the first problem, refuses links and duplicate wording.
5. **Ideas:** viewer suggestions ("make one with…") can be added to the "Viewer ideas" list in `docs/IDEAS.md` (with your OK) and feed the next batch of videos.
Limits: it works through YouTube Studio's website (like the pinned-comment and translation tools), not the official API, so a Studio page change can make a step stop (it then posts nothing). Comments that YouTube
holds for review or marks as likely spam are not on the public page — look at those in Studio → Comments. It does not "heart" comments.

### `/youtube-analytics` — "which videos and Reels work, what do we make next"
1. **Snapshots:** Claude runs `tools/yt_snapshot.py` (read-only, about a minute, uses Chrome): per video the views, comments and average % viewed from Studio, plus the channel totals. Then `tools/ig_snapshot.py` (read-only, a few seconds, official Instagram API): followers, and per Reel the likes and comments — and views, reach, saves, shares and average watch time as soon as the token has the `instagram_manage_insights` permission. It appends one dated entry to
   `config/analytics_log.json` — this file is the long-term memory; snapshots are never deleted.
2. **Report:** `tools/analytics_report.py` rebuilds `docs/PERFORMANCE.md`, now with an **Instagram** section (followers trend, Reels ranked by a likes/comments/saves/shares score, formats compared on Instagram) next to: videos ranked by views (only videos at least 3 days old, so new ones are not judged too early), the same numbers per **format**
   (escape rings, multiplier plinko, break the core, guess the song, …), growth since the last snapshot, and a verdict per format — CONTINUE (at or above the channel median), WATCH (between half and the median),
   DROP-CANDIDATE (below half) — only once a format has 3 ranked videos; before that it says "not enough data".
3. **Interpretation and plan:** Claude explains the best and weakest videos and why, writes dated decisions into the notes block of `docs/PERFORMANCE.md` (that block survives regeneration), adds the weekly row to
   `docs/ANALYTICS.md`, updates the format tracker in `docs/FORMATS.md`, and proposes 3–6 concrete batch items for the next videos (`batches/*.json`, built with `tools/bulk_make.py`). It only edits or creates a batch file after you agree.
Use it about once a week, a few days after new videos go live.

### `/instagram-analytics` — "how are the Reels doing"
The Instagram-only version of the analytics skill: no browser, a few seconds. Claude runs `tools/ig_snapshot.py` (official Graph API, read-only), rebuilds the **Instagram** section of `docs/PERFORMANCE.md`, and tells you followers, the best and weakest Reels, how formats compare with YouTube, and what is still unreadable (views / reach / saves / shares need the `instagram_manage_insights` permission, see `docs/INSTAGRAM_SETUP.md`). It writes to the same `config/analytics_log.json` as `/youtube-analytics` (same-day entries are merged), never posts or deletes anything on Instagram.

Files the skills use: `.claude/skills/youtube-comments/SKILL.md`, `.claude/skills/youtube-analytics/SKILL.md`, `.claude/skills/instagram-analytics/SKILL.md` (the instructions Claude follows — edit them to change the rules),
`logs/comments.json`, `logs/reply_plan.json` (temporary), `config/comment_log.json`, `config/analytics_log.json`, `docs/PERFORMANCE.md`.

## Setup

```
pip install -r requirements.txt
playwright install chromium
cd web && npm install
```
- **YouTube upload** opens Chrome once for you to sign in; the login is kept in `automation_profile/`.
- **Instagram**: credentials in `config/instagram.json` (local) and as GitHub secrets (cloud). Keep tokens and secrets out of git and out of chat.
  `config/instagram*.json`, `automation_profile/`, `exports/` and `logs/` are gitignored.
- **exports/** (gitignored): `exports/short/` = vertical Shorts (`v1_NN_*.mp4` and the Instagram copies `ig_v1_NN_*.mp4`); `exports/long/` = long 16:9 videos (`long_<name>.mp4/.txt/_thumb.png`, `best_of_*`, samples).
- **Branches**: work on `main` (short-lived branches such as `clean-look` or `cleanup` are merged into `main` and then deleted). `main` is what the cloud and Vercel use. The Instagram workflow commits
  `config/status.v1.json` to `main` after each post, so **`git pull` before editing that file**.

## Files you will touch

| Path | What it is |
|---|---|
| `specs/v1/*.json` | one file per video |
| `config/status.v1.json` | per video: rendered?, YouTube slot/id, Instagram slot (`ig_slot`, India time) and media id |
| `web/` | the website (Next.js); `docs/archive/WEBSITE_PLAN.md` explains it (old) |
| `docs/SCHEDULE.md` | what is posted / scheduled on YouTube and Instagram (`python tools/make_schedule.py --origin` refreshes it) |
| `docs/IDEAS.md` | growth levers, calendar (Halloween, Diwali, Christmas), ready-to-build ideas, how translations work |
| `batches/` | new batch files for the video factory; finished batches are in `batches/done/` |
| `docs/archive/` | old research kept for reference: `COMPETITORS.md`, `WEBSITE_PLAN.md`, `LONGFORM.md` |
| `docs/RELAUNCH_2027-01-01.md`, `docs/CHANNEL_REPORT.md`, `docs/ENGINE_AND_DESIGN_GUIDE.md` | the January plan and calendar, the channel numbers report, how the engine and the clean look work |
| `docs/ANALYTICS.md` | latest numbers, what they mean, growth actions, weekly tracking table |
| `docs/PERFORMANCE.md` | generated ranking of videos and formats with verdicts, plus decision notes (from `config/analytics_log.json`) |
| `.claude/skills/` | the three Claude skills: `youtube-comments`, `youtube-analytics`, `instagram-analytics` |
| `config/analytics_log.json`, `config/comment_log.json` | long-term memory of the skills: dated per-video numbers; which comments were answered |
| `config/translations.json` | translated titles/descriptions (hi, id, vi, fil) used by `tools/yt_translate.py` |
| `docs/FORMATS.md` | researched catalog of 25 video formats (evidence, layout, engine cost) + the test plan |
| `docs/CHANNEL_SEO.md` | channel description, keywords, playlist plan, how titles are written |
| `docs/INSTAGRAM_SETUP.md` | Instagram API setup, cloud posting, troubleshooting |
| `.github/workflows/instagram-due.yml` | the cloud poster |
| `assets/` | profile picture (also the website favicon) + Instagram profile text |
| `docs/GROWTH.md` | the growth plan: research (YouTube feed vs search, Instagram signals), channel settings state, the domain problem, the experiments table, the weekly routine |
| `.claude/agents/growth-agent.md` | the growth agent: runs the weekly routine (snapshots, report, experiments, next-batch proposal) with clear limits on what it may do without asking |
| `assets/youtube_channel_description.txt` | the channel description text (applied with `tools/yt_channel_description.py`) |
| `docs/MUSIC.md` | music rules (new melody per song video, a different backing track within every 3 videos), the track pool, the public-domain-only decision |
| `docs/archive/LONGFORM.md` | long 16:9 videos: compilation tools, compilation 1, weekly plan |
| `format_samples/` | one finished sample video per format (8 files) to review the design; copies, safe to delete |
| `tools/chrome_driver.py` | shared Chrome driver for all Selenium tools; falls back to the saved driver when the online driver check fails (this is what a network outage used to break) |
| `docs/PLAN.md` | what is done and what is next |

## Known limits (honest)
- The music is synthesised (no recorded instruments); bounce notes are in key and on the beat, but rhythm follows the bounces.
- YouTube Studio upload is browser automation: Google changes the page often, so it can break. The tool checks the title, date and
  button before it publishes anything, and stops if they do not match.
- The skills and the upload / pin / translate tools drive YouTube Studio through the browser with your saved login. YouTube's terms generally do not allow automated access outside the official API
  (I found no explicit ruling for owner-side Studio use), so they run slowly, one item at a time, and replies are only posted after you approve them.
- Instagram has no "post later" setting in its API, so the cloud workflow checks every 15 min (GitHub may be 5–30 min late). The API cannot delete a post.
- Titles and posting times follow general advice, not your own analytics. Re-check after a week (YouTube Studio → Analytics, Instagram → Most active times).
- The website's per-video FAQs are templated per video type; hand-written copy ranks better.

## Archive
The retired v1–v5 work (75 simulations, old docs and scripts) was moved to `_archive/` (gitignored) and zipped to
`../Automated-Physics-legacy-backup-2026-10-22.zip`. It is also still in git history. Delete `_archive/` whenever you like.
