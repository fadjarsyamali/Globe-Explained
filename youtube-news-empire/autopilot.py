#!/usr/bin/env python3
"""Red Ticker autopilot (AI: Gemini or Claude): trends -> script -> voice + video + Shorts -> schedule -> YouTube.

  python autopilot.py check                 # is everything set up?
  python autopilot.py trends                # find today's 5 best topics  -> trends/<date>.md
  python autopilot.py write 1               # write an episode from idea #1 of the latest trend report
  python autopilot.py write "your topic"    # ...or from your own topic
  python autopilot.py make LF-03            # render voice, long video, Shorts (same as make_episode --final)
  python autopilot.py plan LF-03            # book publish slots  -> SCHEDULE.md
  python autopilot.py upload LF-03          # upload, scheduled (private until the slot)
  python autopilot.py run                   # all of the above, with the best idea
  python autopilot.py run --pick 2 --no-upload
"""
import argparse
import json
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from pipeline import llm, schedule, trends, writer, youtube  # noqa: E402
from pipeline.parse import parse_script  # noqa: E402


def cfg():
    return json.loads((ROOT / "autopilot_config.json").read_text(encoding="utf-8"))


def find_script(ep_id):
    hits = sorted((ROOT / "scripts").glob(f"{ep_id}_*.md"))
    if not hits:
        raise SystemExit(f"No script for {ep_id} in scripts/")
    return hits[0]


def episode(ep_id):
    pron = json.loads((ROOT / "voice" / "pronunciation.json").read_text(encoding="utf-8"))
    script = find_script(ep_id)
    ep = parse_script(script, pron)
    m = re.search(r"^\*\*Tags:\*\*\s*(.+)$", script.read_text(encoding="utf-8"), re.M)
    ep["tags"] = [t.strip() for t in m.group(1).split(",")] if m else []
    return ep


def cmd_trends(a):
    ideas, report = trends.find(cfg(), writer.covered_titles())
    print(f"\nTop ideas ({report.relative_to(ROOT)}):")
    for i, idea in enumerate(ideas, 1):
        print(f"  {i}. [{idea['score']}] {idea['working_title']}\n     {idea['angle']}")
        if idea["risk_notes"]:
            print(f"     risk: {idea['risk_notes']}")
    print('\nNext: python autopilot.py write 1   (or another number)')
    return ideas


def cmd_write(a, ideas=None):
    c = cfg()
    pick = a.topic
    if pick and not pick.isdigit():
        idea = {"topic": pick, "angle": pick, "working_title": pick, "why_now": "", "series": c["default_series"],
                "risk_notes": "", "headlines": []}
    else:
        ideas = ideas or trends.latest()
        if not ideas:
            raise SystemExit("No trend report yet. Run: python autopilot.py trends")
        n = int(pick or 1)
        if not 1 <= n <= len(ideas):
            raise SystemExit(f"Pick a number from 1 to {len(ideas)}")
        idea = ideas[n - 1]
    print(f"Writing: {idea['working_title']}")
    ep_id, script = writer.make(c, idea)
    print(f"\n✓ {ep_id}: {script.relative_to(ROOT)}\n  Read it, then: python autopilot.py make {ep_id}")
    return ep_id


def cmd_make(ep_id, voice=None):
    args = [sys.executable, str(ROOT / "make_episode.py"), ep_id, "--final"]
    if voice:
        args += ["--voice", voice]
    if subprocess.run(args, cwd=ROOT).returncode != 0:
        raise SystemExit("Rendering failed (see above).")


def cmd_plan(ep_id):
    c, ep = cfg(), episode(ep_id)
    shorts = [(s["id"], s.get("yt_title") or s["title"]) for s in ep["shorts"]]
    items = schedule.plan(c, ep_id, ep["title"], shorts)
    print(f"\nSchedule ({c['audience_timezone']}):")
    for x in items:
        print(f"  {schedule.local(c, x['publish_at']).strftime('%a %d %b %H:%M')}  {x['id']:6} {x['title']}")
    print("  → SCHEDULE.md")
    return items


