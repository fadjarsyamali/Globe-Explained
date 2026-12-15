"""Optional stock B-roll from Pexels (free licence, commercial use allowed, no attribution required).

Needs a free API key from https://www.pexels.com/api/ saved in youtube-news-empire/pexels_key.txt
(or the PEXELS_API_KEY environment variable). Without a key the editor uses branded motion
graphics instead, and the video is still complete.
"""
import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "broll_cache"


def api_key():
    k = os.environ.get("PEXELS_API_KEY", "").strip()
    f = ROOT / "pexels_key.txt"
    if not k and f.exists():
        k = f.read_text(encoding="utf-8").strip()
    return k or None


def _get(url, key=None):
    """GET JSON. Pexels takes the key in an Authorization header; Pixabay takes it in the URL
    only and refuses requests that also carry an Authorization header (HTTP 401)."""
    headers = {"User-Agent": "red-ticker-editor/1.0", "Accept": "application/json"}
    if key:
        headers["Authorization"] = key
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


def fetch(queries, orientation="landscape", per_query=2, log=print):
    """Return a list of local mp4 paths (downloaded once, then cached)."""
    key = api_key()
    if not key or not queries:
        return []
    target_w, target_h = (1920, 1080) if orientation == "landscape" else (1080, 1920)
    paths = []
    for q in queries:
        folder = CACHE / orientation / re.sub(r"[^a-z0-9]+", "-", q.lower()).strip("-")
        have = sorted(folder.glob("*.mp4"))
        if len(have) >= per_query:
            paths += have[:per_query]
            continue
        try:
            data = _get("https://api.pexels.com/videos/search?" + urllib.parse.urlencode(
                {"query": q, "orientation": orientation, "per_page": 10, "size": "medium"}), key)
        except Exception as e:  # network/key problems must never stop the build
            log(f"  ! B-roll search failed for '{q}': {e}")
            continue
        folder.mkdir(parents=True, exist_ok=True)
        got = list(have)
        for v in data.get("videos", []):
            if len(got) >= per_query:
                break
            if v.get("duration", 0) < 4:
                continue
            files = [f for f in v.get("video_files", []) if f.get("file_type") == "video/mp4" and f.get("width") and f.get("height")]
            files = [f for f in files if (f["width"] >= f["height"]) == (orientation == "landscape")]
            if not files:
                continue
            best = min(files, key=lambda f: abs(f["width"] - target_w) + abs(f["height"] - target_h))
            dest = folder / f"{v['id']}.mp4"
            if not dest.exists():
                try:
                    log(f"  ↓ B-roll: {q} ({v['id']})")
                    urllib.request.urlretrieve(best["link"], dest)
                except Exception as e:
                    log(f"  ! download failed: {e}")
                    continue
            got.append(dest)
        paths += got[:per_query]
    return paths


IMG = {".jpg", ".jpeg", ".png", ".webp"}


def pixabay_key():
    k = os.environ.get("PIXABAY_API_KEY", "").strip()
    f = ROOT / "pixabay_key.txt"
    if not k and f.exists():
        k = f.read_text(encoding="utf-8-sig").strip()
    k = k.strip().strip('"').strip("'").replace(" ", "")
    if k.lower().startswith("key="):
        k = k[4:]
    return k or None


def local_photos(ep_id, orientation):
    """Photos you put in yourself: photos/LF-01/ (landscape) and photos/LF-01/shorts/ (portrait),
    used in file-name order. Shorts fall back to the landscape photos (centre-cropped)."""
    base = ROOT / "photos" / ep_id
    for d in ([base / "shorts", base] if orientation == "portrait" else [base]):
        files = sorted(f for f in d.glob("*") if f.suffix.lower() in IMG) if d.exists() else []
        if files:
            return files
    return []


def photo_source(ep_id):
    """Which photo source will be used, in order of preference."""
    if local_photos(ep_id, "landscape"):
        return "local"
    if api_key():
        return "pexels"
    if pixabay_key():
        return "pixabay"
    return None


def photos_for(ep_id, queries, orientation, per_query, log=print):
    src = photo_source(ep_id)
    if src == "local":
        return local_photos(ep_id, orientation)
    if src == "pexels":
        return fetch_photos(queries, orientation, per_query, log)
    if src == "pixabay":
        return fetch_pixabay(queries, orientation, per_query, log)
    return []


def _round_robin(per, n):
    out = []  # keeps photos roughly in script order without repeating a query back to back
    for i in range(n):
        out += [lst[i] for lst in per if i < len(lst)]
    return out


def _download(url, dest, log, tries=3):
    """Paced download with a polite retry (image CDNs throttle rapid bursts)."""
    import time
    for i in range(tries):
        time.sleep(0.5 if i == 0 else 4 * i)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "red-ticker-editor/1.0"})
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            tmp = dest.with_suffix(".part")
            tmp.write_bytes(data)
            os.replace(tmp, dest)
            return True
        except Exception as e:
            if i == tries - 1:
                log(f"  ! download failed: {e}")
    return False


