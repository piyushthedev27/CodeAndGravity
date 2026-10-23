# CodeAndGravity — Loop Physics

Satisfying physics Shorts, made entirely with code: a short **JSON spec** goes in, a finished **mp4 with music** comes out, and the
same files are published to **YouTube Shorts** and **Instagram Reels**.

- YouTube: channel *Code and Gravity* · Instagram: `@codeandgravity`
- Series **v1 "Loop Physics"**: ball-escape challenges, plinko / Galton board, growing and speeding balls, and
  "guess the song" bouncing-ball music games. 10 videos so far (`specs/v1/`).
- The earlier experiments (old v1–v5, 75 hand-written HTML sims) are retired; see *Archive* at the bottom.

## How a video is made

```
specs/v1/NN_name.json        what to show: title, physics, colours, music, SEO title/description   (the only thing you write)
engine/runtime.js            fixed 60 Hz loop, seeded randomness, sound effects, recorder
engine/music.js              backing track (chords, bass, drums, arp) + bounce notes snapped to key and beat
engine/themes/loop.js        the look: navy background, hook title, counters, payoff banner
engine/physics/*.js          rings · swarm · plinko · ray (bouncing ball in a shape, with growth / speed-up / melody options)
player.html?spec=v1/NN_name  plays any spec in a browser
```

Every spec is deterministic: the same seed always gives the same animation, in the browser, in QA and in the final render.

## Everyday commands

| Goal | Command |
|---|---|
| Check specs (errors, ball escaping, blank frames, payoff timing) | `python tools/qa.py v1` |
| Pick a seed so the payoff lands at the right second | `python tools/seed_search.py v1/01_escape_five_rings --target 28 --write` |
| Render one video to mp4 (video + music, loudness-normalised) | `python tools/render.py v1/01_escape_five_rings` → `exports/v1_*.mp4` |
| Make upload entries (titles, descriptions, hashtags) | `python tools/publish_prep.py v1` → `config/status.v1.json` |
| Schedule on YouTube (Chrome, saved login) | `python tools/youtube_upload.py v1 08 09` |
| Change title/description of videos already on YouTube | `python tools/yt_update_meta.py v1` |
| Post on Instagram Reels (official API) | `python tools/instagram_publish.py plan` / `post 08` / `due` |
| Rebuild the preview dashboard | `python tools/build.py` → `index.html` |

New video: copy a spec in `specs/v1/`, change title / params / music / `meta`, then run qa → seed_search → render → publish_prep → upload.
A new kind of motion = one new file in `engine/physics/` (see `rings.js` for the smallest example).

## Setup

```
pip install -r requirements.txt
playwright install chromium
```
- **YouTube upload** opens Chrome once for you to sign in; the login is kept in `automation_profile/`.
- **Instagram**: follow `INSTAGRAM_SETUP.md` (Meta app + Page token). Credentials live in `config/instagram.json` (gitignored).
- Keep tokens and secrets out of git and out of chat. `config/instagram*.json`, `automation_profile/` and `exports/` are gitignored.

## Files you will touch

| Path | What it is |
|---|---|
| `specs/v1/*.json` | one file per video |
| `config/status.v1.json` | per video: rendered?, YouTube slot, YouTube id, Instagram media id |
| `CHANNEL_SEO.md` | channel description, keywords, playlist plan, how titles are written |
| `INSTAGRAM_SETUP.md` | one-time Instagram API setup |
| `assets/` | Instagram profile picture + profile text |
| `PLAN.md` | what is done and what is next |

## Known limits (honest)
- The music is synthesised (no recorded instruments); bounce notes are in key and on the beat, but rhythm follows the bounces.
- YouTube Studio upload is browser automation: Google changes the page often, so it can break. The tool checks the title, date and
  button before it publishes anything, and stops if they do not match.
- Instagram has no "post later" setting in its API: `instagram_publish.py due` must run on a timer (computer on).
- Titles and posting times follow general Shorts advice, not your own analytics. Re-check after a week in YouTube Studio → Analytics.

## Archive
The retired v1–v5 work (75 simulations, old docs and scripts) was moved to `_archive/` (gitignored) and zipped to
`../Automated-Physics-legacy-backup-2026-10-22.zip`. It is also still in git history. Delete `_archive/` whenever you like.
