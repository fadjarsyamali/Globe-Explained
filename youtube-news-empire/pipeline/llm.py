"""Claude API helper for the autopilot (trend ranking, research, script writing).

Backends: Google Gemini (gemini_key.txt) or Claude. Claude credentials, first match wins:
  1. youtube-news-empire/anthropic_key.txt (one line, git-ignored)
  2. ANTHROPIC_API_KEY environment variable, or an `ant auth login` profile
"""
import json
from pathlib import Path

try:
    import anthropic
except ImportError:  # only needed for the Claude backend
    anthropic = None

from . import gemini

ROOT = Path(__file__).resolve().parent.parent
MODEL = "claude-opus-5-5"
FALLBACK_BETA = "server-side-fallback-2026-07-01"


class LLMError(RuntimeError):
    pass


def client():
    f = ROOT / "anthropic_key.txt"
    if f.exists():
        key = f.read_text(encoding="utf-8-sig").strip().strip('"').strip("'")
        if key:
            return anthropic.Anthropic(api_key=key)
    return anthropic.Anthropic()


def provider():
    """'gemini' if a Gemini key is set up, else 'claude'. Override with "llm" in autopilot_config.json."""
    try:
        cfg = json.loads((ROOT / "autopilot_config.json").read_text(encoding="utf-8"))
    except Exception:
        cfg = {}
    choice = cfg.get("llm", "auto")
    if choice == "auto":
        choice = "gemini" if gemini.key() else "claude"
    return choice, cfg


def ask(system, prompt, schema=None, web_search=False, effort="high", max_tokens=64000, model=None, log=print):
    which, cfg = provider()
    if which == "gemini":
        try:
            return gemini.ask(system, prompt, schema, web_search, effort, max_tokens,
                              model or cfg.get("gemini_model", "auto"), log)
        except gemini.GeminiError as e:
            raise LLMError(str(e))
    if anthropic is None:
        raise LLMError("No AI key set up. Put a Gemini key in gemini_key.txt (or install anthropic for Claude).")
    return ask_claude(system, prompt, schema, web_search, effort, max_tokens, model or MODEL, log)


def ask_claude(system, prompt, schema=None, web_search=False, effort="high", max_tokens=64000, model=MODEL, log=print):
    """One task for Claude. Returns text, or a parsed dict when `schema` is given.

    Streams (long outputs), uses adaptive thinking (always on for this model) with an explicit
    effort, and server-side refusal fallbacks. With web_search, Claude researches on the live web.
    """
    c = client()
    messages = [{"role": "user", "content": prompt}]
    cfg = {"effort": effort}
    if schema:
        cfg["format"] = {"type": "json_schema", "schema": schema}
    kwargs = dict(model=model, max_tokens=max_tokens, system=system, output_config=cfg,
                  betas=[FALLBACK_BETA], fallbacks="default")
    if web_search:
        kwargs["tools"] = [{"type": "web_search_20260318", "name": "web_search", "max_uses": 15}]
    usage_in = usage_out = 0
    for _ in range(6):  # server tools can pause a long turn; resume it
        try:
            with c.beta.messages.stream(messages=messages, **kwargs) as stream:
                msg = stream.get_final_message()
        except TypeError as e:  # no credentials found at all
            if "authentication" not in str(e).lower():
                raise
            raise LLMError("No Claude API credentials. Put your key in anthropic_key.txt "
                           "(or run `ant auth login`, or set ANTHROPIC_API_KEY).")
        except anthropic.AuthenticationError:
            raise LLMError("Claude API key missing or invalid. Put your key in anthropic_key.txt "
                           "(or run `ant auth login`, or set ANTHROPIC_API_KEY).")
        except anthropic.PermissionDeniedError as e:
            raise LLMError(f"The API key lacks permission: {e.message}")
        except anthropic.RateLimitError:
            raise LLMError("Claude API rate limit reached even after retries. Try again in a few minutes.")
        except anthropic.APIConnectionError:
            raise LLMError("No connection to the Claude API. Check your internet connection.")
        except anthropic.APIStatusError as e:
            raise LLMError(f"Claude API error {e.status_code}: {e.message}")
        usage_in += msg.usage.input_tokens
        usage_out += msg.usage.output_tokens
        if msg.stop_reason == "pause_turn":
            messages = messages + [{"role": "assistant", "content": msg.content}]
            continue
        break
    log(f"    (Claude: {usage_in:,} tokens in, {usage_out:,} out)")
    if msg.stop_reason == "refusal":
        why = getattr(msg.stop_details, "explanation", None) if msg.stop_details else None
        raise LLMError(f"Claude declined this request{': ' + why if why else ''}. Pick another topic.")
    if msg.stop_reason == "max_tokens":
        raise LLMError("Claude's answer was cut off (max_tokens). Try again.")
    text = "".join(b.text for b in msg.content if b.type == "text").strip()
    if not schema:
        return text
    try:
        return json.loads(text)
    except json.JSONDecodeError as e:
        raise LLMError(f"Claude returned JSON that does not parse: {e}")
