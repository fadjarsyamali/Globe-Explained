"""Write a whole episode with Claude: research (web search) -> script JSON -> the files the pipeline reads.

Outputs: scripts/LF-0X_<slug>.md, graphics/jobs/lf-0x.json, broll/LF-0X.json
"""
import json
import re
from pathlib import Path

from . import llm

ROOT = Path(__file__).resolve().parent.parent
ICONS = ["bag", "bank", "grave", "chip", "phone", "person", "briefcase", "crown", "robot", "dollar"]

GUARDRAILS = """Editorial rules (non-negotiable; the channel must stay advertiser-friendly and legally safe):
- Every factual claim must come from the research brief's sources. Never invent numbers, dates, quotes or events.
- Attribute claims ("according to the IMF…", "Reuters reported…"). Separate fact from opinion: opinion is
  clearly labelled as "my take", "I think", or framed as a question or a what-if.
- Quotes only if they appear word for word in the brief, with who said it and where.
- Never accuse a named person or company of a crime, fraud or lying. Allegations stay allegations ("is accused of",
  "a lawsuit claims") and name who made them.
- Always include a fair steelman of the other side.
- Not financial, legal or tax advice: say so if the topic touches money decisions.
- No graphic violence, sexual content, slurs or profanity; no shock wording about tragedies.
- Tone: sharp, curious, a bit cheeky, confident; second person ("you"); short sentences; no clickbait lies:
  the title must be delivered on in the video."""

RESEARCH_SYSTEM = """You are the research producer for a faceless YouTube commentary channel. Use web search to build a
factual brief for an 8-9 minute explainer. Prefer primary sources (official reports, filings, court documents,
company statements) and major outlets (Reuters, AP, Bloomberg, FT, WSJ, BBC, CNBC). Find the latest numbers.
Output a plain-text brief: background, key facts (each with source name, date and URL), the strongest
arguments on each side, direct quotes (verbatim, with speaker and source), and open questions. Mark anything
uncertain as UNCONFIRMED."""

WRITER_SYSTEM = f"""You are the head writer of "{{channel}}", a faceless YouTube channel. Niche: {{niche}}
The narrator is an AI voice; there is no host on camera. Visuals are stock photos with typed key points and cards.

{GUARDRAILS}

Script craft:
- Total narration 1,600-1,800 words (at 1.2x speed this is about 8.5 minutes; it MUST pass 8:00 for mid-roll ads).
- Structure: COLD HOOK (~70 words, opens with the most surprising fact, no greeting), CONTEXT, 3-4 main
  segments that each answer one question, a THE OTHER SIDE segment (steelman), MY TAKE, and OUTRO
  (asks one A-or-B debate question for the comments and points to the next video; no "smash that like button").
- Two mid-rolls: set midroll_before=true on the segment that starts around 35% and around 65% of the script,
  and end the segment before each one on a curiosity hook.
- Paragraphs: 1-4 sentences each, written to be read aloud. Spell numbers out the way a person says them
  ("three hundred million", "twenty twenty-four", "forty percent"). No markdown, no brackets, no emoji, no URLs.
- points: 1-4 short on-screen key points per paragraph (max ~40 characters each, digits allowed, e.g. "300M jobs 'exposed'"),
  in the order they're spoken, using words that appear in the paragraph.
- card: about one paragraph in three gets a card: kind fact (a sourced number or statement, source required),
  whatif (a speculative scenario), take (the channel's opinion), steelman (the other side). Card text <= 120
  characters; wrap the 1-3 most important words in *asterisks*. Otherwise kind none.
- pop: an optional 1-5 word punchy on-screen phrase for big moments (max ~10 in the whole script), else "".
- Shorts: two 40-55 second vertical Shorts (8-11 lines, about 120-140 words). Line 1 is the hook, the
  second-to-last asks a yes/no or A/B question, and the last line restarts the hook so it loops.
  The debate question goes into debate.
- Thumbnails: text is 2-4 words in CAPS with one *accented* word. Icons must be from: {", ".join(ICONS)}.
- Description: 2-3 short paragraphs (no chapters; they're added automatically), then a line saying sources
  are listed below and that this is commentary and not financial advice.
- B-roll: generic stock-photo search terms (no real people's names, no logos): 12 landscape, 6 portrait."""

