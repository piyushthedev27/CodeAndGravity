# New formats to test (designed 2026-11-17)

## Why a new format, not another variant
Videos 01-49 are all "a ball and a circle". Views sit at 1,000-2,000 whatever we change (rings, gap, layers, speed). Videos 50-51 test one new rule each. This file is the next step: **change what the viewer does and what the screen looks like**, not the dials.
Research (this session + `docs/FORMATS.md`, `GROWTH.md` 8b): YouTube only documents "viewed vs swiped away" (the first-second choice); hits promise a payoff at the END; replays and comments are the cheap signals we can ask for; third-party blogs warn that the same template repeated gets throttled. Sources are vendor blogs, so treat as direction, not proof.

## Design rules for all four
1. **Viewer has a job in the first second** (guess, pick, predict) and a comment prompt is pinned/on screen. Today nobody has a job.
2. **Different picture** from the ring videos: no circle arena in 3 of 4.
3. **Payoff only at the last 2 s**, then a hard cut to the first frame (seamless loop = replays).
4. 15-25 s, one line of text, one counter, public-domain / generated sound only.
5. Series name + number in the title, so the format can be judged after 3 videos.

---
## A. PAINT THE PICTURE (recommended first)
**What you see:** a black screen. Hundreds of balls fall/bounce and every touch lights one pixel. A hidden image (heart, cat, skull, flag, logo, emoji) appears slowly from noise. Text: "WHAT IS IT? Comment before the end".
**Why it can work:** a guess is built in (comment bait), the payoff is the last second, it looks like nothing else on the channel, and the picture can be anything people search for (flags, animals, country maps for India/Indonesia/Philippines audiences).
**Engine:** new `paint.js`: a 64x64 (or 96x96) mask from the spec (list of strings or a tiny PNG); balls follow normal physics inside a box; hit cell -> colour the mask pixel (brighter if inside the image, dim if outside); counter "PIXELS 1,204 / 3,100". Deterministic seeds, same as now. Build size: about 150 lines + 6 masks.
**Series:** "Paint #01 ... What is it?" Test batch: heart, cat, skull, Indian flag, smiley, Earth.
**Success rule:** viewed-vs-swiped >= 60% and comments >= 5 per video, or views >= 2,500.

## B. PICK A SIDE (red vs blue)
**What you see:** 100 red and 100 blue balls fall through pegs into one bin; the bin fills and the count shows RED 61% / BLUE 39%. Text: "RED or BLUE? Comment your pick".
**Why:** comment polls drive replies; each video has a "winner" people argue about; payoff = final percent.
**Engine:** plinko variant already exists (`plinko`): add two colours and a left/right split at the bottom; no new physics file. Build size: small.
**Series:** "Red vs Blue #n"; later flags (India vs Pakistan is risky; use colours, fruits, teams of shapes).

## C. WHICH DOOR? (A / B / C)
**What you see:** one ball drops through pegs onto three labelled doors A B C; the viewer must guess where it lands. Replay in slow motion at the end shows the exact peg that decided it.
**Why:** a prediction with a visible chaos moment; the deterministic seed means we can pick the path with the most near-misses (seed search already exists).
**Engine:** plinko with one ball + labels + slow-motion final second (a time-scale parameter). Small.

## D. SHRINK TO DUST (split every hit)
**What you see:** one huge ball; each wall hit splits it into two half-size balls until thousands of dust specks fill the screen; counter "BALLS 1 -> 4,096". Different from video 51 (adds a ball): here the SAME mass divides, and size shows the rule.
**Engine:** extend `ray.js` `multi` with `split:true` (child radius = parent/sqrt2, cap 4,000). Medium.

---
## Test plan (so we learn in 2 weeks)
| Week | Videos | Decision |
|---|---|---|
| Nov 24 | A x3 (heart, cat, Indian flag) + B x1 | keep A if it beats the median (1,330) by 1.5x on any one or comments >= 5 |
| Dec 1 | winner x3 more, other new format x2 | drop what is below median after 3 videos |
Never post two videos of the same new format back to back; alternate with one ring video so the old audience stays.
Measure per video at 48 h: views, viewed-vs-swiped (Studio, Advanced), comments, Instagram likes.

