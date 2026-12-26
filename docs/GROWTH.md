# Growth plan: YouTube search + feed, Instagram Reels

Written 2026-10-31 from the channel's own numbers (`PERFORMANCE.md`) and web research (practitioner guides and Know Your Meme, not official platform rules: treat each claim as a hypothesis and test it).

## 1. What the numbers say
- All 14 ranked videos got 1,100-2,000 YouTube views, almost all in the first 2-3 days; an older video gains about 1 view a day. The channel lives on new uploads, so **the first days of each video decide everything**.
- Instagram: video 13 (escape, 6 rings, posted 2026-10-29 12:30 IST) got about 13K views and 78 likes on 6-7 followers, about 9x its YouTube views (1,463). Everything else on Instagram is single-digit likes. Instagram showed one plain escape-rings Reel to strangers; the same format is the first thing to repeat there.
- Subscribers: 34 (2026-10-31), about 0.4-0.7 per 1,000 views.
- The website works: `https://www.codeandgravity.me` returns 200 and `www` is an alias of Vercel's DNS (checked 2026-10-31). A first check wrongly reported a broken domain because this PC's network adds a search suffix (`dhkinnovations.com`) to short lookups: always check with a trailing dot (`nslookup www.codeandgravity.me.`).

## 2. YouTube: what decides reach (research)
| Lever | What the sources agree on | What we do |
|---|---|---|
| Retention and the first seconds (the Shorts feed) | One case study: 96% of a Short's traffic from the Shorts feed, about 1% from search. Viewed-vs-swiped and watch % decide whether a Short keeps being shown. | New design: hook text for 3 s, progress bar, loop ends where it began. Watch the first-day views of 27-40 vs 17-18. Fix a weak hook before making more of a format. |
| Title | Main keyword first; about 40 characters show in the feed. | `<keyword>: <hook> <emoji> | Loop Physics #N` (already). |
| Description | Keyword in the first sentence; 3-5 hashtags; hashtags are a minor signal. | Done (rule in `CHANNEL_SEO.md`). |
| Search terms | Target long-tail phrases a Short can win (not broad words). | "ball escape simulation", "guess the song bouncing ball", "galton board / plinko simulation", "ball gets bigger every bounce", "satisfying ball physics". One search-first video per 5 (title = the phrase), checked in Studio -> Analytics -> Traffic source: YouTube search. |
| Captions / subtitles | Indexed for search (one source; unverified numbers). | Our videos have on-screen text but no caption track: **test** uploading an SRT of the hook and counter text on 3 new videos. |
| Channel page | Description, links, playlists, featured sections, trailer give a visitor a reason to subscribe. | See section 4. |
| Cadence | Consistent daily posting; originality (YouTube asked for original, not re-uploaded, Shorts: single source). | 2 a day while there is stock; every video is original code output. |
| Engagement | First-hour comments and replies, pinned question. | `/youtube-comments`, `tools/yt_pin_comment.py`. |
| Long video | Compilations move Shorts viewers to subscribers and add watch time. | `docs/archive/LONGFORM.md`. |

