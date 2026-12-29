# Instagram Reels — one-time setup (only you can do this part)

The publishing tool is already built and tested against a pretend server (`python tools/test_instagram_mock.py`).
It needs two values from Meta: an **Instagram account id** and an **access token**. Meta's screens change often, so treat the
click-path below as a guide and check it against Meta's current docs (developers.facebook.com → Instagram Platform → Content Publishing).

## Why this path
Posting a video file straight from your computer (no public web link) is only supported when the app uses **Facebook Login**.
That means your Instagram account must be linked to a **Facebook Page**. (The newer "Instagram Login" path needs the video to be
hosted at a public URL instead.)

## Steps
1. **Instagram account** must be a *Business* or *Creator* (professional) account — Instagram → Settings → Account type.
2. **Link it to a Facebook Page** you manage (Instagram → Settings → Linked accounts / Page). Create a Page if you have none.
3. **Create a Meta developer app**: developers.facebook.com → My Apps → Create App. When it asks for a **use case**, tick
   **"Manage messaging & content on Instagram"** (publish posts, share stories, respond to comments…). Then, in the app dashboard under
   *Instagram → API setup*, choose **"API setup with Facebook login"** (the one that uses your Facebook Page). Do *not* use the
   "Instagram login" option for this tool — that one cannot upload a local file.
   If the dashboard only offers the Instagram-login option, stop and tell me: I would switch the tool to that path, which needs the
   videos hosted at a public web link.
4. **Permissions needed:** `instagram_basic`, `instagram_content_publish`, `pages_read_engagement`.
   While the app stays in *Development* mode these work for people with a role on the app (you), with no app review.
5. **Get a token:** Graph API Explorer → pick your app → *Get Page Access Token* with the three permissions → log in as yourself.
   Exchange it for a long-lived token (Meta documents `fb_exchange_token`); a Page token derived from a long-lived user token does not expire.
6. **Find your Instagram user id:** `GET /{page-id}?fields=instagram_business_account` in the Explorer → the `id` inside it.
7. Create **`config/instagram.json`** (it is gitignored — never commit it or paste the token in chat):
```json
{ "ig_user_id": "1784...", "access_token": "EAAG...", "api_version": "v26.0" }
```
8. Test: `python tools/instagram_publish.py check` → should print your Instagram username.

## Using it
| Command | What it does |
|---|---|
| `python tools/instagram_publish.py plan` | lists every video, its Instagram slot (`ig_slot` in `config/status.v1.json`) and whether it is posted |
| `python tools/instagram_publish.py post 08` | posts one video now |
| `python tools/instagram_publish.py due` | posts the next video whose slot has passed (max 1 per run) |

**Scheduling:** the API has no "post later" setting, so something must run `due` on a timer. We use **GitHub Actions** (see "Cloud posting"
below), which works with the PC off. The old Windows Task Scheduler timer (`CodeAndGravity-InstagramDue`) is **disabled** — never run both,
they post the same video twice (this happened once, on 2026-10-23, video 03). Each run posts at most one video, so a backlog can never flood the account.

## Limits worth knowing
- Videos are re-encoded to H.264 + AAC, 1080×1920, 30 fps before upload (`exports/short/ig_*.mp4`). All current videos are under 45 s.
- Meta's docs give a rate limit of ~100 API posts per 24 h (another page says 50); we post a few per day.
- A container that is not published within 24 h expires — the tool creates it only at publish time.
- Instagram captions show ~125 characters before "more": the title and first sentence come first.

## Cloud posting (GitHub Actions) — how it works now
`.github/workflows/instagram-due.yml` runs every 15 minutes (GitHub can start a run 5–30 min late). **The 15 minutes is only how often it
checks.** A video is posted once its own time (`ig_slot` in `config/status.v1.json`, India time) has passed — never before, and never more than
one per run. If a slot was missed (outage), the video goes out at the next check; a backlog drains one video per run.

