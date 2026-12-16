#!/usr/bin/env python3
"""Red Ticker free voiceover generator (Kokoro TTS, Apache-2.0: free for commercial use).

Reads a Red Ticker script (.md), pulls out only the narration (skipping [G:]/[V:]/[S:]/[T:]
cues, tables of facts, etc.) and renders WAV files per segment, a full long-form track,
and each Short.

  python make_voice.py ../scripts/LF-01_buy_borrow_die.md
  python make_voice.py ../scripts/LF-01_buy_borrow_die.md --voice bm_george --speed 1.0
  python make_voice.py ../scripts/LF-01_buy_borrow_die.md --text-only    # just show the narration
  python make_voice.py --samples                                         # audition voices

The model (~340 MB) downloads automatically on first run into voice/models/.
"""
import argparse
import json
import re
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODELS = HERE / "models"
OUT = HERE / "out"
MODEL_URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
MODEL_FILES = ["kokoro-v1.0.onnx", "voices-v1.0.bin"]
SAMPLE_TEXT = ("In 2007, one of the richest people on the planet paid zero dollars in federal income tax. "
               "He didn't break any law. That's what makes it interesting. This is Red Ticker. "
               "The headline is just the beginning.")
SAMPLE_VOICES = ["am_michael", "am_fenrir", "am_onyx", "am_eric", "bm_george", "bm_daniel", "af_heart", "bf_emma"]

PAUSE_PARAGRAPH = 0.35  # seconds of silence between paragraphs
PAUSE_SEGMENT = 0.9     # between script segments in the full track
PAUSE_SHORT_LINE = 0.12  # between lines of a Short (Shorts are fast)


# ---------------------------------------------------------------- text extraction

TAG = re.compile(r"\*\*\[.*?\]\*\*|\[(?:VERIFY|S:|G:|T:|V:|P:)[^\]]*\]")


def clean(line, pron):
    line = TAG.sub("", line)
    line = re.sub(r"\*+", "", line)          # bold / italics markers
    line = line.replace("“", '"').replace("”", '"').replace("’", "'")
    line = re.sub(r"\b(20[1-9]\d)\b", lambda m: f"{m.group(1)[:2]} {m.group(1)[2:]}", line)  # 2014 -> "20 14" = twenty fourteen
    # The letter "A" as an answer choice ("Comment A", "A or B", "Scenario A") -> say "ay" (spelled "eigh" for the TTS), not "uh".
    line = re.sub(r"\b((?:[Cc]omment|[Ss]cenario|[Tt]eam|[Oo]ption) )A\b", r"\1eigh", line)
    line = re.sub(r"\bA(?= or B\b)", "eigh", line)
    for word, say in pron.items():
        if word.startswith("_"):
            continue
        line = re.sub(rf"(?<!\w){re.escape(word)}(?!\w)", say, line)
    return re.sub(r"\s+", " ", line).strip()


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def extract(md_text, pron):
    """Return (episode_id, [(segment_name, [paragraphs])], [(short_id, [lines])])."""
    lines = md_text.splitlines()
    ep = re.match(r"#\s*([A-Z]+-\d+)", lines[0]) if lines else None
    episode = ep.group(1) if ep else "EP"

    segments, shorts = [], []
    in_script = False
    cur = None
    short = None
    for raw in lines:
        s = raw.strip()
        if s.startswith("## 1. Script"):
            in_script = True
            continue
        if in_script and s.startswith("## ") and not s.startswith("## 1."):
            in_script = False
        m = re.match(r"^#\s+(S-\d+)", s)
        if m:
            short = (m.group(1), [])
            shorts.append(short)
            continue
        if in_script:
            h = re.match(r"^###\s*\[[\d:]+\]\s*(.+?)(?:\s+\*\(.*\)\*)?$", s)
            if h:
                cur = (slug(h.group(1)), [])
                segments.append(cur)
                continue
            if cur is None or not s or s.startswith(("**[", "|", ">", "---", "#")):
                continue
            text = clean(s, pron)
            if text:
                cur[1].append(text)
        elif short and s.startswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            if len(cells) >= 2 and re.match(r"^[\d.]+$", cells[0]):
                vo = cells[1]
                if vo.startswith("*[") or not vo:
                    continue
                text = clean(vo.strip('"'), pron).strip('"')
                if text:
                    short[1].append(text)
    return episode, [x for x in segments if x[1]], [x for x in shorts if x[1]]


