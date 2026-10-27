"""One-time YouTube login for the comment bot (official OAuth, runs on your PC, opens your browser).
   pip install google-auth-oauthlib
   python tools/yt_auth.py config/client_secret.json
Needs the OAuth client file downloaded from Google Cloud (Desktop app) — see COMMENT_BOT.md. Sign in with the Google account that owns the YouTube channel and allow
'Manage your YouTube account' (needed to post replies). It writes config/youtube_oauth.json (gitignored) with client_id, client_secret and refresh_token and prints only
their lengths. Copy the three values into GitHub secrets YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN; never paste them anywhere else."""
import json, sys
from pathlib import Path
from google_auth_oauthlib.flow import InstalledAppFlow

ROOT = Path(__file__).resolve().parent.parent
src = sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "config" / "client_secret.json")
flow = InstalledAppFlow.from_client_secrets_file(src, scopes=["https://www.googleapis.com/auth/youtube.force-ssl"])
creds = flow.run_local_server(port=8765, access_type="offline", prompt="consent")      # prompt=consent makes Google return a refresh token every time
if not creds.refresh_token: raise SystemExit("No refresh token returned: remove the app from https://myaccount.google.com/permissions and run again.")
out = ROOT / "config" / "youtube_oauth.json"
out.write_text(json.dumps({"client_id": creds.client_id, "client_secret": creds.client_secret, "refresh_token": creds.refresh_token}, indent=2), encoding="utf-8")
print(f"saved {out}  (client_id {len(creds.client_id)} chars, client_secret {len(creds.client_secret)}, refresh_token {len(creds.refresh_token)})")
print("Next: copy the three values into GitHub secrets YT_CLIENT_ID / YT_CLIENT_SECRET / YT_REFRESH_TOKEN (Settings -> Secrets and variables -> Actions).")