Per run: `next` finds the due video → `gh release download` fetches `ig_v1_NN_*.mp4` from the **`ig-videos` release** → read-only credential check
(prints token length: should be **208**, user id **17**) → `due` posts → the new `ig_media_id` is committed back to `config/status.v1.json` on `main`.
A failed post now makes the run red.

One-time setup (done on 2026-10-23):
1. Repo secrets (Settings → Secrets and variables → Actions): `IG_USER_ID` and `IG_ACCESS_TOKEN` = the `access_token` from `config/instagram.json`
   (208 characters, starts `EAA`). **Not** `short_token` from `config/instagram_setup.json` (that is a short-lived login and contains the app secret).
2. Release tagged `ig-videos` with the `ig_v1_*.mp4` files attached as **binaries** (the dashed "Attach binaries" box — files pasted into the notes
   text box do NOT count). The repo is private, so the files are private.
3. The workflow lives on `main` (scheduled workflows only run from the default branch).

### Adding a new video to the Instagram queue
1. Render it, then run `python tools/publish_prep.py v1` (adds it to `config/status.v1.json`).
2. Create its Instagram file: `python tools/instagram_publish.py plan` does not do it; run
   `python -c "import sys; sys.path.insert(0,'tools'); import instagram_publish as ig; ig.prepare(ig.load()['NN'])"` → `exports/short/ig_v1_NN_*.mp4`.
3. Attach that file to the `ig-videos` release (Releases → Edit → dashed box → Update release).
4. Set `ig_slot` ("YYYY-MM-DD HH:MM", India time) for it in `config/status.v1.json`, commit, and merge to `main`.
`git pull` before editing the status file: the workflow commits to it after every post.

### Troubleshooting (read the failed run's steps)
| Symptom in the run | Cause / fix |
|---|---|
| `no assets to download` | file not attached as a release binary, wrong name, or release is a draft |
| `token length: 284` or error 190 "session invalid / user logged out" | wrong token in the secret — use the 208-character `access_token` |
| error 190 "Expected 1 '.'" | token cut off or has extra characters when pasted |
| green run but nothing posted | check "Which video is due?" — it prints the time and due file; empty = nothing due yet |
| Instagram media must be deleted | the API cannot delete posts; delete by hand in the app |

Local commands still work for checking: `check`, `plan`, `next`, `post NN` (posts now — use only if the cloud did not).

## Facebook Reels and Instagram insights: two extra permissions (not on the token yet)
The current Page token (never expires) has: `pages_show_list`, `business_management`, `instagram_basic`, `instagram_manage_comments`, `instagram_content_publish`, `pages_read_engagement`.
Two things need more permissions (checked 2026-10-26 with `debug_token`; no secrets involved):
| Goal | Permission to add | Then |
|---|---|---|
| Post/schedule Reels on the Facebook Page `Codeandgravity` (large Facebook audience in India; TikTok is not available in India so it is not used) | `pages_manage_posts` | `python tools/facebook_publish.py check` → `schedule` (Facebook schedules natively, no timer) |
| Read plays / reach / saves / shares / average watch time of Instagram Reels | `instagram_manage_insights` | `python tools/ig_snapshot.py` (and `instagram_publish.py stats`) records them automatically; `PERFORMANCE.md` gets the full Instagram table |
How: developers.facebook.com → Tools → Graph API Explorer → pick your app → *Get Page Access Token* → tick the two new permissions as well as the old ones → log in → copy the new token →
paste it into `config/instagram.json` (`access_token`) **and** update the GitHub secret `IG_ACCESS_TOKEN` (the credential check in the workflow prints its length: the old one was 208). The app is in Development mode,
so these work for you without app review. Tell me when it is done and I run `facebook_publish.py check`.

## Daily rule (2026-12-29)
One Reel per day at 17:00 IST (set `ig_slot` per video). Reels from a long-video week mention "Full video on YouTube: Code and Gravity (link in bio)" (`caption()` in `tools/instagram_publish.py` adds this when the description has a youtu.be link). The robot posts one video per 15-minute run, so never leave several overdue slots: they would post one after another within the hour. Every file named in an `ig_slot` must be in the `ig-videos` release before its time.
