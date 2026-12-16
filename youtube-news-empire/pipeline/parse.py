"""Read a Red Ticker script (.md) into a structure the pipeline can use."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "voice"))
from make_voice import clean, TAG  # noqa: E402  (same text cleaning as the standalone voice tool)


def display(line):
    """Text for the screen/subtitles: tags and markdown removed, no pronunciation tricks."""
    line = TAG.sub("", line)
    line = re.sub(r"\*+", "", line).replace("“", '"').replace("”", '"').replace("’", "'")
    return re.sub(r"\s+", " ", line).strip()

PNG = re.compile(r"[\w.-]+\.png")


def _cue_from(raw):
    """Pull [G:]/[V:]/[T:]/mid-roll info out of a raw script line."""
    cue = {"g": [], "v": [], "t": [], "p": [], "midroll": "MID-ROLL" in raw}
    for m in re.finditer(r"\[P:\s*([^\]]+)\]", raw):
        cue["p"] += [x.strip() for x in m.group(1).split(" | ") if x.strip()]
    for m in re.finditer(r"\[G:\s*([^\]]+)\]", raw):
        cue["g"] += PNG.findall(m.group(1))
    for m in re.finditer(r"\[V:\s*([^\]]+)\]", raw):
        cue["v"].append(m.group(1).strip())
    for m in re.finditer(r"\[T:\s*([^\]]+)\]", raw):
        q = re.search(r"[\"“]([^\"”]{2,80})[\"”]", m.group(1))
        if q:
            cue["t"].append(q.group(1))
    return cue if (cue["g"] or cue["v"] or cue["t"] or cue["p"] or cue["midroll"]) else None


def split_sentences(text):
    parts = re.split(r"(?<=[.!?…])\s+(?=[A-Z\"“'(…])", text)
    return [p.strip() for p in parts if p.strip()]


def parse_script(path, pron):
    md = Path(path).read_text(encoding="utf-8")
    lines = md.splitlines()
    head = re.match(r"#\s*([A-Z]+-\d+)\s*[—-]\s*(.+)", lines[0])
    ep = {
        "id": head.group(1) if head else Path(path).stem.split("_")[0],
        "heading": head.group(2).strip() if head else "",
        "series": "", "title": "", "segments": [], "shorts": [],
        "description": "", "pinned": "",
    }
    m = re.search(r"\*\*Series:\*\*\s*([^·\n]+)", md)
    ep["series"] = m.group(1).strip() if m else "RED TICKER"
    m = re.search(r"^\d+\.\s+\*\*(.+?)\*\*\s*←\s*primary", md, re.M)
    ep["title"] = m.group(1).strip() if m else ep["heading"]
    m = re.search(r"## 4\. Description\s*```\s*\n(.*?)```", md, re.S)
    ep["description"] = m.group(1).rstrip() if m else ""
    m = re.search(r"^\*\*Pinned comment:\*\*\s*(.+)$", md, re.M)
    ep["pinned"] = m.group(1).strip().strip('"') if m else ""

    in_script, seg, short = False, None, None
    for ln_no, raw in enumerate(lines):
        s = raw.strip()
        if s.startswith("## 1. Script"):
            in_script = True
            continue
        if in_script and s.startswith("## ") and not s.startswith("## 1."):
            in_script = False
        sm = re.match(r"^#\s+(S-\d+)\s*[—-]\s*(.+)", s)
        if sm:
            short = {"id": sm.group(1), "title": sm.group(2).strip().strip('"“”'), "lines": [], "display": [], "pinned": ""}
            ep["shorts"].append(short)
            in_script = False
            continue
        if in_script:
            h = re.match(r"^###\s*\[[\d:]+\]\s*(.+?)(?:\s+\*\(.*\)\*)?$", s)
            if h:
                seg = {"name": h.group(1).strip(), "items": []}
                ep["segments"].append(seg)
                continue
            if seg is None or not s or s.startswith(("|", ">", "---", "#")):
                continue
            cue = _cue_from(s)
            if cue:
                seg["items"].append({"kind": "cue", **cue})
            if s.startswith("**["):
                continue
            text = clean(s, pron)
            if text:
                sents, shown = split_sentences(text), split_sentences(display(s))
                if len(shown) != len(sents):
                    shown = sents
                seg["items"].append({"kind": "para", "text": text, "sentences": sents, "display": shown, "line": ln_no})
        elif short:
            if s.startswith("**Title:**"):
                short["yt_title"] = s.replace("**Title:**", "").strip()
            if s.startswith("**Pinned comment:**"):
                short["pinned"] = s.replace("**Pinned comment:**", "").strip().strip('"')
            if s.startswith("|"):
                cells = [c.strip() for c in s.strip("|").split("|")]
                if len(cells) >= 2 and re.match(r"^[\d.]+$", cells[0]):
                    vo = cells[1]
                    if vo.startswith("*[") or not vo:
                        continue
                    text = clean(vo.strip('"'), pron).strip('"')
                    if text:
                        short["lines"].append(text)
                        short["display"].append(display(vo.strip('"')).strip('"'))
    ep["segments"] = [x for x in ep["segments"] if any(i["kind"] == "para" for i in x["items"])]
    ep["shorts"] = [x for x in ep["shorts"] if x["lines"]]
    return ep