SCRIPT_SCHEMA = {
    "type": "object",
    "properties": {
        "titles": {"type": "array", "items": {"type": "string"}},
        "series": {"type": "string"},
        "slug": {"type": "string"},
        "segments": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "midroll_before": {"type": "boolean"},
                    "paragraphs": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "text": {"type": "string"},
                                "points": {"type": "array", "items": {"type": "string"}},
                                "card": {
                                    "type": "object",
                                    "properties": {
                                        "kind": {"type": "string", "enum": ["none", "fact", "whatif", "take", "steelman"]},
                                        "text": {"type": "string"},
                                        "source": {"type": "string"},
                                    },
                                    "required": ["kind", "text", "source"],
                                    "additionalProperties": False,
                                },
                                "pop": {"type": "string"},
                            },
                            "required": ["text", "points", "card", "pop"],
                            "additionalProperties": False,
                        },
                    },
                },
                "required": ["name", "midroll_before", "paragraphs"],
                "additionalProperties": False,
            },
        },
        "thumb_compare": {
            "type": "object",
            "properties": {
                "text": {"type": "string"},
                "left_icon": {"type": "string", "enum": ICONS}, "left_label": {"type": "string"},
                "right_icon": {"type": "string", "enum": ICONS}, "right_label": {"type": "string"},
            },
            "required": ["text", "left_icon", "left_label", "right_icon", "right_label"],
            "additionalProperties": False,
        },
        "thumb_detail": {
            "type": "object",
            "properties": {
                "text": {"type": "string"}, "doc_title": {"type": "string"}, "doc_subtitle": {"type": "string"},
                "rows": {"type": "array", "items": {
                    "type": "object",
                    "properties": {"label": {"type": "string"}, "value": {"type": "string"}, "highlight": {"type": "boolean"}},
                    "required": ["label", "value", "highlight"], "additionalProperties": False}},
            },
            "required": ["text", "doc_title", "doc_subtitle", "rows"],
            "additionalProperties": False,
        },
        "shorts": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "yt_title": {"type": "string"},
                    "hook": {"type": "string"},
                    "lines": {"type": "array", "items": {"type": "string"}},
                    "debate_question": {"type": "string"},
                    "debate_a": {"type": "string"},
                    "debate_b": {"type": "string"},
                    "pinned": {"type": "string"},
                },
                "required": ["title", "yt_title", "hook", "lines", "debate_question", "debate_a", "debate_b", "pinned"],
                "additionalProperties": False,
            },
        },
        "description": {"type": "string"},
        "pinned": {"type": "string"},
        "tags": {"type": "array", "items": {"type": "string"}},
        "sources": {"type": "array", "items": {
            "type": "object",
            "properties": {"claim": {"type": "string"}, "source": {"type": "string"}, "url": {"type": "string"}},
            "required": ["claim", "source", "url"], "additionalProperties": False}},
        "broll_landscape": {"type": "array", "items": {"type": "string"}},
        "broll_portrait": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["titles", "series", "slug", "segments", "thumb_compare", "thumb_detail", "shorts",
                 "description", "pinned", "tags", "sources", "broll_landscape", "broll_portrait"],
    "additionalProperties": False,
}


def words(d):
    return sum(len(p["text"].split()) for s in d["segments"] for p in s["paragraphs"])


def next_ids():
    nums = [int(m.group(1)) for f in (ROOT / "scripts").glob("LF-*.md") if (m := re.match(r"LF-(\d+)", f.name))]
    snums = []
    for f in (ROOT / "scripts").glob("*.md"):
        snums += [int(x) for x in re.findall(r"^# S-(\d+)", f.read_text(encoding="utf-8"), re.M)]
    return max(nums, default=0) + 1, max(snums, default=0) + 1


def covered_titles():
    out = []
    for f in sorted((ROOT / "scripts").glob("LF-*.md")):
        line = f.read_text(encoding="utf-8").splitlines()[0]
        out.append(re.sub(r"^#\s*LF-\d+\s*[—-]\s*", "", line))
    return out


def research(cfg, idea, log=print):
    heads = "\n".join(f"- {h['title']} ({h['source']}) {h['link']}" for h in idea.get("headlines", []))
    prompt = (f"Topic: {idea['topic']}\nAngle: {idea['angle']}\nWhy now: {idea.get('why_now', '')}\n"
              f"Starting headlines:\n{heads or '(none)'}\n\nBuild the research brief.")
    log("  researching (web search)…")
    return llm.ask(RESEARCH_SYSTEM, prompt, web_search=True, effort="high", max_tokens=32000, log=log)


