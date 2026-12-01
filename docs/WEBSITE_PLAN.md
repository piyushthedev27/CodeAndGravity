# CodeAndGravity website — plan

Goal: a site that (1) ranks on Google for what the videos are about, (2) gets quoted by AI answers (AEO), (3) lets people **play** the
simulations, and (4) sends people back to YouTube / Instagram. Stack: Next.js (App Router) + Tailwind + shadcn/ui + Framer Motion.

## Status (updated 2026-10-23)
Phases 1–5 are **built** in `web/` (Next.js 16, Tailwind 4, shadcn base-nova, motion). Deployed on Vercel from the repo, Root Directory `web`
(with "include source files outside the Root Directory" on). Domain `codeandgravity.me` (Vercel redirects it to `www`; set
`NEXT_PUBLIC_SITE_URL=https://www.codeandgravity.me` so canonicals/sitemap match). Phase 6 (read real data after ~4 weeks) is pending.

| Built | Where |
|---|---|
| Home with live simulation | `web/app/page.tsx`, `web/components/hero.tsx` |
| `/videos`, `/videos/[slug]` (answer, how it works, FAQ, JSON-LD) | generated from `specs/v1/*.json` by `web/lib/videos.ts`, text in `web/lib/content.ts` |
| `/topics/[topic]` (5 hubs, incl. Multiplier balls) | `web/lib/videos.ts` (`TOPICS`) |
| `/play` sandbox (sliders, seed, share link) | `web/components/play-client.tsx`; engine reads `?seed=` and `?params=` |
| `/guess-the-song` quiz | `web/components/quiz-client.tsx` |
| `/learn` (5 explainers) + `/about` | `web/lib/learn.ts` |
| sitemap, robots, `llms.txt`, favicon (from `assets/profile_instagram.png`) | `web/app/` |
How the site gets the engine: `npm run dev` / `build` first runs `web/scripts/sync-engine.mjs`, which copies `engine/`, `specs/` and `embed.html` into
`web/public/sim/` (gitignored). Adding a spec adds a page automatically. YouTube ids come from `config/status.v1.json` at build time.
Run locally: `cd web && npm run dev`. Search Console token: `NEXT_PUBLIC_GSC_TOKEN`.

### Update 2026-10-31 (local, not yet deployed)
- Bug found on the live site: canonical, sitemap, robots, JSON-LD and share image all said `http://localhost:3000` (`NEXT_PUBLIC_SITE_URL` was not set on Vercel). `web/lib/site.ts` now defaults to `https://www.codeandgravity.me` in production builds.
- The live site was stuck at 26 videos. `getVideos()` now lists only videos that are uploaded **and** whose YouTube time has passed (IST, compared with the build time `BUILD_TIME` set in `next.config.ts`). A scheduled video appears on the next deploy after its time; Cache Components forbids `revalidate`, so a daily Vercel deploy hook is the follow-up.
- Home hero: one-line explanation, buttons Subscribe (`?sub_confirmation=1`) / Play it yourself / Instagram; header Subscribe pill; footer line. Video pages: Watch, "Change it yourself" (`/play?spec=`), Subscribe.
- Icons: the only icon the pages link to is `web/app/icon.svg` (bold rings + ball, sharp at any size). `web/public/favicon.ico` stays only for old crawlers that request `/favicon.ico`; `web/app/apple-icon.png` is the iPhone icon (iOS needs a PNG).
- To do by the owner: Search Console (add the sitemap, verification token in `NEXT_PUBLIC_GSC_TOKEN`), UTM tags on the YouTube/Instagram links to the site. Later: Vercel Analytics, hand-written video copy, a "beat the ball" prompt on `/play`.

