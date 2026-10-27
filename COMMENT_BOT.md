# YouTube comment bot

Reads new comments on all videos through the **official YouTube Data API** (no browser) and replies to the safe ones. It runs in GitHub Actions
(`.github/workflows/yt-comments.yml`, four times a day) or on your PC (`python tools/yt_comment_bot.py`). **It ships switched off and in "dry run" mode: it cannot post until you finish the setup below.**

## What it does
| Comment | Reply |
|---|---|
| A correct guess on a guess-the-song video ("it's Für Elise") | "Yes, that is it! It is Fur Elise. Well done!" (matching ignores accents, case and typos) |
| A short wrong guess on a song video | a friendly nudge, no spoiler, pointing to `codeandgravity.me/guess-the-song` |
| A short compliment ("love it", "so satisfying", emojis) | a thank-you |
| An idea or request ("make one with 1000 balls") | thanks, and the idea is saved in `config/comment_state.json` → `ideas` (feed it into a batch file) |
| A short Hindi comment | a short Hindi thank-you |
| **Questions** ("how do you make this?"), long or unclear comments | **no reply** — listed under "Needs a human" in the job summary |
| Links, spam, abuse, the channel's own comments, threads that already have a reply | ignored |
Replies are picked from several templates by comment id, so the same wording does not repeat in a row; at most 8 replies per run, with a 20–60 s pause between posts.
Reply rules are tested without any network: `python tools/test_comment_bot.py`.

## One-time setup (about 15 minutes; only you can do it)
1. **Google Cloud project:** console.cloud.google.com → create a project (e.g. `codeandgravity-bot`).
2. **Enable the API:** APIs & Services → Library → **YouTube Data API v3** → Enable.
3. **Consent screen:** APIs & Services → OAuth consent screen → External → app name, your email → add the scope `.../auth/youtube.force-ssl` → add **your Google account as a test user**.
   Then click **Publish app** (status "In production"). An app left in "Testing" gets refresh tokens that expire after about 7 days (check Google's current OAuth docs); a published unverified
   app for your own channel works without Google's review, with an "unverified app" warning screen you click through.
4. **Credentials:** Credentials → Create credentials → OAuth client ID → **Desktop app** → download the JSON → save it as `config/client_secret.json` (it is gitignored).
5. **Log in once on your PC:** `pip install google-auth-oauthlib` then `python tools/yt_auth.py config/client_secret.json`. The browser opens: sign in with the account that owns the channel (pick the
   brand account if asked) and allow "Manage your YouTube account". It writes `config/youtube_oauth.json` and prints only value lengths.
6. **GitHub secrets** (repo → Settings → Secrets and variables → Actions → Secrets): `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN` — copy each value from `config/youtube_oauth.json`. Never paste them into a chat.
7. **GitHub variables** (same page, Variables tab): `YT_BOT_ENABLED` = `true` (turns the schedule on) and `YT_BOT_MODE` = `dry`.
8. **Try it:** Actions → "YouTube comments" → Run workflow, mode `dry`. Open the run → Summary: it lists every reply it *would* send and the comments that need a human. Read a few runs.
9. **Go live:** change `YT_BOT_MODE` to `post` (or run the workflow once with mode `post`).
To stop it: set `YT_BOT_ENABLED` to `false` (or delete the variable).

## Safety and limits
- **Quota:** listing comments costs 1 unit, each reply 50 units; the default allowance is 10,000 units a day (about 200 replies), far above what 8 replies × 4 runs needs. ([Google's quota table](https://developers.google.com/youtube/v3/determine_quota_cost))
- **Spam risk:** YouTube has no published rule I could find about owner auto-replies, but identical repeated replies look like spam. That is why the bot varies wording, caps the daily volume,
  never replies with links to other sites, and leaves questions to you. Read the dry runs before switching to `post`, and delete any reply you do not like in Studio.
- **Costs:** each run is about one Actions minute (about 120 minutes a month at four runs a day; your plan includes more). The job is skipped, and costs nothing, while `YT_BOT_ENABLED` is not `true`.
- **Never answers twice:** answered comment ids are stored in `config/comment_state.json` (the workflow commits it after each run). If that push ever fails the run turns red: fix it before the next run.
- **Hearts:** the API cannot "heart" a comment; do that in Studio → Comments.
- **Browser tools vs this:** `yt_pin_comment.py` and `yt_translate.py` drive Studio in a browser, which YouTube's terms generally do not allow outside the official API (I found no explicit ruling for owner-side Studio use). This bot uses only the official API.
