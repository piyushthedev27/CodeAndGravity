# Plan — Loop Physics (series v1)

_Last updated: 2026-10-23_

## Done
- **Engine**: one runtime, music generator, theme `loop`, physics `rings` / `swarm` / `plinko` (+ multiplier gates) / `ray`; videos are JSON specs.
  New: `hook` question + progress bar (spec option, new videos only), `?params=` overrides, `embed.html` for the website.
- **Tooling**: QA (`tools/qa.py`), seed search for story timing, deterministic offline render to mp4 with music, SEO metadata,
  YouTube upload + metadata editing, Instagram Reels publishing (official API).
- **Content**: **16 videos**. 01–10 scheduled on YouTube (Oct 22 → Oct 26). 11–16 (Twinkle Twinkle, Jingle Bells, 6 rings, Mary Had a Little Lamb,
  Row Row Row Your Boat, multiplier plinko "10 balls become 300") are rendered but **not uploaded to YouTube yet**.
- **Instagram (cloud)**: GitHub Actions posts each video at its own time (`ig_slot`), PC can be off. Posted: 01, 02, 03, 08. Queue: 09, 10 (Oct 24),
  06, 07 (Oct 25), 04, 05 (Oct 26), 16, 14 (Oct 27), 11, 15 (Oct 28), 13, 12 (Oct 29), at 12:30 and 17:00 / 09:00–20:00 India time.
  The Windows timer is disabled. See `INSTAGRAM_SETUP.md`.
- **Website** (`web/`, Next.js on Vercel, `codeandgravity.me`): home with live sim, `/videos`, `/videos/[slug]`, 5 topic hubs, `/play` sandbox,
  `/guess-the-song` quiz, `/learn` (5 explainers), `/about`; JSON-LD, sitemap, robots, `llms.txt`, favicon. See `WEBSITE_PLAN.md`.
- **Channel**: SEO titles and descriptions on videos 01–10, keyword line in the channel description, Instagram profile + bio.
- **Cleanup (2026-10-22)**: old v1–v5 retired and archived; the series formerly called "v6" is now **v1**.

- **New format built (2026-10-24)**: `breaker` physics (escalating attempts at the core, from `FORMATS.md` formats 7/8) + prototype video 17 (rendered, not scheduled yet).

- **Production tools (2026-10-26)**: video factory (`bulk_make.py`, batches), compilations (`compile.py`), translations (`yt_translate.py`, applied to 01-16), Facebook Reels tool (waiting for one permission), `IDEAS.md`.
- **Videos 17-26 (status 2026-10-28)**: all rendered, Instagram files made (`exports/ig_v1_NN_*.mp4`), slots set. **YouTube: 17-25 are all SCHEDULED and their ids are saved** (17, 18 Oct 30; 20, 21 Oct 31; 19, 23 Nov 1; 24, 25 Nov 2; 22 Diwali Nov 8). 26 (Silent Night) is held for December.
  Fixes made on the way: `youtube_upload.py` date check (no zero padding), `UPLOAD_MODE=2` env var instead of the prompt, screenshot when 'Next' fails; the four stale drafts (19, 23, 24, 25) were deleted with `tools/yt_delete_drafts.py`.
  **Done 2026-10-28:** translations (hi, id, vi, fil) for 17-25 added and read back; all `ig_v1_17..26_*.mp4` attached to the `ig-videos` release (checked from a screenshot); `main` pushed.
  **Still open:** pin comments after each goes live (17 on Oct 30 12:30 first): `python tools/yt_pin_comment.py v1 all`; the draft replies to viewer comments (`/youtube-comments`) waiting for approval; first live run of `/youtube-analytics`.
