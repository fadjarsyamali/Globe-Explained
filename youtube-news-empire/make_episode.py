#!/usr/bin/env python3
"""Red Ticker: one command from script to finished videos.

  python make_episode.py LF-01
  python make_episode.py LF-01 --voice bm_george
  python make_episode.py LF-01 --only shorts        # just the Shorts
  python make_episode.py LF-01 --no-broll           # branded motion graphics only

Steps: graphics → voiceover → (B-roll) → long-form video → Shorts → subtitles →
description with real chapter times → upload notes. Everything lands in episodes/<ID>/.

What stays human on purpose: fact-checking (videos are named *_DRAFT while any card
still has "verify": true) and pressing Upload after you've watched the result.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from pipeline import broll, video  # noqa: E402
from pipeline import voice as narration  # noqa: E402
from pipeline.parse import parse_script  # noqa: E402

DEFAULT_VOICE = "am_michael"


def mmss(t):
    t = int(round(t))
    return f"{t // 3600}:{t % 3600 // 60:02d}:{t % 60:02d}" if t >= 3600 else f"{t // 60:02d}:{t % 60:02d}"


def find_script(ep_id):
    hits = sorted((ROOT / "scripts").glob(f"{ep_id}_*.md"))
    if not hits:
        sys.exit(f"No script found for {ep_id} in scripts/ (expected scripts/{ep_id}_<name>.md)")
    return hits[0]


def render_graphics(job):
    node = shutil.which("node")
    if not node:
        sys.exit("Node.js not found. Install it from nodejs.org (see graphics/README.md).")
    jobs = [str(job), "jobs/library.json"] if job.exists() else ["jobs/library.json"]
    subprocess.run([node, "render.js", *jobs, "--quiet"], cwd=ROOT / "graphics", check=True)


def description(ep, man):
    desc = ep["description"]
    if not desc:
        return ""
    starts = [s["start"] for s in man["segments"]]
    lines, k = desc.splitlines(), 0
    for i, ln in enumerate(lines):
        m = re.match(r"^(\d{1,2}:\d{2})(\s+.*)$", ln)
        if m and k < len(starts):
            lines[i] = mmss(0 if k == 0 else starts[k]) + m.group(2)
            k += 1
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    if "--check-photos" in sys.argv:
        broll.check()
        return
    ap.add_argument("episode", help="episode ID, e.g. LF-01")
    ap.add_argument("--voice", default=DEFAULT_VOICE)
    ap.add_argument("--speed", type=float, default=1.2, help="narration speed for the long-form (1.0 = natural)")
    ap.add_argument("--shorts-speed", type=float, default=1.5)
    ap.add_argument("--only", choices=["long", "shorts"], help="build only the long-form video or only the Shorts")
    ap.add_argument("--final", action="store_true",
                    help="publish version: hide VERIFY stamps, drop _DRAFT, strip [URL] placeholders (you skip fact-checking)")
    ap.add_argument("--no-broll", action="store_true", help="don't use stock photos even if available")
    a = ap.parse_args()
    t0 = time.time()

    ep_id = a.episode.upper()
    slug = ep_id.lower()
    script = find_script(ep_id)
    pron = json.loads((ROOT / "voice" / "pronunciation.json").read_text(encoding="utf-8"))
    ep = parse_script(script, pron)
    out = ROOT / "episodes" / ep_id
    work = out / "_work"
    out.mkdir(parents=True, exist_ok=True)
    gdir = ROOT / "graphics" / "out" / slug
    job = ROOT / "graphics" / "jobs" / f"{slug}.json"
    if a.final:  # render from a copy of the job with every verify flag removed
        data = json.loads(job.read_text(encoding="utf-8"))
        def unverify(o):
            if isinstance(o, dict):
                o.pop("verify", None); [unverify(v) for v in o.values()]
            elif isinstance(o, list):
                [unverify(v) for v in o]
        unverify(data)
        (ROOT / "graphics" / ".build").mkdir(parents=True, exist_ok=True)
        job = ROOT / "graphics" / ".build" / f"final_{slug}.json"
        job.write_text(json.dumps(data, indent=1), encoding="utf-8")
        for f in out.glob("*_DRAFT.mp4"):
            f.unlink()
    tmap, needs_verify = video.job_templates(job)
    tag = "_DRAFT" if needs_verify else ""
    print(f"▶ {ep_id}: {ep['title']}\n  script: {script.name} · {len(ep['segments'])} segments · {len(ep['shorts'])} Shorts")

    print("1/6 Graphics")
    render_graphics(job)

    print(f"2/6 Voiceover ({a.voice})")
    nar = narration.Narrator(a.voice, a.speed)
    music = next(iter(sorted((ROOT / "music").glob("*.mp3")) + sorted((ROOT / "music").glob("*.wav"))), None) \
        if (ROOT / "music").exists() else None

    q_file = ROOT / "broll" / f"{ep_id}.json"
    queries = json.loads(q_file.read_text(encoding="utf-8")) if q_file.exists() else {}
    src = None if a.no_broll else broll.photo_source(ep_id)
    label = {"local": f"(your photos in photos/{ep_id}/)", "pexels": "(Pexels)", "pixabay": "(Pixabay)",
             None: "(none found: add photos to photos/" + ep_id + "/ or a pixabay_key.txt; using branded backgrounds)"}
    print("3/6 Stock photos " + label[src])
    clips_h = broll.photos_for(ep_id, queries.get("landscape", []), "landscape", 4) if src else []
    clips_v = broll.photos_for(ep_id, queries.get("portrait", []), "portrait", 3) if src else []

    assets = video.Assets(slug)
    results = []

    if a.only != "shorts":
        wav, man = narration.long_form(ep, nar, work)
        print("4/6 Long-form video")
        shots = video.plan_long(man, gdir, tmap, assets, clips_h, ep["series"],
                                ROOT / "graphics" / "out" / "library" / "end-screen.png")
        assets.render()
        mp4 = out / f"{ep_id}{tag}.mp4"
        video.assemble(shots, 1920, 1080, wav, mp4, work / "long", music, tail_pad=15.0)
        video.srt(man, out / f"{ep_id}.srt")
        results.append((mp4, man["duration"] + 15.0))
        desc = description(ep, man)
        if src in ("pexels", "pixabay"):
            desc += "\n\n📷 Stock photos: " + {"pexels": "Pexels (pexels.com)", "pixabay": "Pixabay (pixabay.com)"}[src]
        if a.final:
            desc = "\n".join(re.sub(r":\s*\[URL\]\s*$", "", ln) for ln in desc.splitlines()
                             if not re.match(r"^- \[[^\]]*\]", ln) and "[playlist]" not in ln)
        (out / "description.txt").write_text(desc, encoding="utf-8")
        midrolls = ", ".join(mmss(m) for m in man["midrolls"]) or "—"
    else:
        man, midrolls = None, "—"

    shorts_meta = []
    if a.only != "long":
        print("5/6 Shorts")
        for sh in ep["shorts"]:
            wav, sm = narration.short(sh, nar, a.shorts_speed, work)
            shots = video.plan_short(sm, sh["id"], gdir, assets, clips_v)
            assets.render()
            mp4 = out / f"{sh['id']}{tag}.mp4"
            video.assemble(shots, 1080, 1920, wav, mp4, work / sh["id"], music)
            results.append((mp4, sm["duration"]))
            shorts_meta.append((sh, sm["duration"]))

    print("6/6 Upload kit")
    thumbs = out / "thumbnails"
    thumbs.mkdir(exist_ok=True)
    for f in sorted(gdir.glob("thumb-*.png")):
        shutil.copy2(f, thumbs / f.name)
    notes = [f"# {ep_id} — Upload notes", ""]
    if needs_verify:
        notes += ["> ⚠️ **DRAFT: NOT READY TO PUBLISH.** Some cards still show a pink VERIFY stamp.",
                  f"> Fact-check `scripts/{script.name}`, set `\"verify\": false` in `graphics/jobs/{slug}.json`, then run this again.", ""]
    if man:
        notes += ["## Long-form", f"- **File:** `{ep_id}{tag}.mp4` ({mmss(man['duration'] + 15)})",
                  f"- **Title:** {ep['title']}", "- **Description:** paste `description.txt` (chapters already have the real times)",
                  f"- **Subtitles:** upload `{ep_id}.srt` (Subtitles → Upload file → With timing)",
                  f"- **Thumbnails:** `thumbnails/` (use Test & Compare with all three)",
                  f"- **Mid-roll ads:** place manually at {midrolls} (cliffhangers in the script)",
                  "- **End screen:** the last 15 s is the end-screen background. Add a video element and the subscribe button",
                  f"- **Pinned comment:** {ep['pinned']}", ""]
    for sh, d in shorts_meta:
        notes += [f"## {sh['id']}", f"- **File:** `{sh['id']}{tag}.mp4` ({d:.0f} s)",
                  f"- **Title:** {sh.get('yt_title', sh['title'])}",
                  f"- **Related video:** link the long-form {ep_id} after it's published",
                  f"- **Pinned comment:** {sh['pinned']}", ""]
    notes += ["## Before you publish",
              "- [ ] Watched the whole video and every Short",
              "- [ ] Every fact checked against its source (no VERIFY stamps left)",
              "- [ ] Safe-Controversy Checklist passed (`03_script_templates.md` §C.3)",
              "- [ ] \"Altered or synthetic content\": *No* for an AI narrator alone; *Yes* only if AI makes a real person appear to say or do something",
              "- [ ] B-roll checked: no identifiable person shown in a negative or misleading context", ""]
    (out / "UPLOAD_NOTES.md").write_text("\n".join(notes), encoding="utf-8")

    print(f"\n✅ Done in {mmss(time.time() - t0)} → {out.relative_to(ROOT)}")
    for f, d in results:
        print(f"   {f.name:22} {mmss(d)}")
    if needs_verify:
        print("\n⚠️  DRAFT: some facts are still marked VERIFY. Read UPLOAD_NOTES.md before publishing.")


if __name__ == "__main__":
    main()