def write(cfg, idea, brief, log=print):
    system = WRITER_SYSTEM.replace("{channel}", cfg["channel"]).replace("{niche}", cfg["niche"])
    prompt = (f"Series options: {', '.join(cfg['series_options'])} (pick the best fit; idea suggests: {idea.get('series', '')})\n"
              f"Working title: {idea['working_title']}\nAngle: {idea['angle']}\n"
              f"Risk notes from the editor: {idea.get('risk_notes', '')}\n\nRESEARCH BRIEF:\n{brief}\n\n"
              "Write the full episode. slug: 3-5 lowercase words joined by underscores.")
    log("  writing the script…")
    d = llm.ask(system, prompt, schema=SCRIPT_SCHEMA, effort="high", max_tokens=48000, log=log)
    n = words(d)
    if n < 1450:
        log(f"  script is {n} words (too short for 8:00): extending…")
        d = llm.ask(system, prompt + "\n\nYour previous draft was too short. Here it is; return the complete episode "
                    f"again with the narration extended to 1,650-1,800 words by deepening the main segments "
                    f"(more sourced detail and examples, not padding):\n{json.dumps(d)}",
                    schema=SCRIPT_SCHEMA, effort="high", max_tokens=48000, log=log)
    log(f"  script: {words(d)} words")
    return d


def _clean_vo(t):
    return re.sub(r"\s+", " ", t.replace("[", "(").replace("]", ")").replace("*", "")).strip()