## 3. Instagram: what decides reach (research)
- Ranking signals named most often: **watch time, likes, sends (shares by message)**; sends count most for reach to non-followers, likes for existing followers. Average watch time, likes per reach and sends per reach are the three numbers to track (Instagram -> Professional dashboard -> Insights; our token cannot read them until it has `instagram_manage_insights`).
- Hashtags: reported as not improving reach; at most 5. Captions: keywords in the first line, the first ~125 characters show.
- Changes made 2026-10-31 (future posts only, `tools/instagram_publish.py`): 5 hashtags instead of 8-10, and a caption line that asks for a send ("Send this to someone who would watch it twice.") plus the follow prompt.
- Content: lead with escape rings and swarm (what Instagram already rewarded); keep posting at 12:30 and 17:00 IST; the same video as on YouTube is fine (Reels are not re-uploads of someone else's).
- Profile (manual, the API cannot edit it): bio with keywords and one clear promise, link to YouTube (website once the domain works), a pinned Reel = video 13. Text is in `assets/instagram_profile_text.md`.
- Test: for 7 days compare Reels with the new caption against the older ones (likes and, once available, sends).

## 4. Channel settings (YouTube Studio)
| Item | State 2026-10-31 |
|---|---|
| Banner, picture, handle, name | set |
| Description | set (keywords first); text kept in `assets/youtube_channel_description.txt`, applied with `tools/yt_channel_description.py`: says "every day", with the website and Instagram lines |
| Links (Studio -> Customization -> Profile -> Links) | set: Instagram, Facebook, Website (the website link works) |
| Keywords (Settings -> Channel -> Basic info) | list in `CHANNEL_SEO.md`: check it is entered |
| Playlists | plan in `CHANNEL_SEO.md` (5 by format) |
| Home tab: trailer + featured sections | done 2026-11-06 (see section 9) |
| Default upload settings | to do: category, tags, "not made for kids" so uploads need fewer clicks |

## 5. Website
`https://www.codeandgravity.me` is live on Vercel and linked from the YouTube description and the channel Links. On 2026-10-31 the live pages named `localhost:3000` as their address and showed 26 videos; fixed in the code (see `docs/archive/WEBSITE_PLAN.md`, update 2026-10-31), takes effect after the next push. Optional check later: the bare `codeandgravity.me` (without www) should redirect to `www`; it did not answer from the PC on 2026-10-31, which may only be a local network hiccup.

## 6. Experiments (one change at a time, read after 7 days with `/youtube-analytics` and `/instagram-analytics`)
| Date | Change | Measure |
|---|---|---|
| 2026-10-31 | Hashtags `#satisfying #simulation #shorts` + format tag + `#viral` on videos 27-40 | first-day views of 27-40 vs 17-18 |
| 2026-10-31 | Instagram captions: 5 hashtags + send prompt | likes and sends per Reel vs earlier Reels |
| 2026-10-31 | Backing track different on every video (`MUSIC.md`) | average % viewed |
| 2026-10-31 | Fewer songs, more escape/swarm | median views per format |
| to start | SRT captions on 3 videos | search traffic share |
| to start | One search-first title per 5 videos | Studio -> Traffic source: YouTube search |

## 7. The weekly routine
Run by hand or by the growth agent (`.claude/agents/growth-agent.md`): internet check, `/youtube-analytics` and `/instagram-analytics` snapshots, update the notes in `PERFORMANCE.md`, read the experiments table above, propose the next batch from the results (rules in `FORMATS.md`), report to the owner in plain words. Nothing is posted or deleted publicly without the owner's yes, except the reversible channel settings listed in section 4.

## 8. Niche research with the viral finder (2026-11-04)
Tool: `.claude/skills/yt-viral` (from github.com/Jakeschincariol/youtube-agent-skill, MIT; only this skill installed). Data: the last 30 Shorts of 8 channels in our genre, public listings read with `yt-dlp` (not installed in the project), saved in `config/niche_swipe_2026-11-04.json` (view counts of 1K+ are rounded by YouTube's listing). Each video is ranked by its multiple over **its own channel's median**.
| Channel | Median views of 30 Shorts | Best Short |
|---|---|---|
| CodeCraftedPhysics | 304,000 | 19,000,000 ("How did the 4th ball even miss it?") |
| visualizing magic | 241,000 | 4,000,000 ("will the polygon escape?") |
| satisfying.ba11s (the 2023 origin of the genre) | 62,500 | 164,000 |
| Yeetus | 20,500 | 3,100,000 ("When the triangle turns red, a new triangle spawns.") |
| Satisfying 2D Sims | 15,000 | 110,000 |
| Dreamers Horizon (multiplying balls, like our swarm) | 14,000 | 58,000 |
| BBounce / Bounce Botics (small) | 565 / 191 | 1,400 / 5,600 |
What the outliers (4x or more over the channel median: 26 of 240 Shorts) have in common:
- **Hits are rare and huge, medians are modest.** Even CodeCraftedPhysics has a 19M video next to a 304K median. A channel is not "consistent 1,400 views" for ever: a few videos carry it. We have about 40 videos and no outlier on YouTube yet, so more distinct attempts matter more than polishing one format.
- **One clear, strange mechanic per video**, each phrased as a question about what happens next: "Can it break the whole spiral?" (11M), "Can they break all the glass?" (6.7M), "will the polygon escape?" (4M), "When the triangle turns red, a new triangle spawns." (3.1M), "gravity flips every bounce", "it grows when it hits the border". These are our break-the-core, escape, swarm and growing ideas, so the formats are right; the difference is **novelty of the object and the rule** (glass, spiral, triangles, graphs), not the number of rings.
- **Short titles.** The median hit title is about 32 characters (so is the median of the rest), ours are about 60-70 with a series suffix. 12 of 26 hits (46%) contain a question mark against 26% of the others: a weak signal. Test: one or two videos per batch with a title under 40 characters in the question form, no keyword prefix.
- Caveats: these channels are older and bigger than ours, so their feed audience differs; the multiple shows what beat the channel's own normal, not why. "Question" is a label of the wording of the title only.
- Test list: (1) a break-everything variant with a new object (spiral, glass panes, bricks) as a title question; (2) a spawn-on-event variant (new ball every time one touches a colour); (3) one growing-on-border-hit. Same engine, new rule or object; decide after 7 days against the 1,400 baseline.
- **Made 2026-11-04 (`batches/done/week2.json`, rendered, not scheduled or uploaded):** 41 "Can it break all 12 glass layers?" (break the core, 12 thin icy layers), 42 "Can 1 ball turn into 200?" (swarm, 3 balls per escape), 43 "It grows every time it hits the wall" (growing ball in a triangle). All titles show about 33-36 characters before the series suffix. Not possible with the current engine: a spiral, real glass panes, spawning on touching a colour (would need new physics). Read after 7 days against the 1,400-view baseline; if none beats it, the novelty has to come from new engine rules, not new skins.

## 8b. New-mechanic research and build (2026-11-17)
**Why:** the 2026-11-17 analytics show no breakout: 29-35 ranked videos, median about 1,330 views, nothing above 2,100 after 18-23 days, and the four newest (41-44) landed at 1,105-1,488. Same-style videos do not move the number, so the next test is a different rule, not another ring count.
**What the niche data says (`config/niche_swipe_2026-11-04.json`, 288 Shorts, ranked by multiple of the channel's own median):** the top outliers are one-rule videos where the object changes on contact: "When the triangle turns red, a new triangle spawns" (Yeetus, 151x its median, 3.1M), "Can it break the whole spiral?" (CodeCraftedPhysics, 11M), "Gravity gets flipped each time the ball bounces" (29x on a tiny channel), "when the ball collides with border it grows larger" (22x), "Particle Color Transition", "Hourglass", "Growing Ball Tree". The biggest CodeCraftedPhysics hits promise a payoff ("What was that ending?!", "The ending is worth the wait", "How did the 4th ball even miss it?"): a curiosity gap on the end of the video, not on the setup.
**Web search (2026-11-17):** little hard data. The genre ("Will the ball escape?") dates from 2023 and mechanics keep being recycled. YouTube documents one signal: "viewed vs swiped away" (the share who watch instead of swiping); third-party blogs add retention/rewatch but give conflicting thresholds (swiped-away under 25%, viewed 50-70%), none official. Conclusion: test, and read our own "viewed vs swiped away" per video.
**Built (engine `ray.js`, off by default, old videos render identically: video 34 and 25 6-second renders had the same md5 before and after):** `flip:true` (gravity flips up/down on every wall hit, `gravity`, `vmax`) and `multi:true` (every wall hit spawns a ball, `maxBalls`). Videos: **50 "Gravity flips on every bounce"** (hexagon, 45 flips, 30 s) and **51 "Every wall hit adds a ball"** (pentagon, 80 balls, 16 s). Decision rule: if 50 or 51 beats about 2,500 views in 3 days or shows a clearly better viewed-vs-swiped-away than the 1,300 band, make 3 more of that rule (other shapes); if both land at about 1,300, stop the new-rule test and try the "ending twist" idea. Not built yet: spiral breaker, colour-change-spawns-new-shape, payoff-at-the-end edits.

## 9. Checklist from the 2026-11-04 plan (status)
| Item | Who | Status |
|---|---|---|
| New-rule videos: split on touch (44), race (45), glass (41), swarm 1 to 200 (42), growing triangle (43) | me | rendered locally, not scheduled; 44 and 45 needed new engine modes (`split`, `race` in `engine/physics/swarm.js`, off by default; existing swarm videos checked identical) |
| First-second / one-number / loop rules | me | written in `FORMATS.md` ("Design rules") |
| Pinned comment = a real pick-a-side question | me | `tools/yt_pin_comment.py` updated for all formats incl. race and split; run it only after each video is live |
| Instagram: unblock the queue | you | attach the 7 `ig_v1_*` files (27, 28, 31, 32, 34, 37, 40) to the `ig-videos` release, then run the workflow |
| Instagram: lead with escape rings, ask for a send | me | send prompt is in the caption since 2026-10-31; ordering: put escape (32, 40) and race (45) first when scheduling |
| Playlists (6) | me | done 2026-11-06 with `tools/yt_playlists.py`, checked in Studio and on the public pages: Ball Escape Challenges 8, Guess the Song 9, Break the Core 7, Growing & Speeding 5, Plinko/Galton/Multiplier 3, Early Experiments 36 (the March Shorts). New videos are added by re-running the tool (`--dry` first) |
| Channel trailer, Popular Shorts section, one section per playlist | me | done 2026-11-06 with `tools/yt_home_tab.py`, checked on the public channel page: the Home tab was switched OFF before (nobody saw any sections); now trailer = video 02, a "Most Watched Loop Physics" playlist (top 8 by views, `yt_playlists.py --only popular`) and a "Loop Physics by format" section with the 5 format playlists. Removed: the old long videos, all 65 Shorts and all-playlists sections and "For You". Early Experiments and KINETIX are not on the Home tab. Undo: Studio -> Customization -> Home tab |
| Unlist the KINETIX long video; one "early experiments" playlist for the March Shorts | me | KINETIX was already unlisted (checked 2026-11-04); playlists created with `tools/yt_playlists.py` (see its log) |
| Compilation 1 public + "Related video" link on the best Shorts | you say yes | waiting until you have watched it |
| Reply to every comment in the first hour | you + me | `/youtube-comments` drafts, you approve; 8 drafts are waiting |
| Read "viewed vs swiped away" 48 h after each video | you | Studio -> the video -> Analytics -> Engagement (Advanced mode); send a screenshot and I record it |

## 9. Relaunch research (2026-12-26)
Full tip table, checklist and calendar: `RELAUNCH_2027-01-01.md`. New experiments (read 3 and 7 days after each upload): (a) 13-20 s videos with question titles under 35 characters vs the old 25-45 s (93-97, from 1 Jan); (b) a different sound arrangement per video (`MUSIC.md`) vs one band for all, measured by "Stayed to watch" and comments; (c) a pinned question comment on every video, measured by comments per 1,000 views; (d) retitle 79, 81, 83 for search (needs the owner's yes). Unverified: all numbers come from creator-tool blogs, not YouTube.
