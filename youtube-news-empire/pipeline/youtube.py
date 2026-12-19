"""Upload to YouTube as a scheduled (private until publishAt) video, with thumbnail and captions.

Needs: client_secret.json (OAuth "Desktop app" client from Google Cloud, YouTube Data API v3 enabled).
The first run opens a browser to sign in; the token is saved in token.json.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SECRET, TOKEN = ROOT / "client_secret.json", ROOT / "token.json"
SCOPES = ["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube.force-ssl"]


def ready():
    return SECRET.exists()


def service():
    try:
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
    except ImportError:
        raise SystemExit("Missing packages. Run: pip install -r requirements.txt")
    if not SECRET.exists():
        raise SystemExit("client_secret.json not found. See 09_autopilot.md → 'Connect YouTube'.")
    creds = Credentials.from_authorized_user_file(str(TOKEN), SCOPES) if TOKEN.exists() else None
    if creds and creds.expired and creds.refresh_token:
        try:
            creds.refresh(Request())
        except Exception:
            creds = None
    if not creds or not creds.valid:
        flow = InstalledAppFlow.from_client_secrets_file(str(SECRET), SCOPES)
        creds = flow.run_local_server(port=0)
        TOKEN.write_text(creds.to_json(), encoding="utf-8")
    return build("youtube", "v3", credentials=creds, cache_discovery=False)


def _clip_tags(tags):
    out, total = [], 0
    for t in tags:
        t = t.replace("<", "").replace(">", "").replace(",", " ").strip()
        if t and total + len(t) + 2 <= 480:
            out.append(t); total += len(t) + 2
    return out


def upload(yt, video, title, description, tags, publish_at, category="25", kids=False,
           thumb=None, srt=None, log=print):
    from googleapiclient.errors import HttpError
    from googleapiclient.http import MediaFileUpload
    body = {
        "snippet": {"title": title.replace("<", "").replace(">", "")[:100], "description": description.replace("<", "‹").replace(">", "›")[:4900],
                    "tags": _clip_tags(tags), "categoryId": category, "defaultLanguage": "en",
                    "defaultAudioLanguage": "en"},
        "status": {"privacyStatus": "private", "publishAt": publish_at, "selfDeclaredMadeForKids": kids,
                   "containsSyntheticMedia": False},
    }
    req = yt.videos().insert(part="snippet,status", body=body,
                             media_body=MediaFileUpload(str(video), chunksize=8 * 1024 * 1024, resumable=True))
    resp = None
    while resp is None:
        status, resp = req.next_chunk()
        if status:
            print(f"\r  uploading {Path(video).name}: {int(status.progress() * 100)}%", end="", flush=True)
    print()
    vid = resp["id"]
    log(f"  ✓ uploaded https://youtu.be/{vid} (private, publishes {publish_at})")
    if thumb and Path(thumb).exists():
        try:
            yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(str(thumb))).execute()
            log("  ✓ thumbnail set")
        except HttpError as e:
            log(f"  ! thumbnail not set ({e.status_code}): custom thumbnails need a phone-verified channel")
    if srt and Path(srt).exists():
        try:
            yt.captions().insert(part="snippet", body={"snippet": {"videoId": vid, "language": "en", "name": "English"}},
                                 media_body=MediaFileUpload(str(srt), mimetype="application/octet-stream")).execute()
            log("  ✓ captions added")
        except HttpError as e:
            log(f"  ! captions not added ({e.status_code})")
    return vid
