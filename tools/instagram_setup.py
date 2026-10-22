"""One-time helper: turns the short-lived token from Graph API Explorer into a long-lived Page token + your Instagram user id,
and writes config/instagram.json for tools/instagram_publish.py.
  1) fill config/instagram_setup.json  {"app_id": "...", "app_secret": "...", "short_token": "..."}   (gitignored; never paste these in chat)
  2) python tools/instagram_setup.py            (add  --page "Page name"  if you manage several Pages)
Steps it performs (Meta docs): fb_exchange_token -> long-lived user token; GET /me/accounts -> Page tokens (don't expire when derived from a
long-lived user token); GET /{page}?fields=instagram_business_account -> Instagram user id."""
import argparse, json, os, sys
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parent.parent
GRAPH = os.environ.get("IG_GRAPH_BASE", "https://graph.facebook.com")
ap = argparse.ArgumentParser(); ap.add_argument("--page"); a = ap.parse_args()
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

def get(path, **params):
    r = requests.get(f"{GRAPH}/{path}", params=params, timeout=60); b = r.json()
    if r.status_code >= 400 or "error" in b:
        raise SystemExit(f"Meta said no ({path.split('/')[0]}): {b.get('error', {}).get('message', b)}")
    return b

setup = json.loads((ROOT / "config" / "instagram_setup.json").read_text(encoding="utf-8"))
for k in ("app_id", "app_secret", "short_token"):
    if not setup.get(k) or setup[k].startswith("PASTE"): raise SystemExit(f"Fill in '{k}' in config/instagram_setup.json first.")
ver = setup.get("api_version", "v26.0")

long_user = get(f"{ver}/oauth/access_token", grant_type="fb_exchange_token", client_id=setup["app_id"],
                client_secret=setup["app_secret"], fb_exchange_token=setup["short_token"])["access_token"]
pages = get(f"{ver}/me/accounts", access_token=long_user, fields="id,name,access_token").get("data", [])
if not pages: raise SystemExit("No Facebook Pages found for this login. Did you tick your Page when the Facebook dialog asked?")
found = []
for p in pages:
    ig = get(f"{ver}/{p['id']}", access_token=p["access_token"], fields="instagram_business_account{id,username}").get("instagram_business_account")
    print(f"Page '{p['name']}': " + (f"Instagram @{ig['username']} (id {ig['id']})" if ig else "no Instagram account linked"))
    if ig and (not a.page or a.page.lower() == p["name"].lower()): found.append((p, ig))
if not found: raise SystemExit("No Page with a linked Instagram Business/Creator account (or --page name did not match).")
if len(found) > 1: raise SystemExit("Several Pages have Instagram accounts: re-run with --page \"exact Page name\".")
p, ig = found[0]
(ROOT / "config" / "instagram.json").write_text(json.dumps({"ig_user_id": ig["id"], "access_token": p["access_token"], "api_version": ver, "page_name": p["name"],
                                                           "instagram_username": ig["username"]}, indent=2), encoding="utf-8")
print(f"\nSaved config/instagram.json for @{ig['username']}. Next: python tools/instagram_publish.py check")