- **2026-10-31 week-1 scheduled on YouTube (7 of 14)**: Nov 3 12:30 #32 escape rings, 17:00 #28 break-the-core; Nov 4 12:30 #37 swarm, 17:00 #27 song; Nov 5 12:30 #40 escape rings, 17:00 #34 growing; Nov 6 12:30 #31 break-the-core. Ids recorded, translations (hi/id/vi/fil) added and read back. Held: 29 and 33 (songs, cut), 30 and 36 (multiplier gates, until video 23's 7-day result on Nov 8), 35/38/39 (decide Nov 7-8 from the analytics), 26 (December). Instagram: the 7 `ig_v1_` files still have to be attached to the `ig-videos` release (32 is due first, Nov 3 12:30). The upload tool now stops a stalled upload after 20 minutes.
- **2026-10-31 growth work**: `docs/GROWTH.md` (research + experiments), growth agent `.claude/agents/growth-agent.md`, channel description updated to "every day" (website works; an earlier "wrong DNS" finding was a local network suffix, not a real problem), Instagram captions now 5 hashtags + a send prompt, all docs moved into `docs/` (only `README.md` stays at the root).
- **2026-10-31 decisions and work**: (1) first full analytics: every older video gains about 1 view a day, all views come in the first 2-3 days; all formats sit at 1,100-2,000 views, only multiplier gates video 16 is an outlier (22); new-design break-the-core videos reached 1,170 and 1,425 views in one day; 34 subscribers, 21,016 views in 28 days. (2) Format keep/drop rule and batch mix in `FORMATS.md`. (3) Hashtags for videos 27-40: `#satisfying #simulation #shorts` + format tag + `#viral` (`CHANNEL_SEO.md`); videos 01-26 untouched. (4) Music rotation rule, track pool and check tool: `MUSIC.md`, `tools/music_check.py`; videos 28, 30, 31, 32, 34, 35, 36, 37, 39, 40 re-rendered with their own tracks. (5) Long video: compilation 1 uploaded unlisted (`LONGFORM.md`). (6) `format_samples/` created. (7) All browser tools use `tools/chrome_driver.py`.
- **`/instagram-analytics` skill (2026-10-30)**: Instagram-only analytics skill (`.claude/skills/instagram-analytics/SKILL.md`), same memory as `/youtube-analytics`.
- **Instagram analytics (2026-10-30)**: `tools/ig_snapshot.py` + shared `tools/analytics_store.py` + an Instagram section in `PERFORMANCE.md`; offline-tested (`tools/test_ig_snapshot.py`), first live run pending (the network was down). Without the `instagram_manage_insights` permission it records followers, likes and comments only.
- **Claude skills (2026-10-28)**: `/youtube-comments` (read all channel comments, draft replies, post after your approval) and `/youtube-analytics` (dated snapshots -> `PERFORMANCE.md` -> content plan). Tools: `yt_comments_read.py`, `yt_comments_reply.py`, `yt_snapshot.py`, `analytics_report.py`. How they work: README "Claude skills". First live test of the comment reader: 33 comments found on 2026-10-28; no reply posted yet. The snapshot tool has not had its first live run.
- **Growth work (2026-10-26)**: analytics snapshot (`ANALYTICS.md`), pinned comments on all live videos, numbered series (`episode`) for new videos.

- **2026-11-06 scheduled on YouTube: 45 (Nov 7 12:30), 44 (Nov 7 17:00), 42 (Nov 8 17:00), 41 (Nov 9 12:30), 43 (Nov 9 17:00)**; ids saved for 41-44, 45's Studio row has no link yet (run `python tools/yt_update_meta.py v1 45` later). **Made, not uploaded: 46-49 (`batches/week3.json`: tiny-gap escape, 20-layer breaker, 5-ball race, swarm x5), Instagram slots Nov 10-11.** Video 40's Instagram file was re-encoded at constant 4 Mb/s (the old one failed with ProcessingFailedError every time); `instagram_publish.prepare()` now encodes that way for new files. Release files to attach: ig_v1_40 (replace), 41-49.

- **2026-11-17 scheduled on YouTube (ids saved, 45-51 all read back):** 50 gravity flip (Nov 17 17:00), 51 every hit adds a ball (Nov 18 12:30), 46 tiny gap (Nov 18 17:00), 47 20-layer breaker (Nov 19 12:30), 48 five-ball race (Nov 19 17:00), 49 swarm x5 (Nov 20 12:30). 45's id was saved too. Note: nothing was scheduled for Nov 10-16 (the queue ran out on Nov 9), so the channel had no new video for a week. Test of the new rules: 50 and 51 (see `docs/GROWTH.md` 8b). Instagram: slots for 41-45 passed unposted; 46-51 take the same slots as YouTube; release files ig_v1_40 (new encode) and 41-51 still to attach.