## Build order
1. A (new file `paint.js`, 1 day), 2. B (specs only), 3. C (specs + slow motion), 4. D (engine change).
**Built 2026-11-19:** format A as `engine/physics/paint.js` + `batches/done/week5.json`: videos 52 heart, 53 cat, 54 India flag, 55 smiley, 56 earth (QA ok, rendered, no slots, not uploaded). B, C, D not built. Nothing posted or scheduled.

**Built 2026-11-19 (second set, `batches/done/week6.json`, rendered, not uploaded):** `teams.js` = Pick a Side / infection (57 one red ball vs 99 blue, 58 red vs blue 60/60); `split.js` = Shrink to Dust (59, 1 ball -> 256). Still unbuilt: Which Door (C).

---
## More formats and ideas (2026-11-19, batch 2: 24 ideas)
Effort: **spec** = only a new spec/batch, **small** = a param in an existing engine, **new** = new physics file (about a day). Viewer job = what the viewer does in the first second.

### Built engines, new videos (spec only: fastest to test)
| # | Idea | Engine | Viewer job |
|---|---|---|---|
| 1 | Paint: more pictures (rocket, pizza, Pikachu-style blob, Indonesia / Philippines / Vietnam flags, letters "SUBSCRIBE", the viewer's name idea from comments) | paint | guess |
| 2 | Paint a flag series: "Which flag is it? #n" (India done; Japan, Brazil, Germany, France, Indonesia) | paint | guess (country comments = global reach) |
| 3 | Infection with 2 / 5 starters: "2 red balls vs 98" | teams | predict |
| 4 | Three teams: red / blue / green, last team wins | teams (3 colours) | pick a side |
| 5 | Teams of different size: "10 red vs 100 blue: can the small team win?" | teams | underdog bet |
| 6 | Split with bigger cap (1,024) or tiny arena | split | count |
| 7 | Escape rings with the paint idea: each ring pass paints one pixel | rings + paint | guess |
| 8 | Guess the song with a hidden picture painting at the same time | song + paint | two guesses |

### Small engine changes
| # | Idea | Change | Viewer job |
|---|---|---|---|
| 9 | **Which Door? A / B / C** one ball, plinko pegs, slow motion at the deciding peg | plinko: labels + time scale | predict |
| 10 | **Colour change spawns a shape** (ball touches a red wall -> turns red and spawns a copy) | ray: colour walls | watch the rule |
| 11 | **Spikes pop balls**: 100 balls fall, spikes remove them, last ball wins | ray / swarm: spikes | last survivor |
| 12 | **Shrinking arena**: wall moves in every hit, ball must survive | ray: arena scale | will it escape? |
| 13 | **Ball gets heavier**: size and gravity grow, floor cracks | ray: mass param | escalation |
| 14 | **Mirror twins**: two balls start mirrored; one tiny nudge (0.01) and they split apart (chaos) | ray: 2 balls | spot the difference |
| 15 | **Slow-mo payoff replay**: any video ends with a 2 s slow motion of the winning moment | runtime time scale | rewatch |

### New physics (a day each, ranked by my guess of upside)
| # | Idea | What you see | Viewer job |
|---|---|---|---|
| 16 | **Sort race**: bars sort themselves (bubble vs quick) with sound per swap; "Which sorts first?" | `sort.js`: bars + sound | predict |
| 17 | **Domino chain 1 -> 100** growing sizes (catalog #16, 146M-326M views in the niche) | `dominoes.js` | watch |
| 18 | **Marble race, teams** (catalog #11, 37M): 2 teams on a track | `track.js` | pick a side |
| 19 | **Pendulum wave** (catalog #19, 17M): 15 pendulums drifting in and out of sync, calm ASMR | `pendulum.js` | relax / loop |
| 20 | **Orbit / gravity breaks**: planets orbit, add mass until the system flies apart (catalog #18, 16M-19M) | `orbit.js` | what happens? |
| 21 | **Gravity well pool**: balls roll into a hole; the hole count shown, "1,000 balls fall in" | `well.js` | count |
| 22 | **Dice roll / coin flip streak**: "How many heads in a row?" with a running record | `coin.js` | predict |
| 23 | **Reverse physics**: the video plays backwards and balls un-paint a picture | paint reversed | guess |
| 24 | **Hypnotic loop** (catalog #20, 9M-51M): neon polygon layers morph, no ball at all, numbered series | `pattern.js` | calm loop |

### My ranking for the next 2 weeks
1. **Spec-only (fastest, no code):** ideas 1-6 (more flags, 3 teams, underdog, bigger split). Cost: minutes each.
2. **Small:** 9 (Which Door), 11 (spikes last-survivor), 12 (shrinking arena).
3. **New:** 17 (dominoes) and 19 (pendulum wave): both have 100M-scale proof in the niche and are about a day each.
Rule stays the same: never two of one format back to back, test 3 per format, keep what beats the 1,330 median.

### EXCLUDED by the owner (2026-11-19): the "one glowing ball inside one outlined polygon/circle" look
Do not build ideas 10, 12, 13, 14 above (colour walls, shrinking arena, heavier ball, mirror twins) and no more videos of growing / speeding / gravity-flip ball in a shape. Build only visually different engines: paint, teams, plinko doors, dominoes, pendulum wave, sort bars, orbit, marble track, hypnotic pattern.

**Built 2026-11-19 (third set, `batches/done/week7.json`, rendered, not uploaded, no slots):** `dominoes.js` = 60 "100 dominoes, each one bigger" (top-down outward spiral, bigger dominoes fall slower, 27.5 s loop); `pendulum.js` = 61 "21 pendulums, out of sync" (pendulum wave from above, each dot plays a note at the middle, 36 s, ends aligned = seamless loop). Both avoid the banned ball-in-polygon look.

**Backgrounds (2026-11-19):** `spec.bg = {top, bottom, style, tint}` (styles grid, dots, stripes, rays, stars) in `engine/themes/loop.js`; give every new video its own. 60 = warm brown stripes, 61 = teal grid. 52-59 are already in Studio with the old navy.

**Built 2026-11-26 (`batches/done/week8.json`, rendered, QA ok; scheduled on YouTube Nov 30 - Dec 9 on 2026-11-26):** flags 62 Japan, 65 Brazil, 68 Vietnam; teams 63 1 vs 199, 67 three teams, 70 four teams; dominoes 64 (200), 69 (giant last one); pendulum 66 (15), 71 (31). Each has its own background. One a day at 17:00 in number order. 60 and 61 are scheduled Nov 28 and 29.

## E. FLAG RACE (built 2026-12-26, `physics: flagrace`)
Two flags, one ball each, a ball lights every square it touches, every 45 lit squares add a ball (both flags speed up), the first full flag wins; winner glows, loser dims, then a hard cut back. Why: flags are the best subject on the channel (top 3 videos of the month, all comments are on flag videos), and country-vs-country is what small channels in the genre repeat (`docs/CHANNEL_REPORT.md`).
- Make one from two existing flag videos: `python tools/flagrace_make.py 101 65 74` (new number, flag video A, flag video B; `--seeds 120` to search more). It tries 100 seeds, keeps the closest finish (never a tie), mixes top/bottom winner per video, picks a different music style per number, and writes `specs/v1/<num>_flagrace_<a>_<b>.json` (look clean, 7-9 s).
- Then: `python tools/qa.py v1/<num>_ --frames 600`, `python tools/render.py v1/<name>`, `python tools/publish_prep.py v1`.
- Params: `flags`, `cell` (34), `every` (45), `speed`, `ballR`, `gravity`, `pull`/`pullAfter` (steer to dark cells late so the last squares do not drag), `top`, `gap`, `ghost`, `winHold` (45-50). Built: 98 Brazil/Mexico, 99 Philippines/Indonesia, 100 Germany/Canada.
- Video numbers above 99 now work in all tools and the website. Paint flag videos: use `"balls": 7, "home": 0.6, "homeAfter": 0.4, "winHold": 45`.

