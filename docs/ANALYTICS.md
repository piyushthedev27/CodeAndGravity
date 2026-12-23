# Analytics snapshot and growth plan — 2026-10-26

How it was measured: the public channel page; YouTube Studio read-only through the saved login (`python tools/yt_analytics.py`); the Instagram API
(`python tools/instagram_publish.py stats`). YouTube numbers are the last 28 days (27 Sep – 24 Oct) plus the Studio content list on 26 Oct. **Re-run both tools
every week and add a new snapshot row below** (template at the end).
Not measurable here: YouTube *viewed vs swiped away* and traffic sources (Studio → Analytics → Advanced mode, read by hand); Instagram plays/reach (the app
lacks the `instagram_manage_insights` permission — read them in the Instagram app → Professional dashboard).

## 1. YouTube — the numbers
| | |
|---|---|
| Subscribers | **27** (+7 in 28 days) |
| Views, last 28 days | **9,449**; about **6,000 in the last 48 hours** |
| Watch time, last 28 days | 27.1 hours |
| Videos on the channel | 47 public: 9 new Loop Physics Shorts (from Oct 22), 36 older Shorts (March 2026), 2 long videos |
| Subscribers per 1,000 views | **0.74** (0.07%) |

**The 9 new Shorts** (views on 26 Oct; average viewed % from Studio)
| Video | Views | Avg viewed |
|---|---|---|
| 02 Multiplier: every escape spawns 2 balls | 1,924 | 69% |
| 03 Growing ball | 1,620 | 55% |
| 10 Speeding ball | 1,475 | 56% |
| 08 1 ball vs 8 rings | 1,402 | 59% |
| 01 Ball vs 5 rings | 1,377 | 70% |
| 09 Escape ×3 | 1,334 | 61% |
| 06 Guess the classical song | 1,206 | 57% |
| 07 Easy guess the song | 897 | – |
| 04 Plinko bell curve (a few hours old) | 206 | 53% |

Average of the first eight: about **1,400 views each in 1–4 days**. The older March Shorts have 105–1,100 views each (median about 700) after seven months.

**Audience (28 days)**
- **99.5% new viewers; 99.9% of watch time from people who are not subscribed.** Everything comes from the Shorts feed.
- **Devices:** mobile 77%, **TV 10%**, tablet 8%, computer 4%.
- **Countries:** India 26.7%, Indonesia 8.8%, United States 4.4%, Vietnam 3.8%, Philippines 3.4%, the rest spread widely.
- **Age:** 25–34 31%, 35–44 27%, 18–24 16%, 13–17 12%, 45–54 11%. **Gender:** male 68%, female 32%.
- "When your viewers are on YouTube": not enough data yet.

## 2. Instagram — the numbers
- **4 followers**, 9 Reels posted. Likes per Reel: 18 (video 08), 6, 6, 5, 3, 3, 2, 1, 0 — **no comments at all**. Plays and reach are not readable through the API (permission).
- Instagram is effectively a cold start: the only growth path is reach to people who don't follow yet.

## 3. What the numbers say
1. **Reach and retention work.** A 27-subscriber channel is getting ~1,400 views per Short, and viewers watch 55–70% of each video. The Shorts feed is pushing the videos.
2. **Subscribers do not follow views.** 0.07% of viewers subscribe. Sources disagree on a "normal" rate (about 0.05% to 0.5% for standalone Shorts), so ours is at the low end. To reach
   1,000 subscribers at today's rate we would need about 1.3 million views; at 0.5% about 200,000. Raising the conversion matters more than raising views.
3. **Engagement is almost zero:** 0–3 comments per Short on YouTube, 0 on Instagram. The algorithms reward comments, sends and shares.
4. **Early format signal (weak):** multiplier, growing and speeding balls lead; guess-the-song is lowest so far (but it also had the least time live). Wait for 7-day numbers before dropping anything.
5. **The audience is Asia-heavy** (India + Indonesia + Vietnam + Philippines ≈ 43%), men 25–44, on phones, and 10% on TV. Our times (12:30 and 17:00 IST = 14:00 and 18:30 in Indonesia) already fit.
   Only 4% is in the US.
