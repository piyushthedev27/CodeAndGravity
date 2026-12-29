# Video formats — research catalog (2026-10-23)

Goal: ~25 distinct formats to test, so our own analytics show which one earns views. Nothing here is a copy: it is the *mechanic and layout* that
worked, rebuilt with our own shapes, colours, melodies and numbers.

## How this was researched
- Opened the public Shorts page of `@CodeCraftedPhysics` (474K subscribers, 298 videos) and read 255 Shorts: median ~205K views, 58 above 1M, six above 10M.
- Ran 50 YouTube searches about the niche (ball sims, marble runs, dominoes, soft body, fluids, space, illusions, …) and collected **1,740 Shorts**:
  70 have 10M+ views, 126 have 3M+. Titles and view counts are lifetime totals (no upload dates are shown).
- Captured frames over time of 14 of the 10M+ videos and studied their layout. Formats marked "seen" were watched frame by frame; the rest are
  classified from title + view count only. Audio was not judged (browser muted) — sound clearly matters for ASMR-style videos.
- Caveat: these are the winners; we can't see the thousands of similar videos that failed. Treat the catalog as ideas to test, not guarantees.

## What the big winners have in common
1. **One goal that is visible from frame one** (reach the center, escape, be the last one alive, name the song).
2. **A number on screen that moves**: a counter or label ("5,000,000 → 0", "Initial velocity 1.55 → 38.55 px/f", "1kg → 10 → 100 → 1000kg",
   "Current gravity 166 → 66", hearts that drop). Viewers stay to see where the number ends.
3. **Extreme scale in the title** (5 million rings, 1 to 100 dominoes, 20,000 cubes, 0 to 1 billion particles).
4. **Escalation across repeated attempts or stages**, with the payoff last ("When it *finally* reached the center").
5. **Very little text**: one question or rule line at the top and the number label. Big colourful shapes fill the width. Black / very dark background.
6. **Series naming**: "#04", "PART 8", "[2]", "V2" — a numbered series gives people a reason to come back.
7. **Short reaction titles** with an emoji (💀 😭 🤔); hashtags `#satisfying #asmr #adhd #simulation`.
8. **Length varies**: 19–23 s hits exist (86M, 39M) next to 60 s hits. The ball-escape/song hits are 19–38 s; the "attempts" hits are 53–69 s.

## The catalog
Engine status: **have** = our engine already does it · **small** = a param or small change · **new** = new physics file in `engine/physics/`.

