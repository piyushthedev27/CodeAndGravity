# CodeAndGravity — Loop Physics

Satisfying physics Shorts, made entirely with code: a short **JSON spec** goes in, a finished **mp4 with music** comes out, the same file is
posted to **YouTube Shorts** and **Instagram Reels**, and every simulation is also **playable on the website**.

- YouTube: channel *Code and Gravity* · Instagram: `@codeandgravity` · Website: `codeandgravity.me` (`web/`, hosted on Vercel)
- Series **v1 "Loop Physics"**: ball-escape challenges, plinko / Galton board, multiplier plinko, growing and speeding balls, and
  "guess the song" bouncing-ball music games. **16 videos** so far (`specs/v1/`).
- The earlier experiments (old v1–v5, 75 hand-written HTML sims) are retired; see *Archive* at the bottom.

## How a video is made

```
specs/v1/NN_name.json        what to show: title, hook, physics, colours, music, SEO title/description   (the only thing you write)
engine/runtime.js            fixed 60 Hz loop, seeded randomness, sound effects, recorder, ?seed= and ?params= overrides
engine/music.js              backing track (chords, bass, drums, arp) + bounce notes snapped to key and beat
engine/themes/loop.js        the look: navy background, hook title, counters, payoff banner; hook text + progress bar when spec.hook is set
engine/physics/*.js          rings · swarm · plinko (incl. multiplier gates) · ray (bouncing ball in a shape: growth / speed-up / melody) · breaker (escalating attempts at a core)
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
| Render one video to mp4 (video + music, loudness-normalised) | `python tools/render.py v1/01_escape_five_rings` → `exports/v1_*.mp4` |
| Make upload entries (titles, descriptions, hashtags) | `python tools/publish_prep.py v1` → `config/status.v1.json` |
| Schedule on YouTube (Chrome, saved login) | `python tools/youtube_upload.py v1 08 09` |
| Change title/description of videos already on YouTube | `python tools/yt_update_meta.py v1` |
| Instagram: check token / see plan / next due | `python tools/instagram_publish.py check` / `plan` / `next` |
| Run the website locally | `cd web && npm run dev` → http://localhost:3000 (`npm run build` to test a production build) |
| Make a batch of videos (spec, seed, QA, render, upload entries, Instagram file) | `python tools/bulk_make.py batches/<file>.json [--slots auto]` (see `IDEAS.md`) |
| Join videos into a compilation (vertical or 16:9) | `python tools/compile.py exports/best_of.mp4 02 03 08 [--wide]` |
| Add translated titles (hi, id, vi, fil) in Studio | `python tools/yt_translate.py v1 all` |
| Facebook Reels: check / schedule | `python tools/facebook_publish.py check` / `schedule` (needs `pages_manage_posts`) |
| YouTube comment bot (replies to safe comments; ships OFF, setup in `COMMENT_BOT.md`) | `python tools/yt_comment_bot.py` (dry run) / `--post`; rules test: `python tools/test_comment_bot.py` |
| Pin a question comment on each published Short | `python tools/yt_pin_comment.py v1 all` (run after new videos go live) |
| Weekly numbers: YouTube Studio / Instagram | `python tools/yt_analytics.py` / `python tools/instagram_publish.py stats` (log them in `ANALYTICS.md`) |
| Rebuild the old preview dashboard | `python tools/build.py` → `index.html` |

New video: copy a spec in `specs/v1/`, change title / hook / params / music / `meta`, then **qa → seed_search → render → publish_prep → upload**,
and add it to the Instagram queue (see `INSTAGRAM_SETUP.md`, "Adding a new video"). A new kind of motion = one new file in `engine/physics/`
(`rings.js` is the smallest example); an option on an existing one is often enough (plinko's multiplier gates are ~15 lines).
The website picks up a new spec automatically (page, sitemap entry, quiz round for song videos).

## Posting (how videos reach the platforms)

| Platform | How | State |
|---|---|---|
| YouTube | `tools/youtube_upload.py` drives Studio in Chrome, one video at a time, scheduled | 01–10 scheduled Oct 22–26; **11–16 not uploaded** |
| Instagram | **GitHub Actions** (`.github/workflows/instagram-due.yml`) posts each video at its `ig_slot` time; works with the PC off | 01, 02, 03, 08 posted; 04–07, 09–10 queued Oct 24–26; 11–16 queued Oct 27–29 |
| Website | Vercel builds from `main` (Root Directory `web`) | live; auto-rebuilds on every push to `main` |

Instagram details, the schedule rules, adding a video and troubleshooting: **`INSTAGRAM_SETUP.md`**.
The old Windows Task Scheduler timer is **disabled** — running it and the cloud together posts a video twice.

## Setup

```
pip install -r requirements.txt
playwright install chromium
cd web && npm install
```
- **YouTube upload** opens Chrome once for you to sign in; the login is kept in `automation_profile/`.
- **Instagram**: credentials in `config/instagram.json` (local) and as GitHub secrets (cloud). Keep tokens and secrets out of git and out of chat.
  `config/instagram*.json`, `automation_profile/`, `exports/` and `logs/` are gitignored.
- **Branches**: work on `develop`, merge to `main` by pull request. `main` is what the cloud and Vercel use. The Instagram workflow commits
  `config/status.v1.json` to `main` after each post, so **`git pull` before editing that file**.

## Files you will touch

| Path | What it is |
|---|---|
| `specs/v1/*.json` | one file per video |
| `config/status.v1.json` | per video: rendered?, YouTube slot/id, Instagram slot (`ig_slot`, India time) and media id |
| `web/` | the website (Next.js); `WEBSITE_PLAN.md` explains it |
| `SCHEDULE.md` | what is posted / scheduled on YouTube and Instagram (`python tools/make_schedule.py --origin` refreshes it) |
| `COMMENT_BOT.md` | the comment bot: what it answers, one-time Google setup, safety |
| `IDEAS.md` | growth levers, calendar (Halloween, Diwali, Christmas), ready-to-build ideas, how translations work |
| `batches/*.json` | batch files for the video factory (`halloween.json`, `november.json`) |
| `ANALYTICS.md` | latest numbers, what they mean, growth actions, weekly tracking table |
| `FORMATS.md` | researched catalog of 25 video formats (evidence, layout, engine cost) + the test plan |
| `CHANNEL_SEO.md` | channel description, keywords, playlist plan, how titles are written |
| `INSTAGRAM_SETUP.md` | Instagram API setup, cloud posting, troubleshooting |
| `.github/workflows/instagram-due.yml` | the cloud poster |
| `assets/` | profile picture (also the website favicon) + Instagram profile text |
| `PLAN.md` | what is done and what is next |

## Known limits (honest)
- The music is synthesised (no recorded instruments); bounce notes are in key and on the beat, but rhythm follows the bounces.
- YouTube Studio upload is browser automation: Google changes the page often, so it can break. The tool checks the title, date and
  button before it publishes anything, and stops if they do not match.
- Instagram has no "post later" setting in its API, so the cloud workflow checks every 15 min (GitHub may be 5–30 min late). The API cannot delete a post.
- Titles and posting times follow general advice, not your own analytics. Re-check after a week (YouTube Studio → Analytics, Instagram → Most active times).
- The website's per-video FAQs are templated per video type; hand-written copy ranks better.

## Archive
The retired v1–v5 work (75 simulations, old docs and scripts) was moved to `_archive/` (gitignored) and zipped to
`../Automated-Physics-legacy-backup-2026-10-22.zip`. It is also still in git history. Delete `_archive/` whenever you like.