### Update 2026-12-01: page types and search (built and checked locally)
- **Bug fixed:** newer formats (paint, teams, split, dominoes) were treated as guess-the-song, so the live quiz showed "undefined". Every physics type now has its own page text (`web/lib/content.ts`) and topic (`TOPICS` in `web/lib/videos.ts`, now 10).
- **Adding a new physics type:** add it to `KIND` and a topic in `web/lib/videos.ts` and a `case` in `content.ts`. A live video with an unknown type stops the build on purpose.
- **Clicks:** video lists are poster grids (vertical YouTube thumbnail); the YouTube video sits at the top of each video page, the live simulation lower down; "Watch next" on every video page; topic list on the home page. Flag/picture posters are blurred.
- **Search:** unique titles and descriptions, per-video share image, `VideoObject` with full date, video entries and `lastmod` in the sitemap, large-preview robots settings.
- **No spoilers:** picture pages are `/videos/mystery-flag-<n>` / `mystery-picture-<n>` (old addresses redirect, `web/next.config.ts`); answers appear only under "Show the answer".
- **Daily rebuild:** `.github/workflows/instagram-due.yml` calls a Vercel deploy hook after the daily post. It does nothing until the owner adds the repo secret `VERCEL_DEPLOY_HOOK`.
- Next.js updated 16.4.2 -> 16.4.6 (security fixes). **Open:** `play-client.tsx` has one older lint warning (`set-state-in-effect`). Search Console still to be set up.

## 1. Why this is worth doing (and what it will not do)
- It will **not** bring views fast. New sites need weeks to months to rank. YouTube/Instagram stay the main growth engine.
- It **is** an asset you own: search traffic, email/subscribe list later, and a place no algorithm can hide.
- The unfair advantage: the engine already runs in a browser. Almost no ball-physics channel has a playable site. Playable pages
  earn links and long visit times, which text-only sites cannot.
- Biggest risk: thin pages. Ten near-identical "video + title" pages will not rank. Every page needs real content (see §4).

## 2. Site map
| URL | What it is | Search target |
|---|---|---|
| `/` | Hero = a live simulation, 3 featured videos, "play now" | brand, "satisfying ball physics" |
| `/play` | Sandbox: pick a simulation, change rings / speed / gravity / seed, watch it | "ball escape simulation online" |
| `/guess-the-song` | Quiz game: hear the bounces, type or pick the song, score + share | "guess the song bouncing ball" |
| `/videos` | All videos, filter by topic | — |
| `/videos/[slug]` | One page per video: player, how it was made, the answer, FAQ, related | long-tail per video |
| `/topics/ball-escape`, `/plinko`, `/guess-the-song`, `/growing-balls` | Hub page per topic (matches the 4 YouTube playlists) | head terms |
| `/learn/[slug]` | Short explainers: "Why plinko makes a bell curve", "How a bouncing ball plays a melody", "How we make deterministic physics" | questions people ask (AEO) |
| `/about` | Who makes it, how the code works, contact | trust (E-E-A-T) |

## 3. How it works (technical)
- **One source of truth:** `specs/v1/*.json` already holds title, description, tags, melody, params. A build script reads them and
  generates `/videos/[slug]` pages. Add a spec -> a page appears. No CMS.
- **Playable simulations, lazy route:** the engine uses `window.Engine` and `player.html?spec=`. Step 1 is an `<iframe src="/engine/player.html?spec=...">`
  inside a client component: zero engine refactor. Step 2 (only if needed) wraps the engine as an ES module for custom controls.
  The sim is already deterministic, so a shared link like `/play?spec=v1/01&seed=14` always shows the same run.
- **Performance rules (Core Web Vitals are a ranking signal):** the sim loads only when scrolled into view (IntersectionObserver);
  max one running sim per screen; poster image first; YouTube via click-to-load facade, never autoplay embeds.
- **Rendering:** static generation (SSG) for every page; only the play area is a client component. Host on Vercel or Cloudflare Pages (free tier is enough).
- **Controls (shadcn, re-themed):** Slider (speed / gravity), Tabs (simulation type), Toggle (sound), Dialog (share), Sonner (toast). Nothing else.
- **Sound:** browsers block audio until a click, so every sim starts with a "Tap to play" state. The existing synth runs unchanged.

## 4. SEO + AEO checklist
**SEO**
- One primary keyword per page, in title, H1, first sentence, URL. Same pattern as `CHANNEL_SEO.md`.
- `generateMetadata` per page, canonical URLs, `sitemap.xml`, `robots.txt`, auto-generated Open Graph image (title on the navy theme).
- Internal links: video page -> topic hub -> related videos. Each video page links to its YouTube video; YouTube descriptions link back.
- Submit to Google Search Console + Bing Webmaster on day one. Check "Search queries" weekly; feed winners into the next video titles.