def fetch_pixabay(queries, orientation="landscape", per_query=4, log=print):
    """Stock photos from Pixabay (Content License: free for commercial use). Cached."""
    key = pixabay_key()
    if not key or not queries:
        return []
    per = []
    for q in queries:
        folder = CACHE / "pixabay" / orientation / re.sub(r"[^a-z0-9]+", "-", q.lower()).strip("-")
        have = sorted(folder.glob("*.jpg"))
        if len(have) < per_query:
            try:
                data = _get("https://pixabay.com/api/?" + urllib.parse.urlencode(
                    {"key": key, "q": q[:100], "image_type": "photo", "safesearch": "true",
                     "orientation": "horizontal" if orientation == "landscape" else "vertical",
                     "per_page": max(3, per_query + 4), "order": "popular"}))
            except urllib.error.HTTPError as e:
                if e.code in (400, 401, 403):
                    log(f"  ! Pixabay refused the key (HTTP {e.code}). Check pixabay_key.txt: one line, the key only.")
                    break
                log(f"  ! photo search failed for '{q}': {e}")
                data = {}
            except Exception as e:
                log(f"  ! photo search failed for '{q}': {e}")
                data = {}
            folder.mkdir(parents=True, exist_ok=True)
            for h in data.get("hits", []):
                if len(have) >= per_query:
                    break
                dest = folder / f"{h['id']}.jpg"
                if not dest.exists():
                    log(f"  ↓ photo: {q} ({h['id']})")
                    if not _download(h["largeImageURL"], dest, log):
                        continue
                have.append(dest)
        per.append(have[:per_query])
    return _round_robin(per, per_query)


def fetch_photos(queries, orientation="landscape", per_query=4, log=print):
    """Stock photos from Pexels, in script order (round-robin over the queries). Cached."""
    key = api_key()
    if not key or not queries:
        return []
    per = []
    for q in queries:
        folder = CACHE / "photos" / orientation / re.sub(r"[^a-z0-9]+", "-", q.lower()).strip("-")
        have = sorted(folder.glob("*.jpg"))
        if len(have) < per_query:
            try:
                data = _get("https://api.pexels.com/v1/search?" + urllib.parse.urlencode(
                    {"query": q, "orientation": orientation, "per_page": per_query + 4, "size": "large"}), key)
            except Exception as e:
                log(f"  ! photo search failed for '{q}': {e}")
                data = {}
            folder.mkdir(parents=True, exist_ok=True)
            for ph in data.get("photos", []):
                if len(have) >= per_query:
                    break
                dest = folder / f"{ph['id']}.jpg"
                if not dest.exists():
                    size = "w=2560" if orientation == "landscape" else "h=2560"
                    try:
                        log(f"  ↓ photo: {q} ({ph['id']})")
                        urllib.request.urlretrieve(ph["src"]["original"] + f"?auto=compress&cs=tinysrgb&{size}", dest)
                    except Exception as e:
                        log(f"  ! download failed: {e}")
                        continue
                have.append(dest)
        per.append(have[:per_query])
    return _round_robin(per, per_query)


def check(log=print):
    """python make_episode.py --check-photos : one live search + one download per configured source."""
    ok = False
    lp = sorted((ROOT / "photos").glob("*/*")) if (ROOT / "photos").exists() else []
    log(f"photos/ folder: {len([f for f in lp if f.suffix.lower() in IMG])} image(s)")
    log("Pexels key:  " + ("found" if api_key() else "not set"))
    k = pixabay_key()
    log("Pixabay key: " + (f"found ({len(k)} characters)" if k else "not set (pixabay_key.txt)"))
    if k:
        try:
            data = _get("https://pixabay.com/api/?" + urllib.parse.urlencode(
                {"key": k, "q": "stock market", "image_type": "photo", "per_page": 3}))
            hits = data.get("hits", [])
            log(f"  search 'stock market': {data.get('totalHits', 0)} results")
            if hits:
                req = urllib.request.Request(hits[0]["largeImageURL"], headers={"User-Agent": "red-ticker-editor/1.0"})
                with urllib.request.urlopen(req, timeout=60) as r:
                    n = len(r.read())
                log(f"  download test: OK ({n // 1024} KB)")
                ok = True
        except urllib.error.HTTPError as e:
            log(f"  ✗ Pixabay said HTTP {e.code}: {e.read()[:120].decode(errors='replace')}")
        except Exception as e:
            log(f"  ✗ {type(e).__name__}: {e}")
    log("✅ Photos will work." if ok or lp else "✗ No working photo source yet.")
