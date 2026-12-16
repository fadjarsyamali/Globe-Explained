"""Narration with per-sentence timings (for syncing visuals) and a sentence cache."""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "voice"))
import make_voice  # noqa: E402

SR = 24000
G_SENT = 0.10
G_PARA = 0.35
G_SEG = 0.90
GAP_SHORT_LINE = 0.12
CACHE = ROOT / "voice" / "cache"


class Narrator:
    def __init__(self, voice, speed):
        self.voice, self.speed, self._tts = voice, speed, None
        CACHE.mkdir(parents=True, exist_ok=True)

    def say(self, text, speed=None):
        speed = speed or self.speed
        key = hashlib.sha1(f"kokoro-v1.0|{self.voice}|{speed}|{text}".encode()).hexdigest()[:20]
        f = CACHE / f"{key}.wav"
        if f.exists():
            a, _ = sf.read(f, dtype="float32")
            return a
        if self._tts is None:
            self._tts = make_voice.load_tts()
        lang = "en-gb" if self.voice.startswith("b") else "en-us"
        a, sr = self._tts.create(text, voice=self.voice, speed=speed, lang=lang)
        a = np.asarray(a, dtype="float32")
        sf.write(f, a, sr)
        return a


def _silence(sec):
    return np.zeros(int(SR * sec), dtype="float32")


def long_form(ep, narrator, out_dir):
    """Write <ID>_narration.wav + manifest with segment/paragraph/sentence timings."""
    out_dir.mkdir(parents=True, exist_ok=True)
    chunks, t = [], 0.0
    f = min(1.0, 1.05 / narrator.speed)  # faster read = proportionally shorter pauses
    GAP_SEGMENT, GAP_PARAGRAPH, GAP_SENTENCE = G_SEG * f, G_PARA * f, G_SENT * f
    man = {"segments": [], "paragraphs": [], "sentences": [], "midrolls": []}
    total_sents = sum(len(i["sentences"]) for s in ep["segments"] for i in s["items"] if i["kind"] == "para")
    done = 0
    for si, seg in enumerate(ep["segments"]):
        if si:
            chunks.append(_silence(GAP_SEGMENT)); t += GAP_SEGMENT
        man["segments"].append({"name": seg["name"], "start": t})
        pending = {"g": [], "v": [], "t": [], "p": []}
        first_para = True
        for item in seg["items"]:
            if item["kind"] == "cue":
                for k in ("g", "v", "t", "p"):
                    pending[k] += item[k]
                if item["midroll"]:
                    man["midrolls"].append(t)
                continue
            if not first_para:
                chunks.append(_silence(GAP_PARAGRAPH)); t += GAP_PARAGRAPH
            first_para = False
            p = {"segment": si, "start": t, "cues": pending, "sentences": []}
            pending = {"g": [], "v": [], "t": [], "p": []}
            for k, sent in enumerate(item["sentences"]):
                if k:
                    chunks.append(_silence(GAP_SENTENCE)); t += GAP_SENTENCE
                a = narrator.say(sent)
                rec = {"text": sent, "display": item["display"][k], "start": t, "end": t + len(a) / SR}
                chunks.append(a); t = rec["end"]
                p["sentences"].append(len(man["sentences"]))
                man["sentences"].append(rec)
                done += 1
                print(f"\r  voice {done}/{total_sents} sentences", end="", flush=True)
            p["end"] = t
            man["paragraphs"].append(p)
        # cues after the last paragraph of a segment carry into the next one
        if any(pending.values()) and man["paragraphs"]:
            for k in ("g", "v", "t", "p"):
                man["paragraphs"][-1]["cues"][k] += pending[k]
    print()
    man["duration"] = t
    wav = out_dir / f"{ep['id']}_narration.wav"
    sf.write(wav, np.concatenate(chunks), SR)
    (out_dir / "manifest.json").write_text(json.dumps(man, indent=1), encoding="utf-8")
    return wav, man


def short(sh, narrator, speed, out_dir):
    chunks, t, lines = [], 0.0, []
    for i, text in enumerate(sh["lines"]):
        if i:
            chunks.append(_silence(GAP_SHORT_LINE)); t += GAP_SHORT_LINE
        a = narrator.say(text, speed)
        lines.append({"text": text, "display": sh["display"][i], "start": t, "end": t + len(a) / SR})
        chunks.append(a); t = lines[-1]["end"]
    wav = out_dir / f"{sh['id']}_narration.wav"
    sf.write(wav, np.concatenate(chunks), SR)
    return wav, {"lines": lines, "duration": t}