| # | Format | Evidence (views, length) | What it looks like / mechanic | Engine |
|---|---|---|---|---|
| 1 | **Escape with extreme scale** | "Will the ball escape 5 million rings?" 86M, 23 s (seen) | Thousands of thin rainbow rings, tiny ball at center, number counts 5,000,000 → 0, question text on top | small–new (many thin rings + counter) |
| 2 | **Escape against a clock** | "Will a ball escape?" 36M, 35 s (seen) | Ring with a gap; balls added one by one; caption "Each ball has 4 seconds to escape" | small (swarm + timer + elimination) |
| 3 | **Guess the song (numbered series)** | "Which song is the bouncing ball playing?" 39M / 22M, 19 s (seen); "GUESS THE SONG (PART 8)" 11M; "Do you recognise this song?" 16M | Ball bounces, each bounce = a note; "Difficulty: Hard" label; part numbers | have |
| 4 | **Guess the song, difficulty tiers** | "Guess the song — Difficulty: Hard" 19M, 38 s (seen) | Same, labelled Easy / Medium / Hard so people compare | have (label) |
| 5 | **Ball grows every bounce** | "Everytime the ball bounces, it gets bigger" 22M, 59 s (seen); 27M phonk version | Ball leaves a thick colour trail that fills the circle | have (add trail stamps) |
| 6 | **Faster every bounce** | "The balls get faster with each bounce" 18M, 68 s (seen) | Several balls, glowing ray lines, speed rising | have |
| 7 | **Escalating attempts at the core** | "When it finally reached the center" 27M, 63 s (seen); "Can it break the whole spiral?" 11M | Spiral/rings, goal icon at center, label "Speed: x" rises each attempt, shards on breaks | **built** (`breaker`, video 17) |
| 8 | **Parameter drops until it works** | "How did the 4th ball even miss it?" 18M, 69 s (seen) | Same spiral but the label is "Current gravity: 166 → 66" | small (`breaker` with a different label) |
| 9 | **Last ball standing** | "Which ball will be the last one standing?" 18M, 68 s (seen) | Several balls in a circle, ray lines, balls eliminated one by one | small–new |
| 10 | **Duel with hearts and weapons** | "Bouncing Ball Duel — Crimson Red vs Cornflower Blue" 13M, 34 s (seen) | Two faces, hearts at the top, pick-up weapons, hit sparks | new (`duel`) |
| 11 | **Team marble race** | "Russia vs USA marble race" 37M, 60 s (seen); marble race 34M | Marbles in team colours race down a track | new (`track`) |
| 12 | **Marble run ASMR** | Marble run 66M / 143M / 258M (physical toys) | Marbles roll down ramps, each hit makes a sound | new (`track`, shares code with 11) |
| 13 | **Escalating weight test** | "20,000 Cubes vs 1,000kg Ball" 23M, 34 s (seen, 3D) | Label 1kg → 10 → 100 → 1000kg; a tower of cubes collapses harder each stage | new (`tower`, 2D) |
| 14 | **0% vs 100% comparison** | "0% vs 100% Softness" 35M / 18M / 10M; CodeCrafted "Which softness is best?" 1.8M | Same object dropped at increasing % of one property | small (bounciness % on a ball drop) |
| 15 | **Count to a huge number** | "Fluid… from 0 to 1 Billion" 31M | Particles fill the screen while a counter climbs | new (`fill`) |
| 16 | **Domino chain 1 → 100** | "1 to 100 Dominoes" 146M; "Big Domino Effect" 326M | Dominoes get bigger each step and topple in a chain | new (`dominoes`) |
| 17 | **Multiplier gates** | ours (16); small clones "every bounce drops another ball" 1–3K views | Balls multiply through ×2 ×3 ×5 gates | have |
| 18 | **Orbit / gravity breaks** | "Sun gravity goes INSANE 💀" 16M; "What if 2 black holes collided?" 19M | Planets orbit a star; add mass until the system flies apart | new (`orbit`, easy) |
| 19 | **Pendulum wave** | "Count Down and RELAX with this Pendulum Wave" 17M | 15 pendulums drift in and out of sync | new (`pendulum`, easy) |
| 20 | **Hypnotic geometry loop** | Hypnotic spiral 51M; circle/metronome illusion 32M; "When Math Meets Art #04" 39M; neon hexagon layers 9M | Pure visual pattern, perfect loop, numbered series | new (`pattern`, easy; no physics) |
| 21 | **Ant / agent colony** | "How big can an ant colony be?" 78M | Many tiny agents grow a colony | new (`agents`, harder) |
| 22 | **Evolution timeline** | "Evolution of X" 43M / 35M / 22M | A thing changes stage by stage with year labels | small (text + stages) |
| 23 | **Perfect loop object** | "Satisfying Dice Roll and Drop Perfect Loop" 143M | An object falls and the clip loops invisibly | have (loops already) |
| 24 | **Soft-body / fluid blobs** | Soft body / fluid 10–83M (3D Blender) | Squishy objects in a tube | new, hard — skip until the rest are tested |
| 25 | **Reaction / face-cam** | Guess-the-song with webcam 19M | Streamer face above the game | not for us (no face-cam) |

Not feasible for our engine (3D / live action): crash tests (BeamNG 140M), "black hole in your classroom" (348M), real-life marble runs, Blender fluids.

## Built so far
- **`breaker`** (formats 7 and 8): `engine/physics/breaker.js`. 7 layers of rainbow tiles around a glowing core; each attempt is launched faster, breaks wider holes and
  pierces more layers; the label shows `SPEED x`, `ATTEMPT n`, `TILES LEFT`. Prototype: `specs/v1/17_breaker_core.json` (35 s, reaches the core on attempt 12). Params in
  the spec: `layers, segs, r0, dr, thick, speed0, speedGrow, maxSpeed, bounces, reach, pierceDiv, cy, coreR, banner`. The website has a topic ("Break the core") and sandbox sliders for it.
- Not built yet: everything else in the table marked small / new.

## Production plan: several videos per format
**Rule: a format is a mechanic, a video is one combination of dials.** We make **at least 3 videos per format** (fewer proves nothing), and more only when the
format beats the channel median. Never post the same format twice in a row.

**Dials that make a video different** (a variant must change at least two of these, never only the colour):
| Dial | Examples |
|---|---|
| Number / scale | layers 5 → 9, speed growth +18% → +30%, balls 10 → 300, "5 million rings" |
| Motion | static vs spinning layers (`spin`), gravity, bounce, extra ball |
| Shape / geometry | circle, hexagon, star, spiral, triangle (the 12 shapes in `ray.js`) |
| Goal / twist | reach the core, escape in 4 seconds, last ball alive, count to a target |
| Sound | melody (public-domain song list), key, tempo, drum style |
| Words | the hook line (rule or question), title, the label under the shape |

