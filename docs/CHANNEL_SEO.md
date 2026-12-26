# CodeAndGravity — YouTube SEO pack

What the research says (practitioner guides, not official YouTube rules): the **title** carries the most search weight, so put the main
keyword first; repeat it in the **first sentence of the description** (that's the search snippet); use **3–5 hashtags**; engagement and
retention matter more than any tag. No public keyword-volume data exists for these terms, so the list below is built from what the
ball-physics Shorts niche actually uses (satisfying, ball physics, ball escape, plinko, guess the song, asmr).

## Channel description (source: `assets/youtube_channel_description.txt`; max 1000 characters)
```
Satisfying ball physics simulations: guess the flag, colour battles, domino chain reactions, pendulum waves, ball escape challenges, plinko and guess-the-song bouncing ball games.

Every video is a real simulation written in code. Nothing is animated by hand: gravity, bounces and collisions are calculated 60 times a second. Which colour wins? Can you guess the flag? Watch to the end.

▶ Watch and play them free: https://www.codeandgravity.me
📸 Instagram: https://www.instagram.com/codeandgravity

New Shorts every day. Subscribe so you don't miss the next one.

#satisfying #simulation #ballphysics
```
Published and read back on 2026-12-01 (old text in `logs/channel_description_before_2026-12-01.txt`). The first sentence is the search snippet; it only names formats the channel really has. Links set in Studio: Instagram, Facebook, website.

## Channel banner
`assets/youtube_banner.png` — 2048 x 1152 px, 0.4 MB (YouTube wants at least 2048 x 1152 and at most 6 MB). Upload: Studio → Customization → Branding → Banner image.
Made by `python tools/make_banner.py` (same look as the videos); it also writes `assets/youtube_banner_safe_area.png`, a check image: the red box is the area every
device shows (1235 x 338, all text is inside it), the yellow band is what desktop shows (423 px tall). Profile picture: `assets/profile_instagram.png`.

## Channel keywords (Studio → Settings → Channel → Basic info → Keywords; saved 2026-12-01, the field was empty before)
```
codeandgravity, satisfying, oddly satisfying, ball physics, physics simulation, bouncing ball, guess the flag, guess the song, color battle, dominoes, chain reaction, pendulum wave, ball escape, plinko, galton board, satisfying videos, math visualization
```

## Playlists (group by search topic; Shorts in a playlist also get found through playlist search)
_2026-12-01: added "Guess the Flag & Picture", "Colour Battle Simulations", "Dominoes & Chain Reaction Simulations" and "Pendulum Waves & Satisfying Maths" (grouping by physics in `tools/yt_playlists.py`). Run it after each upload batch with `--only` and the format groups._
_Created 2026-11-06 with `tools/yt_playlists.py` (six playlists, titles in the script; plinko and multiplier merged into one, "Break the Core" and "Early Experiments" added). The table below is the original plan._
| Playlist title | Description (first line = keyword) | Videos |
|---|---|---|
| Ball Escape Challenges (Satisfying Physics) | Satisfying ball escape simulations: can the ball break out of the rings? | 01, 08, 13, 02, 09 |
| Guess the Song: Bouncing Ball Music Games | Guess the song from a bouncing ball: every bounce plays one note. | 05, 06, 07, 11, 12, 14, 15 |
| Plinko & Galton Board Simulations | Plinko and Galton board physics simulations that build a bell curve. | 04 |
| Multiplier Ball Games | Ball multiplier simulations: balls fall through gates that multiply them. | 16 |
| Growing & Speeding Ball Physics | Bouncing ball physics where the ball grows bigger or faster every bounce. | 03, 10 |

## Per-video pattern used (applied to all 16 videos; 11–16 are not on YouTube yet)
`<Main keyword>: <hook> <one emoji>` → description opens with the same keyword phrase, then a call to action, then 5 hashtags.
New-format videos (11+) also show a question hook on screen for the first 3 s and a progress bar. Song videos ask "Comment your answer!".
Pin one comment per video (a question such as "Which song is this?") to start the comments.

## Website + links
The site `codeandgravity.me` mirrors these topics (`/topics/...`) and playlists. Put the website link in the channel description / About links, and
the YouTube + Instagram links are already in the site header. The site also hosts the Guess-the-song quiz and a playable sandbox.

## What to watch in YouTube Studio after a week
Analytics → Reach → **Traffic source: YouTube search** and **Search terms** — shows the real queries people used. Move the best
phrases into titles of the next videos; replace the ones that never show up.
Also read **Viewed vs. Swiped away** and **Engaged views** (Advanced mode): they decide whether a Short keeps getting shown. Note: since 2025-03-31 a loop replay
counts as a view, so the old "engaged views" number is the one that matches the old definition.

## Hashtags
**From 2026-12-01 (new videos): 3 on YouTube** (`#satisfying` + one format tag + `#shorts` in the spec's `meta.hashtags`), Instagram stays at 5 (built by `tools/instagram_publish.py`). The older rule below applies to videos already made.

### Older rule (set 2026-10-31, videos 27+)
- Research: viral "will the ball escape" Shorts mostly carry #shorts #satisfying #simulation #viral (plus #asmr #oddlysatisfying #melody); hashtags are only a minor ranking signal, the first 3 show above the title, more than 15 makes YouTube ignore all of them.
- Rule: 5 per video in the spec's `meta.hashtags` -> `#satisfying #simulation #shorts` + one format tag (#ballescape for escape/swarm, #asmr for break-the-core, #oddlysatisfying for growing/speeding, #guessthesong for songs, #plinko for plinko/multiplier) + `#viral`. Test: compare first-day views of 27-40 with 17-18 in `PERFORMANCE.md`.

## Title and description rules from 1 Jan 2027 (set 2026-12-26)
Title: question or promise first, keyword once, number instead of adjective, under 40 characters before the emoji, no "Loop Physics #N" in the first 40 characters, never reused. Description: line 1 keyword sentence, line 2 the "why", line 3 "Comment your pick", then 3 hashtags, then website/series; a different text on every video. Details and checklist: `RELAUNCH_2027-01-01.md` section 3.