## Next (in this order)
0. **Right now (2026-10-31):** finish the week-1 batch under the new mix (fewer songs, more swarm/escape, multiplier gates 30 and 36 held until video 23's 7-day result on Nov 8), check the re-rendered videos, show the owner the list with dates, then schedule only the first 7 (27-33 order adjusted) and decide the rest around Nov 7-8 from `/youtube-analytics`. Make compilation 1 public after the owner has watched it. Reply to the 8 approved-pending viewer comments (waiting for the owner's yes). Switch `yt_comments_read.py` to Studio's Comments inbox (one page instead of every video) once Studio loads for a layout test.
1. **Finish the upload of 17-26** (see the status line above): drafts check, re-run the five failed uploads, ids, translations, Instagram release files, `SCHEDULE.md`, commit + push.
2. **Add the two permissions to the Facebook/Instagram token** (`pages_manage_posts`, `instagram_manage_insights`; steps in `INSTAGRAM_SETUP.md`), then `python tools/facebook_publish.py check` and `schedule`.
   (Videos 01-16 are all scheduled/posted on YouTube and Instagram; main was pushed on 2026-10-27.)
3. **Website go-live checklist**: DNS valid in Vercel, `NEXT_PUBLIC_SITE_URL`, Google Search Console + submit `/sitemap.xml`, link the site from the YouTube
   description and Instagram links (`assets/instagram_profile_text.md`).
4. **Playlists** on YouTube (plan in `CHANNEL_SEO.md`).
5. **Read the numbers after a week**: YouTube Studio → Analytics (swipe-away, average % viewed, engaged views, search terms) and Instagram
   Insights → Total followers → Most active times. Re-pick titles and posting hours from real data; keep the format that wins.
6. **More videos — see `FORMATS.md`** (25 researched formats, a build order and a test plan: 3 videos per format, measure at 48 h and 7 days). Earlier ideas, best first: more public-domain "guess the song" videos; more multiplier / gate variations;
   a "which one wins?" race (needs a new physics file); growing/shrinking arena; misconception-then-demo physics Shorts; a weekly 3–5 min compilation
   for long-form. Avoid copyrighted songs (Content ID can still claim a modern recording; our audio is synthesised so risk is low, Happy Birthday is the one to double-check).
7. **Website phase 6** (after ~4 weeks): read Search Console, rewrite weak pages, hand-write copy for the best video pages, per-video share images.
8. **Optional later**: AI step that turns an idea into a spec (needs an API key); YouTube Data API uploader to replace browser automation
   (needs a Google Cloud OAuth client; unverified projects may be forced to private uploads, so test with one video first).

## Rules the engine keeps
Seeded randomness · fixed 60 Hz timestep · notes snapped to key and beat · payoff in the first 2/3 of the video · loop-friendly ending ·
safe areas for Shorts/Reels UI (title in the top 330 px, stats above the bottom 300 px) · first frame already shows the action (no empty hook).

## Rules for posting (learned the hard way)
- **One poster only.** The cloud workflow posts Instagram. Never run the Windows timer too — on 2026-10-23 both posted video 03 and one copy had to be deleted by hand.
- Don't edit a posted video's spec or add a `hook` to videos 01–10; they are live.
- Public actions (YouTube/Instagram uploads) are confirmed first and verified by reading the result back from the platform.
- `git pull` before editing `config/status.v1.json` (the workflow commits to it).
- Secrets live in `config/instagram*.json` (local) and GitHub secrets (cloud); the Meta `app_secret` never goes anywhere but that local file.