**Rough volume:** about 10 formats are ready or need only a small change (3–5 videos each = 30–50); about 11 need a new physics file (3 each = about 33); 4 are skipped.
That is 60–80 videos, about a month at 2 posts a day. YouTube may treat mass-produced, near-identical videos as repetitive content (affects monetisation — check
YouTube's current policy), so every variant must feel different, not just recoloured.

**Cost per video:** a new variant of a built format is about 10–15 minutes of work plus a 1–2 min render. A new physics type is the expensive part.

### Tracker (update after each batch)
| Format | Built? | Videos made | Scheduled / posted | Result after 7 days (views, swipe-away %, avg % viewed) |
|---|---|---|---|---|
| 7/8 Escalating attempts (`breaker`) | yes | 17, 18, 19, 20, 21(song), 22, 28, 31, 35, 41 (glass test) | 17-22 scheduled Oct 30-Nov 8; 28, 31, 35 made (week 1) | 2026-11-04: 17 = 1,260, 18 = 2,063 (avg viewed 59%), 19 = 1,230, 20 = 1,323: median about 1,290 vs channel 1,328: **WATCH** (even with the channel, not above it); 28 = 1,168 after 1 day |
| 3/4 Guess the song (numbered, difficulty) | yes | 05-07, 11, 12, 14, 15, 21, 26, 27, 29, 33, 38 | 05-15 live/scheduled | 2026-10-30, 4 ranked videos: median 1,269 views, avg viewed 56%: **WATCH** (all formats sit at 1,100-2,000 views; Instagram median score only 6) |
| 17 Multiplier gates | yes | 16, 23, 30, 36 | 16 live | 2026-11-04: 16 = 27 views, but **23 = 1,205 views at 3 days**: video 16 is an outlier, not the format. Judge after 23 is 7 days old (Nov 8); 30 and 36 stay held |
| 5 Growing ball | yes | 03, 24, 34, 43 (triangle test) | 03 live | 03: 1,672 views, avg viewed 54.7%; 24 = 695 in its first hours (2026-11-02; 1 ranked video: not enough data) |
| 6 Speeding ball | yes | 10, 25, 39 | 10 live | 10: 1,592 views, avg viewed 56.2% (1 ranked video: not enough data) |
| 1 / 2 Escape (extreme scale, clock) | small change | rings: 01, 08, 13, 32, 40; swarm: 02, 09, 37, 42 (1 ball to 200 test), 44 (split on touch), 45 (race: first ball out wins) | 01-13 live/scheduled | rings: median 1,406 views, **Instagram's best format** (median score 18; video 13 = 71 likes); swarm: 02 is the channel's best (1,992) |
| New: Paint the picture (`paint`) | yes | 52-56 | Nov 20-27 | 2026-12-03: 52 = 401, 53 = 1,232, 54 = 1,844 (flag), 55 = 1,222, 56 = 1,208, 62 = 1,424 (flag): median about 1,230 vs channel 1,285: **WATCH**; flags are the best part. 2026-12-10: flags 54/62/65/68 = 1,846 / 1,449 / 1,369 / 1,474: **CONTINUE**. 2026-12-23: 74 = 1,872, 76 = 1,376, 78 = 1,490, 84 = 1,230 (1 d); 11 ranked, median 1,376: **CONTINUE** |
| New: Teams / infection (`teams`) | yes | 57, 58 | Nov 21-22 | 2026-12-03: 57 = 1,356, 58 = 172, 63 = 1,136 (2 d): **WATCH**, below the channel median. 2026-12-10: 67 = 781, 70 = 1,109: **WATCH**. 2026-12-23: 81 (five teams) = 370; median of 6 = 995: **WATCH** |
| New: Split to dust (`split`) | yes | 59 | Nov 23 | 2026-11-26: 1,281 at 3 d (1 video) |
| New: Dominoes, Pendulum wave | yes | 60, 61, 64, 66, 69, 71 | Nov 28 - Dec 9 | 2026-12-03: 60 = 1,210, 61 = 1,439 (1 ranked video each: not enough data). 2026-12-10: dominoes 60/64/69 = 1,227 / 1,235 / 1,197: **WATCH**; pendulum 61/66 = 1,447 / 1,233: not enough data. 2026-12-23: dominoes 77 = 1,372, 83 = 580; pendulum 71 = 1,212, 75 = 1,256, 80 = 9: both **WATCH** |
| everything else in the catalog | no | – | – | – |

### Keep / drop rule and batch mix (set 2026-10-31)
- **Judge** a format only when 3 videos have each been live 7 days. **Drop** it if its median views are under half the channel median (about 680 on 2026-10-31) **and** its average % viewed is below the channel's. **Watch** it in between: change the hook or title before the next video. **Keep** it otherwise. One bad video is not a verdict (multiplier gates: video 16 has 23 views while its format has 3 more videos to come; 30 and 36 are held until video 23 reports on Nov 8).
- **Mix:** guess-the-song was a third of all videos (13 of 40) and its median (1,270) is below the channel's (1,365): cap it at about 1 video in 5; give escape/swarm and break-the-core more videos. The research behind "escape with multiplying balls" is the 2023-24 "Will the ball escape?" trend (some videos at tens of millions of views, most far less): a direction to test, not a promise.
- **Music:** a different backing track on every video and a new melody for every song video: see `MUSIC.md`.

### Steps to add a video to a built format
1. Copy a spec in `specs/v1/` (next number), change title, `hook`, `params`, `music`, `meta`, and set `"episode": N` (the series number; add ` | Loop Physics #N` to `meta.title`).
2. `python tools/qa.py v1/NN` → `python tools/seed_search.py v1/NN_name --target <sec> --write` → `python tools/render.py v1/NN_name`.
3. Look at frames of the mp4 (start, middle, end) before it goes anywhere.
4. `python tools/publish_prep.py v1` → set `plan_slot` / `ig_slot` in `config/status.v1.json` → `python tools/youtube_upload.py v1 NN` (one at a time, confirm first) →
   `python tools/yt_update_meta.py v1 NN` (records the YouTube id) → attach `exports/short/ig_v1_NN_*.mp4` to the `ig-videos` release (see `INSTAGRAM_SETUP.md`).
5. After it goes live: `python tools/yt_pin_comment.py v1 all` (pinned question + subscribe reason).
6. `python tools/make_schedule.py --origin`, commit, merge to `main`.

### Posting rhythm (proposal, set after the videos are reviewed)
Two posts a day (12:30 and 17:00 IST, as now) from Oct 30. Rotate formats so none repeats back to back, e.g.
breaker → song → multiplier → breaker (variant) → escape → song … Put the strongest hook on the 17:00 slot of the first days.

## Test plan (so we learn which format wins)
1. **Batch 1 (formats we already have, ~1 week):** 3 (guess the song, with numbered parts and a difficulty label), 5, 6, 17, 2 (small), 14 (small).
2. **Batch 2 (one new physics each, in order of cost):** 7 + 8 (`breaker`, the biggest evidence), 18 (`orbit`), 19 (`pendulum`), 20 (`pattern`), 9, 10, 13.
3. **For each format make 3 videos** with different shapes/colours/numbers (one video proves nothing). Keep length 25–35 s for the ball formats and ~60 s for "attempts".
4. **Measure after 48 h and 7 days** (YouTube Studio → Advanced mode): views, **swipe-away %**, **average % viewed**, engaged views. Instagram: reach, plays, saves.
5. **Decide:** a format gets 3 more videos if its median beats our channel median; drop it after 3 videos if it's below half. Record results in `PLAN.md`.
6. **Packaging per video:** one rule/question line on top (not a full title card), a visible moving number, an ending that's the biggest moment, a short reaction title with an emoji,
   and the SEO keywords in the description and hashtags.

### Design rules for every new video (set 2026-11-04)
1. **Frame one:** the ball is already moving; no title card. The hook is a question of 5 words or fewer in the top safe area (shown for 3 s).
2. **One number changes all the time** (balls alive, layers or tiles left, size %, speed, splits). It is the HUD line under the shape.
3. **A choice on screen where it fits:** race videos (45) ask "which ball escapes first?" in the hook; swarm/split/escape videos get the pick-a-side question in the pinned comment (`tools/yt_pin_comment.py`: FAST or SLOW, YES or NO, UNDER or OVER, a colour).
4. **Biggest moment last,** then the loop returns to frame one (`end: loop`).
5. **Titles:** one or two videos per batch with a title of about 30-35 characters before the series suffix, in question form, no keyword prefix (41, 42, 43, 45 follow this; 44 is "When two balls touch, they split").
6. **New rules, not new skins:** the engine's `swarm` physics now has `split` (a touch spawns a ball, video 44) and `race` (first ball through the gap wins, video 45). Still not built: gravity flip, spikes that freeze balls, colour-touch spawns, spiral.
