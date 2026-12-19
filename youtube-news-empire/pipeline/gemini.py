"""Google Gemini backend (API key from aistudio.google.com, free tier available).

Key: youtube-news-empire/gemini_key.txt (one line, git-ignored) or the GEMINI_API_KEY environment variable.
Model: "gemini_model" in autopilot_config.json ("auto" picks the newest Flash model your key can use).
"""
import json
import os
import re
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://generativelanguage.googleapis.com/v1beta"
_model_cache = {}


class GeminiError(RuntimeError):
    pass


def key():
    f = ROOT / "gemini_key.txt"
    if f.exists():
        k = f.read_text(encoding="utf-8-sig").strip().strip('"').strip("'")
        if k.lower().startswith("key="):
            k = k[4:].strip()
        if k:
            return k
    return os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")


def _call(method, path, body=None, timeout=600):
    req = urllib.request.Request(BASE + path, method=method,
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={"x-goog-api-key": key(), "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def _err(e):
    try:
        return json.loads(e.read().decode("utf-8")).get("error", {}).get("message", "")
    except Exception:
        return ""


def _version(name):
    m = re.search(r"gemini-(\d+(?:\.\d+)?)", name)
    return float(m.group(1)) if m else 0.0


def pick_model(pref="auto"):
    """'auto'/'flash'/'pro' -> the newest matching model this key can use; anything else is used as-is."""
    if pref not in ("auto", "flash", "pro"):
        return pref
    if pref in _model_cache:
        return _model_cache[pref]
    try:
        names, token = [], ""
        while True:
            data = _call("GET", "/models?pageSize=200" + (f"&pageToken={token}" if token else ""), timeout=60)
            for m in data.get("models", []):
                if "generateContent" in m.get("supportedGenerationMethods", []):
                    names.append(m["name"].split("/", 1)[1])
            token = data.get("nextPageToken")
            if not token:
                break
    except urllib.error.HTTPError as e:
        raise GeminiError(f"Gemini rejected the key (HTTP {e.code}): {_err(e) or e.reason}")
    want = "pro" if pref == "pro" else "flash"
    bad = ("tts", "image", "audio", "live", "embed", "lite", "exp", "learnlm", "robotics", "computer", "native", "8b")
    good = [n for n in names if n.startswith("gemini-") and want in n and not any(b in n for b in bad)]
    if not good:
        good = [n for n in names if n.startswith("gemini-") and not any(b in n for b in bad)]
    if not good:
        raise GeminiError("No usable Gemini model found for this key.")
    # stable before preview (steadier free quota), then newest version, then the plain alias
    good.sort(key=lambda n: ("preview" not in n, _version(n), -len(n)), reverse=True)
    _model_cache[pref] = good[0]
    return good[0]


def _openapi(schema):
    """JSON Schema -> Gemini's older OpenAPI-style responseSchema (fallback for models without responseJsonSchema)."""
    if isinstance(schema, dict):
        out = {}
        for k, v in schema.items():
            if k == "additionalProperties":
                continue
            if k == "type" and isinstance(v, str):
                out[k] = v.upper()
            else:
                out[k] = _openapi(v) if isinstance(v, (dict, list)) and k != "required" and k != "enum" else v
        if "properties" in out:
            out["propertyOrdering"] = list(schema["properties"].keys())
        return out
    if isinstance(schema, list):
        return [_openapi(x) for x in schema]
    return schema


def ask(system, prompt, schema=None, web_search=False, effort="high", max_tokens=64000, model="auto", log=print):
    if not key():
        raise GeminiError("No Gemini key. Put your Google AI Studio key in gemini_key.txt (see 09_autopilot.md).")
    name = pick_model(model)
    gen = {"maxOutputTokens": min(max_tokens, 65536), "temperature": 0.7}
    if schema:
        gen["responseMimeType"] = "application/json"
        gen["responseJsonSchema"] = schema
    body = {"systemInstruction": {"parts": [{"text": system}]},
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": gen}
    if web_search:
        body["tools"] = [{"google_search": {}}]
    data, tried_old_schema = None, False
    for attempt in range(6):
        try:
            data = _call("POST", f"/models/{name}:generateContent", body)
            break
        except urllib.error.HTTPError as e:
            msg = _err(e)
            if e.code == 400 and schema and not tried_old_schema and "responseJsonSchema" in json.dumps(gen) \
                    and ("json_schema" in msg.lower() or "responsejsonschema" in msg.lower() or "unknown name" in msg.lower()):
                gen.pop("responseJsonSchema")
                gen["responseSchema"] = _openapi(schema)
                tried_old_schema = True
                continue
            if e.code in (429, 500, 503) and attempt < 5:
                wait = 20 * (attempt + 1)
                log(f"    (Gemini busy or rate-limited, HTTP {e.code}; waiting {wait}s)")
                time.sleep(wait)
                continue
            if e.code in (400, 403) and "api key" in msg.lower():
                raise GeminiError(f"Gemini key problem: {msg}")
            raise GeminiError(f"Gemini error HTTP {e.code} ({name}): {msg or e.reason}")
        except urllib.error.URLError as e:
            if attempt < 5:
                time.sleep(10)
                continue
            raise GeminiError(f"No connection to Gemini: {e.reason}")
    if data is None:
        raise GeminiError("Gemini did not answer after several tries. Try again later.")
    u = data.get("usageMetadata", {})
    log(f"    ({name}: {u.get('promptTokenCount', 0):,} tokens in, {u.get('candidatesTokenCount', 0):,} out)")
    cands = data.get("candidates") or []
    if not cands:
        why = data.get("promptFeedback", {}).get("blockReason", "no answer")
        raise GeminiError(f"Gemini returned nothing ({why}). Pick another topic.")
    c = cands[0]
    reason = c.get("finishReason", "")
    if reason in ("SAFETY", "RECITATION", "PROHIBITED_CONTENT", "BLOCKLIST", "SPII"):
        raise GeminiError(f"Gemini blocked the answer ({reason}). Pick another topic.")
    if reason == "MAX_TOKENS":
        raise GeminiError("Gemini's answer was cut off (too long). Try again.")
    text = "".join(p.get("text", "") for p in c.get("content", {}).get("parts", []) if not p.get("thought")).strip()
    if web_search:
        chunks = c.get("groundingMetadata", {}).get("groundingChunks", [])
        links = [f"- {ch['web'].get('title', '')}: {ch['web'].get('uri', '')}" for ch in chunks if ch.get("web")]
        if links:
            text += "\n\nSearch results used:\n" + "\n".join(dict.fromkeys(links))
    if not schema:
        return text
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text)
    try:
        return json.loads(text)
    except json.JSONDecodeError as e:
        raise GeminiError(f"Gemini returned JSON that does not parse: {e}")