- 2026-11-19: scheduled 52-59 on YouTube, one per day at 17:00 (Nov 20 heart 52, 21 red vs blue 58, 22 infect 57, 23 split 59, 24 flag 54, 25 cat 53, 26 smiley 55, 27 earth 56); ids saved. New formats paint/teams/split: docs/NEW_FORMATS.md.
- 2026-11-26: scheduled 60 (Nov 28) and 61 (Nov 29) at 17:00 on YouTube (ids -3s7RftjzsI, SfG5v8DNO-4). Built 62-71 (batches/week8.json), not scheduled.
- 2026-11-26: scheduled 62-71 on YouTube, one a day at 17:00, Nov 30 - Dec 9 (ids in config/status.v1.json).
- 2026-11-26: 62's first upload stayed a Studio draft although youtube_upload.py logged 'Scheduled'; re-uploaded (ZFUpBTM2L8Q). Always read the Studio list back. The old draft can be deleted by hand.
- 2026-12-01: new calm sound (docs/MUSIC.md) put on the queued videos 63-71 (same picture) and re-uploaded; 72 (basketball, Dec 10) and 73 (curved mirror, Dec 11) added, all 17:00. New YouTube ids in config/status.v1.json; the replaced uploads (old_yt_id) are Private and can be deleted by hand. Old files are in exports/old_sound/. Google asked for sign-in again: it worked in a normal Chrome window on the upload profile (--user-data-dir=automation_profile), after setting the old profile aside in logs/. One Google login holds both channels, so youtube_upload.py now refuses to upload unless the page is on Code and Gravity.
- 2026-12-01: channel SEO refreshed (description, keywords, which were empty, and four new playlists: picture, battle, chain, waves; docs/CHANNEL_SEO.md). youtube_upload.py: no longer waits on YouTube's "Processing up to HD" step (it stalled a KathaFold upload for 20 minutes); KathaFold's scheduler sets its own channel id for the wrong-channel guard.
- 2026-12-03: made and scheduled 74-77 at 17:00, Dec 12-15 (batches/week9.json): flag Mexico, pendulum 24, flag Philippines, square domino spiral (new shape param in engine/physics/dominoes.js). IG files in exports/ig_upload_74_77 for the ig-videos release; Instagram posts only after status.v1.json is pushed.
- 2026-12-10: uploaded and scheduled 78-92 at 17:00, Dec 16-30 (batches/week10.json), all read back as Scheduled in Studio. 85 and 89 were left as drafts by the uploader and finished by hand. IG files in exports/ig_upload_78_92 for the ig-videos release; Instagram posts only after status.v1.json is pushed.
- 2026-12-23: GROWTH TEST (batches/week11_short.json, rendered in exports/v1_93..97, NOT uploaded or scheduled, needs the user's yes). Every video stalls at 1,200-1,450 views (YouTube's small test group; swipe-away still unread). Five DIFFERENT formats (a first attempt with 5 flag videos was dropped: we are not a flags channel), each 14-17 s instead of 19-40, a question title under 35 characters, own background and soft sound: 93 basketball 'Will all 100 shots score?' (13 s), 94 teams '2 red vs 98 blue' (17 s), 95 dominoes '1 domino knocks 60' (16 s), 96 doors 'Which door wins?' (14.5 s), 97 pendulum '9 pendulums line up again?' (14 s). Judge by feed views and viewed-vs-swiped after 3 days; post one every 2 days, never the same format back to back. Engine: `peek` param added to paint.js (finished picture first; off by default, unused so far).
- 2026-12-26: RELAUNCH 1 JAN 2027 (`docs/RELAUNCH_2027-01-01.md`): research of YouTube Shorts tips (retention, 13-20 s, titles/descriptions, pinned question, playlists, every-2-days rhythm), title/description/upload checklist, new design ideas, calendar 1 Jan (95), 3 Jan (97), 5 Jan (94), 7 Jan (96), 9 Jan (93), all waiting for the owner's yes. Music fix: six new arrangements (`spec.music.style`, `engine/music.js`, `MUSIC.md`), 93-97 re-rendered each with a different one, `music_check.py` checks style repeats, `tools/music_demo.py` previews all.
- 2026-12-26: CLEAN LOOK UPDATE (branch `clean-look`, local commit only, not pushed): applied `docs/code_update.patch` (`1_CODE_UPDATE.md` A-G): `look: clean` + `number` + `view` zoom, dominoes `fill/done`, pendulum `early`, flag race physics + `tools/flagrace_make.py`, specs 98/99/100, 93-97 shortened with clean look, tools read numbers above 99 (render default now 60 fps), pin questions per format, website supports flag race. QA passed on 93-100 (frames per file 1), `music_check 93` OK, website `npm run build` OK, specs 01-92 unchanged. Rendered 94, 95, 97, 98, 99, 100 in `exports/`. January calendar replaced (RELAUNCH section 4). Nothing uploaded.
