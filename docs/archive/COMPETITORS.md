# Competitor study (2026-11-30)

Public YouTube pages only: up to 48 recent Shorts per channel. Outliers ranked across 994 videos from 23 channels (`/yt-viral`). Views are YouTube's rounded public counts. These are patterns seen, not proof of why a video worked.

## Small channels like ours

| Channel | Subscribers | Median views | Best | Length of top six | What repeats |
|---|---|---|---|---|---|
| @codeandgravity (us) | 57 | 1,200 | 2,100 | 20-34 s | "Can one ball...?", counter at the bottom |
| @SimLeagueHQ | 1.19K | 36,000 | 81,000 | 10-11 s | 16-country elimination series, title names two countries |
| @InfiniteShortsukuyomi | 2.9K | 16,500 | 139,000 | 11-13 s | "Every X grows... does it fill?", big live number, parts |
| @neon.bouncelab | 1.51K | 13,000 | 182,000 | mostly about 70 s | "1,000,000 vs 100 vs 1: who reaches the bottom first?" |
| @Splitworks_fun | 1.4K | 45,500 | 398,000 | 24-49 s | one machine look, title asks the viewer to guess or vote |
| @BouncyPhysics | 13.5K | 132,000 | 1.6M | 33-35 s | "Pick your colour/country. Who lasts?", "HALF GONE" marker, new background colour each time |

## Biggest outliers (times the channel's own median)

| Multiple | Views | Channel | Title |
|---|---|---|---|
| 208x | 499K | @LullLoops | Will Any Glass Survive the Chaos Saw? |
| 96x | 30M | @CodeCraftedPhysics | When it finally reached the center |
| 65x | 11M | @FuncFlow (2024) | The polygons lose a side every bounce |
| 64x | 20M | @CodeCraftedPhysics | How did the 4th ball even miss it? |
| 63x | 6.3M | @MathBallsLeague | Can Golden Ratio Deal 1T Damage in 60+ Seconds ? |

## Instagram: @mathcarlooo (883 followers, 16 posts; six newest read)

| Posted | Title | Views | Likes | Length |
|---|---|---|---|---|
| Oct 30 | The perfect chain reaction (mirrors, "moving: N", loops) | 1,584,484 | 39,932 | 21 s |
| Oct 20 | Can a shape with finite area have an infinite edge? | 997,540 | 30,676 | 24 s |
| Nov 11 | Will every ball score? (0 to many, "score: N") | 984,942 | 9,797 | 30 s |
| Oct 22 | Will they all come back to me? (V mirror, 1 to 144+) | 464,624 | 6,984 | 32 s |
| Oct 27 | Will they ever line up again? (pendulum wave) | 8,930 | 261 | 27 s |
| Oct 24 | How to construct an ellipse | 1,883 | 32 | 25 s |

Also seen: @p1xel.p1xie `Df755BAp9Qm` (one ball breaking about 1,000 rings, countdown in the centre, copyrighted song): 4,298,256 views, 245,079 likes, 44 s.

Order: every ball scores, V mirror, chain reaction. Own design, own background per video, public-domain sound only.

2026-12-01: two samples built for the owner to watch, not uploaded or scheduled: `specs/lab/basket.json (deleted 2026-12-26)` (`engine/physics/basket.js`, 20 launch pads, 147 shots, 21 s) and `specs/lab/focus.json` (`engine/physics/focus.js`, parabola mirror instead of a V, 127 balls, 19 s). Render: `python tools/render.py lab/basket`. To publish one, copy its spec to `specs/v1/` with a number and `meta`, like other batch items.

2026-12-01 sound: the owner found the music unpleasant. Both samples now use `"soft": true` in `spec.music` (hits at most about 4 per second, notes follow the chord, no crash noise, less echo; code in `engine/music.js` and `engine/runtime.js`). Old-sound copies are in `exports/lab_*_oldsound.mp4`. The owner approved it the same day: it is now the default for all new videos, with an instrument matched to each video type (see `docs/MUSIC.md`). Both samples were then scheduled as videos 72 (Dec 10) and 73 (Dec 11), specs in `specs/v1/`.

## Proposed test (not yet agreed)

Country domino race, 6 lanes, top text "WHICH FLAG FINISHES FIRST? Pick your country", about 15 s, mid-race marker, title names two finalists. Three videos from 12 Dec (10 and 11 Dec are taken by 72 and 73). Needs a new multi-lane mode in `engine/physics/`. Keep the no ball-in-outline rule.