6. **The channel page is mixed.** A new visitor sees 36 older Shorts with generic titles ("Watch this minimal physics simulation") and two unrelated long videos
   (a phone-physics demo and a three-simulation video). That weakens the reason to subscribe.

## 4. What to do (research-backed, in priority order)
Sources are marketing blogs, so treat the numbers as directional: [PostEverywhere](https://posteverywhere.ai/blog/youtube-shorts-strategy),
[Fluxnote](https://fluxnote.io/guides/youtube-shorts-to-subscribers-strategy-2026), [Miraflow](https://miraflow.ai/blog/first-1000-subscribers-youtube-shorts-2026),
[Metricool](https://metricool.com/instagram-reels-guide/), [eClincher](https://www.eclincher.com/articles/how-the-instagram-algorithm-works-in-2026).

**More subscribers (YouTube)**
| # | Action | Why | Effort |
|---|---|---|---|
| 1 | **Pin a comment on every Short** with a question and a reason to subscribe ("New physics loop every day — which format next?") | a second touchpoint; starts comments | 2 min per video by hand (or scripted) |
| 2 | **Make the videos a named, numbered series** ("Loop Physics #12", "Part 3") and show it in the label under the shape | sources say series convert 2–3x better than standalone Shorts; gives a reason to subscribe | engine label + titles |
| 3 | **A one-line on-screen call to action near the payoff**: "New loop every day — follow" | many viewers watch muted, and our videos have no voice | small theme change, new videos only |
| 4 | **Tidy the channel page:** channel trailer, the 4–5 playlists (plan in `CHANNEL_SEO.md`), feature the best Loop Physics Shorts; decide what to do with the 36 March Shorts and 2 long videos | visitors from Shorts land on the channel page; today it looks unfocused | 30 min by hand |
| 5 | **One 3–5 min compilation** of the best loops, then use YouTube's *Related video* link on Shorts | the most common advice for moving Shorts viewers to subscribers | one render + upload |
| 6 | Keep the **branding watermark / subscribe button** on (Studio → Customization → Branding) | a free reminder on every video | 2 min |

**More views**
| # | Action | Why |
|---|---|---|
| 1 | Keep posting 2 a day at 12:30 and 17:00 IST; optionally add 20:00 IST later | fits India / Indonesia evenings; consistency |
| 2 | Build the new formats in `FORMATS.md`, 3 videos each, compare at 7 days | formats clearly differ (multiplier > song so far) |
| 3 | Use the "rule line + moving number + big ending" packaging (formats 7/8) | the 10M+ videos we studied all have it |
| 4 | Read **Viewed vs swiped away** in Studio after a week; a Short with a high swipe-away rate needs a stronger first second | the first 2–3 seconds decide distribution |

**Instagram (4 followers)**
| # | Action | Why |
|---|---|---|
| 1 | Add the **`instagram_manage_insights`** permission to the token (Graph API Explorer) so plays and reach become readable | today we can't see views |
| 2 | Prompt **sends/shares** in the caption or on screen ("send this to a friend who loves physics") | sends per reach is reported as the strongest signal for reaching non-followers |
| 3 | Use **3–5 relevant hashtags and a keyword-rich first line** (we use about 10); one study found posts with hashtags got fewer views | keywords help Instagram search more than tag piles |
| 4 | Link the accounts: YouTube link is in the bio; add the website `codeandgravity.me` | cross-traffic |
| 5 | Treat Instagram as secondary until reach data exists; the views are on YouTube | focus |

## 5. Decisions (answered 2026-10-26)
1. **Old videos on the channel page** — recommendation: do **not delete** anything; keep the 36 March Shorts public but stop featuring them (put them in one "Early experiments"
   playlist and feature Loop Physics first); keep "3 Mind-Blowing Physics Simulations"; make the unrelated "KINETIX" long video **unlisted** if it is not meant for this channel.
   Checked 2026-11-04 with yt-dlp: the KINETIX long video (`Wol3kNen8As`, 21 views) is already **unlisted**; "3 Mind-Blowing Physics Simulations" (`KI63V8hySUY`) is public and stays. The 36 March Shorts go into the "Early Experiments" playlist (`tools/yt_playlists.py`).
2. **Pinned comments — approved and done** for the 9 videos that were live (01-04, 06-10), each verified by reloading the page. The tool is `tools/yt_pin_comment.py`:
   `python tools/yt_pin_comment.py v1 all` pins every published video that is not pinned yet (it skips scheduled ones until 30 min after their time, and never posts twice).
   **Run it again after videos 05 and 11-16 go live.**
3. **Series naming "Loop Physics #N" — approved**, new videos only: a spec gets `"episode": N` (shows "LOOP PHYSICS #N" under the shape) and its YouTube title ends with `| Loop Physics #N`.
   Videos 17, 18, 19 carry it; 01-16 are unchanged.

## 6. Weekly tracking (add a row each week)
| Date | Subscribers | Views (28 d) | Views (last 48 h) | Avg viewed % (top video) | IG followers | Best video | Notes |
|---|---|---|---|---|---|---|---|
| 2026-10-26 | 27 | 9,449 | ~6,000 | 69% | 4 | 02 multiplier (1,924) | first snapshot |
| 2026-10-30 | 31 | 18,100 | 5,578 | 68.9% (video 02) | 6 | 02 multiplier (1,992) | 2nd snapshot; video 16 outlier (22 views); IG likes strongest on escape rings (13: 71) |
| 2026-10-31 | 34 | 21,016 | 5,103 | 68.9% (video 02) | 7 | 02 multiplier (1,993) | older videos gain ~1 view/day (all views in first 2-3 days); new-design break-the-core videos 17/18 reached 1,170/1,425 in one day; swarm/songs/rings all within noise; video 16 still 23 |
| 2026-11-02 | 38 | 29,505 | 5,260 | 68.9% (video 02) | 7 | 02 multiplier (1,994); 18 break the core (1,896 in 3 d) | every video lands at 1,000-2,000 views in 2-3 days (19-23 new: 989-1,311 in 1-2 d); video 23 (multiplier) got 989 in a day, so 16 is an outlier; week-1 experiments start Nov 3 |
| 2026-11-04 | 41 | 32,320 | 5,741 | 68.9% (video 02) | 9 | 18 break the core (2,063 in 5 d) | week-1 first day: 28 = 1,168, 32 = 1,180 (17/18/19 had 1,170/1,425/1,173): no change yet; 23 = 1,205 at 3 d; Instagram posting stuck since Nov 3 (28, 32, 37 overdue) |
| 2026-11-17 | ? (+30 in 28 d) | 49,600 | ? | ? | 10 | 18 break the core (2,079) | no breakout: 41-44 at 1,105-1,488 views after 8-10 d; IG posting stalled (22, 41-45 not posted) |
| 2026-11-26 | ? (+24 in 28 d) | 44,800 | ? | ? | 12 | 18 break the core (2,097) | new formats: flag 54 = 1,493 and infection 57 = 1,354 early, heart 52 = 399, red vs blue 58 = 171; old videos nearly frozen; IG queue cleared; queue ends Nov 27 |
| 2026-11-30 | not read | not read | not read | not read | 12 | – | YouTube blocked by Google's 'Verify it's you'; IG likes 397 -> 420, followers flat |
| 2026-12-03 | 59 (+20 in 28 d) | 34,600 | not read | not read | 12 | 18 break the core (2,100) | 84.1 watch hours; fewer videos in the window (28 vs 35); new videos 1,050-1,450; IG Reels 94-791 public views; 64 late on IG |
| 2026-12-10 | 59 (+10 in 28 d) | 30,200 | not read | not read | 11 | 18 break the core (2,102) | 64.7 watch hours; total views +8,812 in a week; flags best of recent (1,370-1,850); IG Reels 52-871 public views; IG posting 5-24 h late |
| 2026-12-23 | not read (+10 in 28 d) | 33,100 | not read | not read | 12 | 18 break the core (2,103) | 68.4 watch hours; total views +13,445 in 13 days; flags best (74 = 1,872); new batch uneven: 79 = 90, 80 = 9, 81 = 370; IG silent since 12-15 (dates 78-92 not pushed) |
