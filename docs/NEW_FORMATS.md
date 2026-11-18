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
Not built yet. Nothing here has been posted or scheduled.
