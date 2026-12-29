# Idea backlog and growth levers

How to use: pick ideas, put them in a batch file (`batches/*.json`, see `tools/bulk_make.py`), run the factory, review the frames, then schedule. Ideas marked **ready** use
formats we already have. Always change at least two "dials" between videos of the same format (see `FORMATS.md`).

## 1. The levers (what multiplies output without new ideas)
| Lever | State | How |
|---|---|---|
| **Video factory** | built | `python tools/bulk_make.py batches/<file>.json [--slots auto]` makes spec, seed, QA, render, upload entries and the Instagram file for every item in one run |
| **Facebook Reels** (same videos, Facebook has a big India audience; TikTok is not available in India so it is not used) | tool built, **needs one permission** | `python tools/facebook_publish.py check`, then `schedule` — Facebook schedules natively, no timer needed. Needs `pages_manage_posts` on the token (see `INSTAGRAM_SETUP.md`) |
| **Instagram reach numbers** | tool built, needs one permission | `python tools/instagram_publish.py stats` shows plays/reach once the token has `instagram_manage_insights` |
| **Translated titles** for India (hi), Indonesia (id), Vietnam (vi), Philippines (fil) | built, applied to videos 01-16 | `python tools/yt_translate.py v1 all` (texts in `config/translations.json`; see section 4) |
| **Calendar videos** | Halloween batch made | `batches/done/halloween.json`; next: Diwali, Christmas, New Year (section 2) |
| **Viewer-suggested videos** | process | every pinned comment asks for a guess; read the replies weekly, turn the best requests into a batch item, answer the comment with the video |
| **Compilations** | tool built | `python tools/compile.py exports/long/best_of_1.mp4 02 03 08 09 [--wide]` — vertical Short (up to 3 min) or 16:9 long-form for the "Related video" link |
| **Website pages** | built | every new spec becomes a page automatically; more pages = more search entries |
| **Idea generation** | I write ideas as ready batch items each session | ask for "20 new batch items for format X" |

