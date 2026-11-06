# Long videos (16:9) — compilations

Why: Shorts viewers rarely subscribe (about 0.4-0.7 new subscribers per 1,000 views, 2026-10-30). A 3-5 minute video gives them a reason to stay and adds long-form watch time. The loops already exist, so a compilation costs almost nothing.

## Tools
| Goal | Command |
|---|---|
| Join videos into one 16:9 video (the vertical loop sits on a blurred copy of itself) | `python tools/compile.py exports/best_of_N_wide.mp4 01 08 13 02 09 --wide` |
| Chapter list for the description | built from each video's length (see `exports/best_of_1_chapters.txt` as the example; first chapter at 0:00, every chapter at least 10 s) |
| Upload one long video, **unlisted** by default | `python tools/upload_long.py exports/best_of_1_wide.mp4 "Title" exports/best_of_1_description.txt [--public]` |
| Check the visibility afterwards | YouTube Studio -> Content (the upload tool's read-back could not confirm it on 2026-10-30; check by hand) |

## Compilation 1 (uploaded 2026-10-30, unlisted)
- Title: **9 Satisfying Ball Physics Loops (Compilation)** (chosen over "Ball Escape, Plinko and Guess the Song: Loop Physics Best Of #1": shorter, closer to what people search for).
- 4 min 38 s, 1920x1080, videos grouped by format: escape rings (01, 08, 13), swarm (02, 09), growing and speeding (03, 10), songs (05, 07).
- Link: https://youtu.be/W7VZOjzCN_0 . Waiting for the owner to watch it and make it public.
- Not done yet: intro title card, end card ("subscribe"), "Related video" links from the Shorts (needs it public first), the KINETIX long video is already unlisted (checked 2026-11-04). **Compilation 1 (`W7VZOjzCN_0`, "Satisfying Ball Physics Loops (Compilation)") is PUBLIC** (yt-dlp `availability: public`, 8 views on 2026-11-04), not unlisted as first assumed: the upload tool could not read the visibility back.

## Plan
1. One compilation per week from that week's new Shorts, grouped by format, never the same group twice in a row; title pattern `N Satisfying <what it is> (Compilation)`; chapters in the description.
2. After each compilation is public: add it as the "Related video" of its best Shorts.
3. Playlists per format and the compilation as channel trailer (plan in `CHANNEL_SEO.md`).
4. Not now: explainers ("how this simulation works") and live streams, much more work; decide after the first 3 compilations show whether this audience watches long videos (look at average view duration in Studio).

## Measure
Views, average view duration and subscribers gained on the compilation (Studio -> the video -> Analytics); note them in `ANALYTICS.md` section 6 and `PERFORMANCE.md` notes. Judge after 7 days.
