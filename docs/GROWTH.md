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
| Long video | Compilations move Shorts viewers to subscribers and add watch time. | `LONGFORM.md`. |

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
| Home tab: trailer + featured sections | to do: best video as trailer for new visitors, "Popular Shorts" and one section per playlist |
| Default upload settings | to do: category, tags, "not made for kids" so uploads need fewer clicks |

## 5. Website
`https://www.codeandgravity.me` is live on Vercel and linked from the YouTube description and the channel Links. On 2026-10-31 the live pages named `localhost:3000` as their address and showed 26 videos; fixed in the code (see `WEBSITE_PLAN.md`, update 2026-10-31), takes effect after the next push. Optional check later: the bare `codeandgravity.me` (without www) should redirect to `www`; it did not answer from the PC on 2026-10-31, which may only be a local network hiccup.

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