**AEO (being quoted by Google AI Overviews, ChatGPT, Perplexity)**
- Answer first: every page opens with a 1–2 sentence direct answer, then detail. Example for plinko: "Plinko balls form a bell curve because each peg is a 50/50 left-or-right choice; many choices add up to a normal distribution."
- Visible FAQ section (3–5 real questions) with matching `FAQPage` JSON-LD.
- JSON-LD: `WebSite`, `Organization`, `VideoObject` (video pages), `BreadcrumbList`, `FAQPage`, `Game`/`SoftwareApplication` (play pages).
- Plain, crawlable text (not only canvas). The "answer" to each guess-the-song video lives in HTML text.
- `llms.txt` summarising the site. No proof it moves rankings yet, but it costs nothing.
- Cite sources on explainers (statistics, music theory) and name the author. Trust signals matter to both Google and AI answers.

## 5. Design direction (so it does not look AI-generated)
What gives the "AI site" look: purple-blue gradients, glassmorphism cards, centered hero with two buttons, emoji icons, default shadcn
grey, identical rounded cards in a 3-column grid, floating blobs. Avoid all of it.

**Concept: "the simulation is the page."** The brand already has a strong look: deep navy, neon ring colours (`#7CFFCB #4CC9F0 #B388FF #FF6BCB #FFD166`),
bold condensed hook titles, counters like `RING 3 / 5 · 12 BOUNCES`.
- **Hero:** a full-bleed live simulation behind the headline. Ring gaps and the ball react to the cursor. No stock imagery.
- **Type:** one heavy display face for headlines (condensed, uppercase, like the videos) + one mono face for numbers/labels.
  Pick distinctive fonts (not Inter/Poppins). Numbers always set in mono, like a lab readout.
- **Layout:** asymmetric, editorial. Big numerals for stats, thin rules, off-grid captions. Cards only where content needs a container.
- **Section dividers:** thin ring arcs with a gap (the logo shape), used sparingly.
- **Colour:** navy surface, one accent per topic page (ball escape = mint, plinko = blue, songs = pink, growing = gold). Tune shadcn tokens to this; never ship default shadcn grey.
- **Motion (Framer Motion, restrained):** scroll-linked ring that rotates as you scroll; counters that tick up; page transitions under 250 ms.
  Respect `prefers-reduced-motion`. No bouncing buttons, no parallax everywhere.
- **Accessibility:** contrast ≥ 4.5:1, keyboard-operable controls, captions/transcripts for audio games, pause button on every sim.
- **Mobile first:** most visitors come from Shorts links on phones. Test at 390 px wide first.

## 6. Build phases
| Phase | Deliverable | Done when |
|---|---|---|
| 1 | Next.js app in `web/`, theme tokens, fonts, layout, home page with one live sim (iframe) | home loads < 2.5 s LCP on mobile |
| 2 | Spec-driven `/videos/[slug]` + `/videos` + topic hubs; JSON-LD, sitemap, OG images | Rich Results Test passes on a video page |
| 3 | `/play` sandbox with sliders and shareable seed links | link with a seed reproduces the same run |
| 4 | `/guess-the-song` game (new `guess` mode: audio plays, user picks 1 of 4, reveal + share) | playable end to end on phone |
| 5 | 3–5 `/learn` explainers, `/about`, Search Console, link from YouTube + Instagram bios | indexed in Google |
| 6 | After 4 weeks: read Search Console + YouTube data, rewrite weak pages | decisions made from real queries |

## 7. Decisions and open items
1. **Domain** — decided: `codeandgravity.me` (DNS in Cloudflare: CNAME `@` → the value Vercel shows, proxy off; `www` CNAME too).
2. **Author** on About / articles — currently the brand "Code and Gravity". Change in `web/lib/learn.ts` + `web/app/about` if a personal name is wanted.
3. **Monetisation later?** Undecided — ads/sponsors change page design, so decide before phase 6.
4. Still to do: add the site to Google Search Console + submit `/sitemap.xml`; put the link in the YouTube description and Instagram links;
   per-video social-share images (only a generic one exists); hand-written copy for video pages (the FAQs are templated per video type).
