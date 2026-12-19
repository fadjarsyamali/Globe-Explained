"""Find trending stories for the channel's niche: Google News RSS (free, no key) + Claude ranks them."""
import email.utils
import html
import json
import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from pathlib import Path

from . import llm

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "trends"


def _norm(t):
    return re.sub(r"[^a-z0-9 ]", "", t.lower().rsplit(" - ", 1)[0])[:90]


def fetch_headlines(queries, hours=72, log=print):
    """Recent English headlines (US edition of Google News) for each query, de-duplicated."""
    since = datetime.now(timezone.utc) - timedelta(hours=hours)
    seen, items = set(), []
    for q in queries:
        url = "https://news.google.com/rss/search?" + urllib.parse.urlencode(
            {"q": f"{q} when:{max(1, hours // 24)}d", "hl": "en-US", "gl": "US", "ceid": "US:en"})
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "red-ticker-trends/1.0"})
            with urllib.request.urlopen(req, timeout=30) as r:
                root = ET.fromstring(r.read())
        except Exception as e:
            log(f"  ! news search failed for '{q}': {e}")
            continue
        n = 0
        for it in root.iter("item"):
            title = html.unescape(it.findtext("title") or "").strip()
            src = (it.findtext("source") or "").strip()
            try:
                when = email.utils.parsedate_to_datetime(it.findtext("pubDate") or "")
            except (TypeError, ValueError):
                continue
            key = _norm(title)
            if not title or key in seen or when < since:
                continue
            seen.add(key)
            items.append({"title": title, "source": src, "link": it.findtext("link") or "",
                          "published": when.astimezone(timezone.utc).isoformat(timespec="minutes"), "query": q})
            n += 1
            if n >= 12:
                break
        log(f"  {q}: {n} stories")
    items.sort(key=lambda x: x["published"], reverse=True)
    return items


RANK_SCHEMA = {
    "type": "object",
    "properties": {
        "ideas": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "working_title": {"type": "string"},
                    "topic": {"type": "string"},
                    "angle": {"type": "string"},
                    "why_now": {"type": "string"},
                    "series": {"type": "string"},
                    "headline_ids": {"type": "array", "items": {"type": "integer"}},
                    "risk_notes": {"type": "string"},
                    "score": {"type": "integer"},
                },
                "required": ["working_title", "topic", "angle", "why_now", "series", "headline_ids", "risk_notes", "score"],
                "additionalProperties": False,
            },
        }
    },
    "required": ["ideas"],
    "additionalProperties": False,
}

RANK_SYSTEM = """You are the editor of a faceless YouTube commentary channel. You pick video topics.
Choose stories that (1) fit the channel niche, (2) have real public sources, (3) can carry an 8-9 minute
explainer with an opinionated but fair take, (4) have lasting interest beyond one news cycle, and
(5) are advertiser-friendly: no tragedies, violence, or sexual content as the main subject.
Avoid topics the channel already covered. Score each idea 1-100 for expected interest among viewers in
the US, UK, Canada and Australia. In risk_notes, flag legal or factual risks (e.g. unproven allegations about a
named person). Return exactly 5 ideas, best first."""


def find(cfg, done_titles, log=print):
    log("Searching the news…")
    heads = fetch_headlines(cfg["trend_queries"], cfg.get("trend_hours", 72), log)
    if not heads:
        raise SystemExit("No headlines found. Check your internet connection.")
    listing = "\n".join(f"[{i}] {h['title']} ({h['source']}, {h['published'][:10]})" for i, h in enumerate(heads[:150]))
    prompt = (f"Channel: {cfg['channel']}\nNiche: {cfg['niche']}\nSeries names: {', '.join(cfg['series_options'])}\n\n"
              f"Already covered (do not repeat):\n" + "\n".join(f"- {t}" for t in done_titles) +
              f"\n\nToday's headlines:\n{listing}\n\nPick the 5 best video ideas.")
    log("Ranking with Claude…")
    data = llm.ask(RANK_SYSTEM, prompt, schema=RANK_SCHEMA, effort="medium", max_tokens=16000)
    ideas = sorted(data["ideas"], key=lambda x: -x["score"])[:5]
    for idea in ideas:
        idea["headlines"] = [heads[i] for i in idea["headline_ids"] if 0 <= i < len(heads)]
    OUT.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y-%m-%d")
    (OUT / f"{stamp}.json").write_text(json.dumps({"date": stamp, "ideas": ideas}, indent=1), encoding="utf-8")
    md = [f"# Trend report {stamp}", ""]
    for n, idea in enumerate(ideas, 1):
        md += [f"## {n}. {idea['working_title']}  (score {idea['score']})",
               f"- **Series:** {idea['series']}", f"- **Angle:** {idea['angle']}",
               f"- **Why now:** {idea['why_now']}", f"- **Risks:** {idea['risk_notes']}", "- **Sources:**"]
        md += [f"  - {h['title']} ({h['source']}) {h['link']}" for h in idea["headlines"]]
        md.append("")
    (OUT / f"{stamp}.md").write_text("\n".join(md), encoding="utf-8")
    return ideas, OUT / f"{stamp}.md"


def latest():
    files = sorted(OUT.glob("*.json")) if OUT.exists() else []
    return json.loads(files[-1].read_text(encoding="utf-8"))["ideas"] if files else None
