#!/usr/bin/env python3
"""YouTube OAuth loopback listener for Past The Limit (@PastTheLimit123).

Reads a Google 'installed app' client JSON, prints a consent URL, waits for
the loopback redirect, exchanges the code for a refresh token, verifies the
token acts as the pinned channel, and only then stores secrets in a 0600
local env file. Secrets are never printed. Status (no secrets) is written
to oauth_status.json next to this script.
"""
import json, os, secrets, sys, time, urllib.parse, urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
PINNED_CHANNEL_ID = "UCv4lITEbkA1TKXX2uVnTvtw"
PORT = int(os.environ.get("YT_OAUTH_PORT", "8917"))
REDIRECT_URI = f"http://127.0.0.1:{PORT}/"
SCOPES = ("https://www.googleapis.com/auth/youtube.upload "
          "https://www.googleapis.com/auth/youtube.readonly")
TIMEOUT_S = 45 * 60
STATUS = HERE / "oauth_status.json"
ENV_FILE = HERE / ".env.youtube"


def write_status(**kw):
    kw["updated_unix"] = int(time.time())
    tmp = STATUS.with_suffix(".tmp")
    tmp.write_text(json.dumps(kw, indent=2))
    tmp.replace(STATUS)


def main():
    client_path = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "client_secret.json"
    cfg = json.loads(client_path.read_text())
    c = cfg.get("installed") or cfg.get("web") or {}
    client_id, client_secret = c.get("client_id"), c.get("client_secret")
    if not client_id or not client_secret:
        write_status(state="error", error="client JSON missing id/secret")
        raise SystemExit("client JSON missing id/secret")
    state = secrets.token_urlsafe(24)
    consent_url = "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode({
        "client_id": client_id,
        "redirect_uri": REDIRECT_URI,
        "response_type": "code",
        "scope": SCOPES,
        "access_type": "offline",
        "prompt": "consent",
        "include_granted_scopes": "true",
        "state": state,
    })
    result = {}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_GET(self):
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            code = (q.get("code") or [None])[0]
            err = (q.get("error") or [None])[0]
            got_state = (q.get("state") or [None])[0]
            if err:
                result.update(state="error", error=f"google returned error: {err}")
                body = b"<h1>OAuth error</h1><p>Close this tab and tell Muse.</p>"
            elif not code or got_state != state:
                result.update(state="error", error="missing code or state mismatch")
                body = b"<h1>OAuth failed</h1><p>State mismatch. Close this tab and tell Muse.</p>"
            else:
                result.update(code=code)
                body = (b"<h1>Past The Limit connected</h1>"
                        b"<p>You can close this tab. Muse is verifying the channel.</p>")
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    server = HTTPServer(("127.0.0.1", PORT), Handler)
    server.timeout = 5
    write_status(state="waiting", consent_url=consent_url,
                 redirect_uri=REDIRECT_URI, pinned_channel_id=PINNED_CHANNEL_ID)
    print(consent_url, flush=True)
    deadline = time.time() + TIMEOUT_S
    while time.time() < deadline and not result:
        server.handle_request()
    server.server_close()
    if not result:
        write_status(state="error", error="timed out waiting for consent")
        raise SystemExit("timed out waiting for consent")
    if "code" not in result:
        write_status(**result)
        raise SystemExit(result.get("error", "oauth error"))

    # Exchange code -> tokens (secret stays in memory / env file only).
    data = urllib.parse.urlencode({
        "code": result["code"], "client_id": client_id,
        "client_secret": client_secret, "redirect_uri": REDIRECT_URI,
        "grant_type": "authorization_code",
    }).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request(
                "https://oauth2.googleapis.com/token", data=data), timeout=30) as r:
            tok = json.loads(r.read())
    except Exception as e:
        write_status(state="error", error=f"token exchange failed: {type(e).__name__}")
        raise SystemExit("token exchange failed")
    refresh = tok.get("refresh_token")
    access = tok.get("access_token")
    if not refresh or not access:
        write_status(state="error",
                     error="no refresh_token returned (revoke prior grant and retry with prompt=consent)")
        raise SystemExit("no refresh_token returned")

    # Verify acting channel before storing anything.
    req = urllib.request.Request(
        "https://www.googleapis.com/youtube/v3/channels?part=id,snippet&mine=true",
        headers={"Authorization": f"Bearer {access}"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            chans = json.loads(r.read()).get("items", [])
    except Exception as e:
        write_status(state="error", error=f"channel readback failed: {type(e).__name__}")
        raise SystemExit("channel readback failed")
    acting = chans[0]["id"] if chans else None
    title = chans[0]["snippet"]["title"] if chans else None
    if acting != PINNED_CHANNEL_ID:
        write_status(state="mismatch", acting_channel_id=acting, acting_title=title,
                     pinned_channel_id=PINNED_CHANNEL_ID,
                     error="token does not act as pinned channel; secrets NOT stored")
        raise SystemExit(f"channel mismatch: acting={acting} pinned={PINNED_CHANNEL_ID}")

    fd = os.open(ENV_FILE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        f.write(f"YT_CLIENT_ID={client_id}\n")
        f.write(f"YT_CLIENT_SECRET={client_secret}\n")
        f.write(f"YT_REFRESH_TOKEN={refresh}\n")
        f.write(f"YT_CHANNEL_ID={acting}\n")
    os.chmod(ENV_FILE, 0o600)
    write_status(state="done", acting_channel_id=acting, acting_title=title,
                 pinned_channel_id=PINNED_CHANNEL_ID, env_file=str(ENV_FILE),
                 scopes=SCOPES)
    print(f"DONE channel verified {acting} ({title}); env stored 0600 at {ENV_FILE}", flush=True)


if __name__ == "__main__":
    main()
