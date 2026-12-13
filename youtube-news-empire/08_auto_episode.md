# 08: One-Command Episodes (`make_episode.py`)

From a finished script to upload-ready files with one command. It builds the long-form MP4, both Shorts, subtitles, the description with real chapter times, thumbnails and an upload checklist.

**Two steps stay human on purpose:** fact-checking, and pressing Upload. The tool can't verify facts, and YouTube's originality rules reward a human in the loop. While any graphic still has `"verify": true`, the files are named `_DRAFT` and carry a pink **VERIFY BEFORE USE** stamp.

---

## 1. One-time setup (Windows)

You already have Python, Node and Git from the earlier steps.

```bat
cd C:\Globe-Explained
git pull
cd youtube-news-empire
pip install -r requirements.txt
```

`requirements.txt` installs Kokoro (the voice), soundfile, and `imageio-ffmpeg` (a bundled ffmpeg, so there's nothing else to install).

### Stock photos (strongly recommended)
1. Create a free account at pexels.com and open **pexels.com/api**. Request a key (free, instant).
2. Save the key as one line in `youtube-news-empire\pexels_key.txt`. It's git-ignored and never uploaded.

The long-form video is built on **full-screen stock photos** that slowly zoom in and out (alternating per photo), with the series tag fixed in the corner, cards on top and small subtitles at the bottom centre. Search terms come from `broll/LF-0X.json`. Photos are downloaded once into `broll_cache/` and reused. Pexels photos are free for commercial use, and the description credits Pexels automatically. Without a key, branded dark backgrounds are used instead.

### Optional: background music
Put one or more `.mp3`/`.wav` files in `youtube-news-empire\music\`, taken only from the **YouTube Audio Library** (Studio → Audio Library, "No attribution required" filter). The tool mixes the first file at low volume under the voice. If the folder is empty, there's no music.

---

## 2. Make an episode

```bat
python make_episode.py LF-01
```

| Step | What happens | Time on a normal laptop |
|---|---|---|
| 1. Graphics | Renders every card in `graphics/jobs/lf-01.json` | ~1 min |
| 2. Voice | Kokoro reads the script sentence by sentence (cached, so re-runs are instant) | ~3–5 min |
| 3. Stock photos | Downloads photos for the terms in `broll/LF-01.json` (only with a Pexels key) | ~1 min |
| 4. Long-form | Full-screen photos with a slow zoom, each card at the exact moment it's spoken, small subtitles bottom centre, 15 s end screen | ~10–15 min |
| 5. Shorts | 1080×1920, hook frame, word-by-word captions, A/B vote frame | ~1 min each |
| 6. Upload kit | Description with real chapter times, `.srt`, thumbnails, `UPLOAD_NOTES.md` | instant |

Output lands in `episodes\LF-01\`:
```
LF-01_DRAFT.mp4      ← long-form (drops "_DRAFT" once nothing says verify)
S-01_DRAFT.mp4       ← Shorts
S-02_DRAFT.mp4
LF-01.srt            ← upload as subtitles (boosts search + accessibility)
description.txt      ← paste into YouTube; chapters already timed
thumbnails\          ← A/B/C for Test & Compare
UPLOAD_NOTES.md      ← title, mid-roll times, pinned comments, checklist
```

### Options
```bat
python make_episode.py LF-01 --voice bm_george        :: different narrator
python make_episode.py LF-01 --speed 1.0              :: slower long-form read (default 1.05)
python make_episode.py LF-01 --only shorts            :: only the Shorts
python make_episode.py LF-01 --no-broll               :: skip Pexels even with a key
python make_episode.py LF-01 --final                  :: publish version: no VERIFY stamps, no _DRAFT, no [URL] placeholders
```
Keep **one** voice for the whole channel (default `am_michael`), because consistency is the brand.

---

## 3. The weekly loop

1. **Write** the script in `scripts/` using the same format as LF-01/LF-02 (`### [m:ss] SEGMENT` headings, `[G: file.png]` cues, Shorts tables).
2. **Graphics job:** add `graphics/jobs/lf-0X.json` (copy LF-02's and edit the text).
3. **B-roll list:** add `broll/LF-0X.json` with `landscape` and `portrait` search terms.
4. `python make_episode.py LF-0X` → watch the `_DRAFT` files.
5. **Fact-check** every row in the script's fact-check table. Fix anything wrong in the script or job, set `"verify": false` and run again (the voice is cached, so this takes minutes).
6. Upload by following `UPLOAD_NOTES.md`.

## 4. When you want to polish by hand

Everything the tool makes is also a normal file. Open the MP4 in CapCut to swap a clip, or use `episodes\LF-0X\_work\` (narration WAV + `manifest.json` with every sentence's timing) and follow the manual guide in `07_faceless_production.md` §5.

## 5. Troubleshooting

| Message | Fix |
|---|---|
| `No module named kokoro_onnx` / `imageio_ffmpeg` | `pip install -r requirements.txt` |
| `node` not recognized / graphics fail | Run `npm install` once inside `graphics\` |
| `B-roll search failed … 401` | The key in `pexels_key.txt` is wrong or has extra spaces |
| Mispronounced word | Add it to `voice\pronunciation.json`, run again |
| Run is slow | Normal on the first run. Re-runs reuse cached voice and B-roll |