# ---------------------------------------------------------------- audio

def ensure_models():
    MODELS.mkdir(exist_ok=True)
    for f in MODEL_FILES:
        p = MODELS / f
        if p.exists() and p.stat().st_size > 1_000_000:
            continue
        print(f"Downloading {f} (first run only)…")
        tmp = p.with_suffix(".part")
        urllib.request.urlretrieve(MODEL_URL + f, tmp)
        tmp.rename(p)


def load_tts():
    try:
        from kokoro_onnx import Kokoro
    except ImportError:
        sys.exit("Missing packages. Run:  pip install -r requirements.txt")
    ensure_models()
    return Kokoro(str(MODELS / MODEL_FILES[0]), str(MODELS / MODEL_FILES[1]))


def speak(tts, parts, voice, speed, pause):
    import numpy as np
    lang = "en-gb" if voice.startswith("b") else "en-us"
    chunks, sr = [], 24000
    for i, text in enumerate(parts):
        audio, sr = tts.create(text, voice=voice, speed=speed, lang=lang)
        chunks.append(audio)
        if i < len(parts) - 1:
            chunks.append(np.zeros(int(sr * pause), dtype=audio.dtype))
    return np.concatenate(chunks), sr


def write(path, audio, sr):
    import soundfile as sf
    path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(path, audio, sr)
    print(f"  ✓ {path.relative_to(HERE)}  ({len(audio) / sr:.1f} s)")


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("script", nargs="?", help="path to a scripts/*.md file")
    ap.add_argument("--voice", default="am_michael", help="Kokoro voice (default am_michael). See --samples")
    ap.add_argument("--speed", type=float, default=1.05, help="1.0 = normal; 1.05 suits long-form, 1.12 suits Shorts")
    ap.add_argument("--shorts-speed", type=float, default=1.12)
    ap.add_argument("--text-only", action="store_true", help="print the narration and exit (no audio)")
    ap.add_argument("--samples", action="store_true", help="render the same lines in several voices to choose from")
    a = ap.parse_args()

    pron = json.loads((HERE / "pronunciation.json").read_text(encoding="utf-8"))

    if a.samples:
        tts = load_tts()
        print("Rendering voice samples…")
        for v in SAMPLE_VOICES:
            audio, sr = speak(tts, [clean(SAMPLE_TEXT, pron)], v, a.speed, 0)
            write(OUT / "samples" / f"sample_{v}.wav", audio, sr)
        print("\nListen to out/samples/ and pick one. Then always use that voice: --voice <name>")
        return

    if not a.script:
        ap.error("give a script path, or use --samples")
    episode, segments, shorts = extract(Path(a.script).read_text(encoding="utf-8"), pron)
    words = sum(len(p.split()) for _, ps in segments for p in ps)
    print(f"{episode}: {len(segments)} segments, {words} words of narration, {len(shorts)} Shorts")

    if a.text_only:
        for name, paras in segments:
            print(f"\n=== {name} ===\n" + "\n".join(paras))
        for sid, ls in shorts:
            print(f"\n=== {sid} ===\n" + "\n".join(ls))
        return

    import numpy as np
    tts = load_tts()
    folder = OUT / episode
    full, sr = [], 24000
    for i, (name, paras) in enumerate(segments, 1):
        audio, sr = speak(tts, paras, a.voice, a.speed, PAUSE_PARAGRAPH)
        write(folder / f"{episode}_{i:02d}_{name}.wav", audio, sr)
        full += [audio, np.zeros(int(sr * PAUSE_SEGMENT), dtype=audio.dtype)]
    if full:
        write(folder / f"{episode}_FULL.wav", np.concatenate(full[:-1]), sr)
    for sid, ls in shorts:
        audio, sr = speak(tts, ls, a.voice, a.shorts_speed, PAUSE_SHORT_LINE)
        write(folder / f"{sid}.wav", audio, sr)
    print(f"\nDone. Drop the files from out/{episode}/ into CapCut (track A1).")


if __name__ == "__main__":
    main()
