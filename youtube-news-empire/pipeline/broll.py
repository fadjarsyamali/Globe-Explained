"""Optional stock B-roll from Pexels (free licence, commercial use allowed, no attribution required).

Needs a free API key from https://www.pexels.com/api/ saved in youtube-news-empire/pexels_key.txt
(or the PEXELS_API_KEY environment variable). Without a key the editor uses branded motion
graphics instead, and the video is still complete.
"""
import json
import os
import re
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


def _get(url, key):
    req = urllib.request.Request(url, headers={"Authorization": key, "User-Agent": "red-ticker-editor/1.0"})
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