def cmd_upload(ep_id):
    c, ep = cfg(), episode(ep_id)
    out = ROOT / "episodes" / ep_id
    if not (out / f"{ep_id}.mp4").exists():
        raise SystemExit(f"{out / (ep_id + '.mp4')} not found. Run: python autopilot.py make {ep_id}")
    items = {x["id"]: x for x in cmd_plan(ep_id)}
    yt = youtube.service()
    long_item = items[ep_id]
    if not long_item.get("video_id"):
        thumbs = sorted((out / "thumbnails").glob("thumb-*.png"))
        desc = (out / "description.txt").read_text(encoding="utf-8")
        vid = youtube.upload(yt, out / f"{ep_id}.mp4", ep["title"], desc, ep["tags"], long_item["publish_at"],
                             c.get("youtube_category_id", "25"), c.get("made_for_kids", False),
                             thumbs[0] if thumbs else None, out / f"{ep_id}.srt")
        schedule.mark(c, ep_id, video_id=vid)
        long_item["video_id"] = vid
    link = f"https://youtu.be/{long_item['video_id']}"
    for s in ep["shorts"]:
        it, f = items.get(s["id"]), out / f"{s['id']}.mp4"
        if not it or it.get("video_id") or not f.exists():
            continue
        title = s.get("yt_title") or s["title"]
        if "#shorts" not in title.lower():
            title = (title + " #shorts")[:100]
        desc = f"{s['title']}\n\nFull story: {link}\n\nCommentary, not financial advice."
        vid = youtube.upload(yt, f, title, desc, ep["tags"], it["publish_at"], c.get("youtube_category_id", "25"),
                             c.get("made_for_kids", False))
        schedule.mark(c, s["id"], video_id=vid)
    pins = [f"{ep_id}: {ep['pinned']}"] + [f"{s['id']}: {s['pinned']}" for s in ep["shorts"] if s.get("pinned")]
    print("\nPin these comments once each video is live (the API can't pin):\n  " + "\n  ".join(pins))


def cmd_check(a):
    ok = True
    def line(good, text, fix=""):
        nonlocal ok
        ok &= good
        print(("  ✓ " if good else "  ✗ ") + text + ("" if good else f"\n      → {fix}"))
    print("Autopilot check")
    which, c = llm.provider()
    label = "Gemini" if which == "gemini" else "Claude"
    try:
        if which == "gemini":
            from pipeline import gemini
            label = f"Gemini ({gemini.pick_model(c.get('gemini_model', 'auto'))})"
        r = llm.ask("Reply with OK.", "Say OK.", effort="low", max_tokens=1000, log=lambda *_: None)
        line("OK" in r.upper(), f"AI works: {label}", "unexpected answer: " + r[:80])
    except Exception as e:
        line(False, f"AI: {label} ({e})", "put your Google AI Studio key in gemini_key.txt (see 09_autopilot.md)")
    try:
        heads = trends.fetch_headlines(["billionaire"], 72, log=lambda *_: None)
        line(bool(heads), f"Google News reachable ({len(heads)} headlines)", "check your internet connection")
    except Exception as e:
        line(False, f"Google News ({e})", "check your internet connection")
    try:
        schedule.tz(cfg())
        line(True, "time zones")
    except SystemExit as e:
        line(False, "time zones", str(e))
    if youtube.ready():
        line(True, "client_secret.json (YouTube upload)")
    else:
        print("  – client_secret.json not set up (optional): autopilot will schedule but not upload.\n"
              "      → upload from episodes/ using SCHEDULE.md, or see 09_autopilot.md → Connect YouTube")
    from pipeline import broll
    src = broll.photo_source("LF-00")
    line(src is not None, f"stock photos: {src or 'none'}", "add pixabay_key.txt (see 08_auto_episode.md)")
    print("\nAll set." if ok else "\nFix the ✗ items above.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    sub.add_parser("trends")
    w = sub.add_parser("write"); w.add_argument("topic", nargs="?", default="1", help="idea number or your own topic")
    for name in ("make", "plan", "upload"):
        p = sub.add_parser(name); p.add_argument("episode", help="e.g. LF-03")
        if name == "make":
            p.add_argument("--voice")
    r = sub.add_parser("run", help="trends → write → make → plan → upload")
    r.add_argument("--pick", type=int, default=1, help="which trend idea to use (default: the best)")
    r.add_argument("--topic", help="skip trend search and write about this topic")
    r.add_argument("--no-upload", action="store_true", help="stop after booking the schedule")
    a = ap.parse_args()
    t0 = time.time()
    if a.cmd == "check":
        cmd_check(a)
    elif a.cmd == "trends":
        cmd_trends(a)
    elif a.cmd == "write":
        cmd_write(a)
    elif a.cmd == "make":
        cmd_make(a.episode.upper(), a.voice)
    elif a.cmd == "plan":
        cmd_plan(a.episode.upper())
    elif a.cmd == "upload":
        cmd_upload(a.episode.upper())
    elif a.cmd == "run":
        if a.topic:
            ideas = None
        else:
            print("═ 1/5 Trends"); ideas = cmd_trends(a)
            a.topic = str(a.pick)
        print("═ 2/5 Script"); ep_id = cmd_write(a, ideas)
        print("═ 3/5 Voice + video"); cmd_make(ep_id)
        if a.no_upload or not youtube.ready():
            print("═ 4/5 Schedule"); cmd_plan(ep_id)
            print("═ 5/5 Upload skipped" + ("" if a.no_upload else " (no client_secret.json)") +
                  ": upload from episodes/ with the times in SCHEDULE.md")
        else:
            print("═ 4-5/5 Schedule + upload"); cmd_upload(ep_id)
        print(f"\n✅ Autopilot finished in {int(time.time() - t0) // 60} min: {ep_id}")


if __name__ == "__main__":
    try:
        main()
    except llm.LLMError as e:
        raise SystemExit(f"\n✗ {e}")
    except KeyboardInterrupt:
        raise SystemExit("\nStopped.")
