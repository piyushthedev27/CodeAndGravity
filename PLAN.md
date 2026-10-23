# Plan — Loop Physics (series v1)

## Done
- **Engine**: one runtime, music generator, theme `loop`, physics `rings` / `swarm` / `plinko` / `ray`; videos are JSON specs.
- **Tooling**: QA (`tools/qa.py`), seed search for story timing, deterministic offline render to mp4 with music, SEO metadata,
  YouTube upload + metadata editing, Instagram Reels publishing (official API).
- **Content**: 10 videos, all scheduled on YouTube (Oct 22 → Oct 26, 2026); video 01 posted on Instagram.
- **Channel**: SEO titles and descriptions on all 10 videos, keyword line added to the channel description, Instagram profile + bio.
- **Cleanup (2026-10-22)**: old v1–v5 retired and archived; the series formerly called "v6" is now **v1**.

## Next (in this order)
1. **Instagram schedule**: run `tools/instagram_publish.py due` on a Windows Task Scheduler timer (every 15 min) for videos 02–10.
2. **Playlists** on YouTube (plan in `CHANNEL_SEO.md`) and the multi-link bio on Instagram.
3. **Read the numbers after a week**: YouTube Studio → Analytics → Reach → Search terms; Instagram Insights. Re-pick titles and posting hours from real data.
4. **More videos**: new formats from `specs/v1/` copies (other melodies, shapes, ring counts). Idea → spec by hand for now.
5. **Optional later**: AI step that turns an idea into a spec (needs an API key); YouTube Data API uploader to replace browser automation
   (needs a Google Cloud OAuth client; unverified projects may be forced to private uploads, so test with one video first).

## Rules the engine keeps
Seeded randomness · fixed 60 Hz timestep · notes snapped to key and beat · payoff in the first 2/3 of the video · loop-friendly ending ·
safe areas for Shorts/Reels UI (title in the top 330 px, stats above the bottom 300 px).
