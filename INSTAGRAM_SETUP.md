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

**Scheduling:** the API has no "post later" setting, so `due` must run on a timer. On Windows, create a Task Scheduler task that runs
`python tools\instagram_publish.py due` every 15 minutes (your computer must be on). Each run posts at most one video, so a backlog can never flood your account.

## Limits worth knowing
- Videos are re-encoded to H.264 + AAC, 1080×1920, 30 fps before upload (`exports/ig_*.mp4`). All current videos are under 45 s.
- Meta's docs give a rate limit of ~100 API posts per 24 h (another page says 50); we post a few per day.
- A container that is not published within 24 h expires — the tool creates it only at publish time.
- Instagram captions show ~125 characters before "more": the title and first sentence come first.