## 2. Calendar (dates to hit; copyright: only public-domain melodies)
| Date | Theme | Video idea | Status |
|---|---|---|---|
| Sat 31 Oct 2026 | Halloween | `batches/done/halloween.json`: 13 haunted layers (#20) + Bach Toccata guess-the-song (#21) | made, scheduled for Oct 31 |
| Sun 8 Nov 2026 (check the date) | Diwali | `batches/done/november.json`: "Can it break 11 layers of lights?" (#22), gold/orange palette | batch ready |
| 14 Nov | Children's Day (India) | nursery-rhyme songs (format 3) | idea |
| Dec | Christmas | Silent Night guess-the-song (#26 in `november.json`), Joy to the World, Deck the Halls | #26 ready |
| 31 Dec | New Year | Auld Lang Syne guess-the-song, countdown format | idea |
| Jan | Republic Day (India, 26 Jan) | tricolour palette breaker | idea |

## 3. Ready-to-build ideas (existing physics; copy a base spec and change the dials)
**Breaker (reach the core)** — base `17_breaker_core`
1. 3 giant layers, huge tiles, speed starts at 1 ("one layer per attempt").
2. 20 thin layers, 120 segments, very slow growth ("will it ever get through?").
3. Layers spin faster each attempt (add a `spinGrow` dial later).
4. Monochrome white/black palette (`hueSpan 0`) with a red core.
5. Two cores far apart — needs a small engine change.
**Multiplier plinko** — base `16_multiplier_plinko`
6. 3 balls → 1,000 with six gates (×2 ×2 ×2 ×3 ×3 ×5).
7. Gates that divide (×0.5) — needs a small engine change.
8. Only one gate, ×50.
**Guess the song** (public domain) — base `11_name_twinkle`; use `shape`, `bpm`, `key` as dials
9. Silent Night, Joy to the World, Deck the Halls, O Come All Ye Faithful, Auld Lang Syne (Dec–Jan).
10. Greensleeves, Amazing Grace, Scarborough Fair, Londonderry Air, Hot Cross Buns, London Bridge, Row Row Row (done), Mary (done).
11. Numbered series: "Name this song #1 … #20", with "Difficulty: Easy / Medium / Hard" in the hook.
12. Same song at 3 speeds ("slow / normal / fast") — the second-guess hook.
**Growing / speeding ball** — bases `03`, `10`
13. Every shape in `ray.js` (12 shapes) × growth rate 1.05 / 1.07 / 1.1.
14. Two balls: one grows, one shrinks.
**Escape rings** — base `01`
15. 3 / 10 / 12 rings, faster spin, bigger gaps.
**Made 2026-11-06 from the analytics (`batches/done/week3.json`, videos 46-49):** 46 tiny-gap escape ("Can it fit through that gap?"), 47 breaker with 20 thin layers (idea 2 above), 48 five-ball race, 49 swarm with 5 balls per escape (target 300). Titles are short questions (the niche research found ~32-char question titles on the hits). Chosen because escape rings lead on Instagram (13: 82 likes, 32: 37) and breaker 18 / swarm 02 lead on YouTube.
**Built 2026-11-17 (`batches/done/week4.json`, videos 50-51):** gravity flips on every bounce (50) and every wall hit adds a ball (51); engine params `flip` and `multi` in `ray.js`. See `docs/GROWTH.md` section 8b.
**Built 2026-11-19 (`batches/done/week5.json`, 52-56):** Paint the Picture (new `paint.js`), see `docs/NEW_FORMATS.md`.
**Built 2026-11-19 (`batches/done/week6.json`, 57-59):** teams (infect / red vs blue) and split (1 ball -> 256).
**Built 2026-11-19 (`batches/done/week7.json`, 60-61):** dominoes spiral and pendulum wave.
**Next, needs a small engine change (one strange mechanic per video, from the niche research):** spikes that pop a ball; a ball changes colour and spawns when it touches a coloured wall; spiral instead of rings.

**Needs new physics (see `FORMATS.md`)**: escape against a clock, last ball standing, duel with hearts, marble race, domino chain, planets, pendulum wave, hypnotic geometry loop.

## 4. Translations: how to add them (Studio, about 1 minute per language per video)
`config/translations.json` has a title for each of the 16 videos in Hindi, Indonesian, Vietnamese and Filipino, plus one description per language. In Studio: **Languages** (left menu) →
open the video → set its original language to **English** (leave "make this the default for my channel" ticked) → **Add language** → pick the language → paste title and description → **Publish**.
Why: 99.7% of views have no subtitles/translations, and India + Indonesia + Vietnam + Philippines are about 43% of views. The wording is machine-quality, so have a native speaker glance at it if possible.
**Automatic version (built and tested on 2026-10-26):** `python tools/yt_translate.py v1 16` (one video) or `python tools/yt_translate.py v1 all` adds the four languages through Studio, sets English as the
original language if needed, and reads each row back (the saved Hindi title was compared character by character with `translations.json`). Run it for new videos after they are uploaded: add their titles to
`config/translations.json` first. Undo: Studio → Languages → the language → Delete.

## Viewer ideas (from comments, 2026-10-31)
- Video 04 (plinko bell curve), @Firexdragon19: "Whats a bell curve" -> a short explainer / on-screen caption "the bell curve: most balls land in the middle" in the next plinko video.
- Several commenters on the guess-the-song videos count the notes ("Note 1", "2 note"): the note counter works; keep it, and consider a pinned comment asking for the guess *before* the reveal.
- Cross-checked trend: "Will the ball escape?" style videos with multiplying balls and big numbers (1 ball becomes 100 / 1,000) are the direction to test next (`FORMATS.md`, keep/drop rule).

## 5. Batch of 15 videos, 16-30 Dec 2026 (approved and built 2026-12-03: `batches/done/week10.json`, videos 78-92)
One a day at 17:00. Each has its own background and calm sound. Work: **spec** = new settings only, **small** = engine change, **new** = new physics file.
New engines: `sort.js`, `doors.js`, `marble.js`, `orbit.js`. Built as settings only: 25 (snow). Small changes: pendulum colours, triangle dominoes. Not uploaded or scheduled until the owner approves.

| Date | Video | Sound | Work |
|---|---|---|---|
| 16 | Which flag is it? #07 (Indonesia) | bubble pops | spec |
| 17 | Sort race: which sorts first? | marimba, pitch follows bar height | new |
| 18 | Christmas pendulums, red and green | soft chime | spec |
| 19 | Five teams, one winner | bubble pops | spec |
| 20 | Which door: A, B or C? | wood knocks, one bell at the door | small |
| 21 | Triangle domino spiral | wood knocks | small |
| 22 | Which flag is it? #08 (Germany) | bubble pops | spec |
| 23 | Marble race, four colours | light glass clinks (new sound) | new |
| 24 | What is it? (Christmas tree) | bubble pops, chime finish | spec |
| 25 | Snow builds a bell curve | very soft chime | small |
| 26 | 1 ball splits into 1,024 | bubble pops | spec |
| 27 | Which flag is it? #09 (Canada) | bubble pops | spec |
| 28 | Planets line up | low soft bells | new |
| 29 | Basketball, second round | round ball thumps | spec |
| 30 | Hidden year: 2027 | bubble pops, chime finish | spec |
