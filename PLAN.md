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
- **Comment bot built (2026-10-27), switched off**: `tools/yt_comment_bot.py` + `.github/workflows/yt-comments.yml` + `COMMENT_BOT.md`. It needs your one-time Google Cloud setup (about 15 min) before it can post.
- **Videos made, not yet uploaded**: 17-19 (breaker set), 20-21 (Halloween, slots Oct 31 12:30 / 17:00), 22-26 (Diwali breaker, 4-gate multiplier, growing hexagon, speeding triangle, Silent Night).
- **Growth work (2026-10-26)**: analytics snapshot (`ANALYTICS.md`), pinned comments on all live videos, numbered series (`episode`) for new videos.

## Next (in this order)
1. **Merge `develop` → `main`** (new specs, status with slots for 11–16, docs) **before Oct 27**, or videos 11–16 will not post on Instagram.
2. **YouTube for 11–16**: schedule one video at a time with `tools/youtube_upload.py` (confirm each before it goes public); line the times up with Instagram.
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