def render(d, ep_num, s_num, idea=None):
    """Turn the script JSON into the three files the existing pipeline reads."""
    ep_id = f"LF-{ep_num:02d}"
    slug_code = f"lf-{ep_num:02d}"
    slug = re.sub(r"[^a-z0-9_]", "", d["slug"].lower().replace(" ", "_").replace("-", "_"))[:50] or "episode"
    title = d["titles"][0]
    series = d["series"].upper()
    items, md = [], []
    md += [f"# {ep_id} — {title}", "",
           f"**Series:** {series.title()} · auto-written",
           f"**Status:** Auto-written by autopilot{(' from trend: ' + idea['working_title']) if idea else ''}. "
           "Read it and check the fact-check sheet before it goes public.",
           f"**Graphics:** `graphics/jobs/{slug_code}.json` → `graphics/out/{slug_code}/`", "", "---", "",
           "## 0. Package", "", "### Title options"]
    md += [f"{i}. **{t}**" + (" ← primary" if i == 1 else "") for i, t in enumerate(d["titles"][:5], 1)]
    md += ["", "---", "", "## 1. Script", ""]

    tc, td = d["thumb_compare"], d["thumb_detail"]
    items.append({"template": "thumb-compare", "out": f"{slug_code}/thumb-A.png", "props": {
        "series": series, "text": tc["text"].upper(),
        "left": {"icon": tc["left_icon"], "label": tc["left_label"].upper()},
        "right": {"icon": tc["right_icon"], "label": tc["right_label"].upper(), "ring": True}}})
    items.append({"template": "thumb-detail", "out": f"{slug_code}/thumb-B.png", "props": {
        "series": series, "text": td["text"].upper(),
        "doc": {"title": td["doc_title"].upper(), "subtitle": td["doc_subtitle"],
                "rows": [[r["label"], r["value"], True] if r["highlight"] else [r["label"], r["value"]] for r in td["rows"][:4]]},
        "arrow": {"x": 1190, "y": 268 + 62 * next((i for i, r in enumerate(td["rows"][:4]) if r["highlight"]), 0),
                  "len": 350, "angle": 178}}})

    wpm, t, gn, mr, chapters = 190, 0.0, 0, 0, []
    for seg in d["segments"]:
        mm, ss = divmod(int(t), 60)
        md += [f"### [{mm}:{ss:02d}] {seg['name'].upper()}", ""]
        chapters.append(seg["name"].title())
        if seg["midroll_before"] and mr < 2 and t > 0:
            mr += 1
            md += [f"**[🟥 MID-ROLL {mr}]**", ""]
        for p in seg["paragraphs"]:
            c = p["card"]
            if c["kind"] != "none" and c["text"].strip():
                gn += 1
                name = f"{gn:02d}-{c['kind']}.png"
                props = {"kind": c["kind"], "text": c["text"].strip()}
                if c["kind"] == "fact":
                    props["verify"] = True
                if c["source"].strip():
                    props["source"] = c["source"].strip()
                items.append({"template": "card", "out": f"{slug_code}/{name}", "props": props})
                md += [f"**[G: {name}]**", ""]
            if p["pop"].strip():
                md += [f"**[T: Pop \"{p['pop'].strip().upper()[:60]}\"]**", ""]
            pts = [x.replace("|", "/").replace("]", ")").strip() for x in p["points"] if x.strip()][:4]
            md += [_clean_vo(p["text"]) + (f" [P: {' | '.join(pts)}]" if pts else ""), ""]
            t += len(p["text"].split()) / wpm * 60
        md += ["---", ""]

    md += ["## 2. Fact-Check Sheet", "", "| # | Claim | Source | ✓ |", "|---|-------|--------|---|"]
    md += [f"| {i} | {s['claim'].replace('|', '/')} | {s['source'].replace('|', '/')} {s['url']} | [ ] |"
           for i, s in enumerate(d["sources"], 1)]
    desc = [d["description"].strip(), "", "⏱️ CHAPTERS"] + [f"0:00 {c}" for c in chapters]
    desc += ["", "📚 SOURCES"] + [f"- {s['source']}: {s['url']}" for s in d["sources"] if s["url"]]
    desc += ["", " ".join("#" + re.sub(r"\W", "", x) for x in d["tags"][:3])]
    md += ["", "## 4. Description", "", "```", *desc, "```", "",
           f"**Pinned comment:** \"{d['pinned'].strip().strip(chr(34))}\"", "",
           f"**Tags:** {', '.join(d['tags'])}", "", "---", ""]

    for k, sh in enumerate(d["shorts"][:2]):
        sid = f"S-{s_num + k:02d}"
        md += [f"# {sid} — \"{sh['title']}\"", "", f"**Parent:** {ep_id}", f"**Title:** {sh['yt_title']}", "",
               "| # | Voiceover | Visual |", "|---|-----------|--------|"]
        md += [f"| {i} | \"{_clean_vo(ln)}\" | auto |" for i, ln in enumerate(sh["lines"], 1)]
        md += ["", f"**Pinned comment:** \"{sh['pinned'].strip().strip(chr(34))}\"", "", "---", ""]
        hook = sh["hook"].upper()
        if "*" not in hook:
            ws = hook.split()
            hook = " ".join(ws[:-2] + ["*" + " ".join(ws[-2:]) + "*"]) if len(ws) > 2 else f"*{hook}*"
        items.append({"template": "shorts-hook", "out": f"{slug_code}/{sid}-hook.png", "props": {"hook": hook}})
        items.append({"template": "shorts-ab", "out": f"{slug_code}/{sid}-ab.png", "props": {
            "question": sh["debate_question"], "a": sh["debate_a"].upper()[:14], "b": sh["debate_b"].upper()[:14]}})

    script = ROOT / "scripts" / f"{ep_id}_{slug}.md"
    script.write_text("\n".join(md), encoding="utf-8")
    job = ROOT / "graphics" / "jobs" / f"{slug_code}.json"
    job.write_text(json.dumps({"episode": f"{ep_id} {title} (auto-written)", "items": items}, indent=1, ensure_ascii=False),
                   encoding="utf-8")
    (ROOT / "broll" / f"{ep_id}.json").write_text(json.dumps(
        {"landscape": d["broll_landscape"][:14], "portrait": d["broll_portrait"][:8]}, indent=1), encoding="utf-8")
    (ROOT / "scripts" / ".auto").mkdir(exist_ok=True)
    (ROOT / "scripts" / ".auto" / f"{ep_id}.json").write_text(json.dumps(d, indent=1, ensure_ascii=False), encoding="utf-8")
    return ep_id, script


def make(cfg, idea, log=print):
    ep_num, s_num = next_ids()
    brief = research(cfg, idea, log)
    (ROOT / "scripts" / ".auto").mkdir(parents=True, exist_ok=True)
    (ROOT / "scripts" / ".auto" / f"LF-{ep_num:02d}_research.md").write_text(brief, encoding="utf-8")
    d = write(cfg, idea, brief, log)
    return render(d, ep_num, s_num, idea)
