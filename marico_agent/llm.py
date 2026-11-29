"""Optional LLM layer (conversational intelligence). OFF by default; the rule-based NLU always runs first.

Modes (env MARICO_LLM):  anthropic -> Claude via the Messages API (needs ANTHROPIC_API_KEY; model via MARICO_LLM_MODEL)
                         mock      -> offline stand-in used by tests
                         (unset)   -> disabled, pure rules
What the LLM may do: rewrite an utterance the rules cannot read into ONE short plain Hinglish/English sentence.
What it may NOT do (enforced in agent.py, not by the prompt): it never sees stock/prices, never calls tools, never confirms an order.
Its output is fed back through the same deterministic parser, so every guardrail (stock, MOQ, price, read-back, explicit yes) still applies.
In AWAIT_CONFIRM the LLM is bypassed entirely: only the rule-based explicit-yes detector can place an order."""
import os, json, urllib.request

SYSTEM = ("You clean up a noisy speech-to-text utterance from an Indian retailer on a sales call about Marico products. "
          "Rewrite it as ONE short sentence in simple Hinglish or English that keeps the exact meaning, product names and numbers. "
          "Never add products, quantities, prices or agreement that were not said. If it is unintelligible reply exactly UNCLEAR. Output only the sentence.")
MOCK_MAP = {"arre bhai samajh lo na": "haan", "jaisa pichhli baar": "haan", "wohi sab dena": "haan"}   # offline stand-in only

def mode(): return os.environ.get("MARICO_LLM", "").strip().lower()
def enabled(): return mode() in ("anthropic", "mock")

def _anthropic(text, lang, state, last_q):
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key: return None
    body = {"model": os.environ.get("MARICO_LLM_MODEL", "claude-sonnet-5-5"), "max_tokens": 120, "system": SYSTEM,
            "messages": [{"role": "user", "content": f"Agent last asked: {last_q!r}\nRetailer language: {lang}\nUtterance: {text!r}"}]}
    req = urllib.request.Request("https://api.anthropic.com/v1/messages", data=json.dumps(body).encode(), method="POST",
                                 headers={"x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=float(os.environ.get("MARICO_LLM_TIMEOUT", "4"))) as r:
        return json.loads(r.read())["content"][0]["text"]

def normalize(text, lang="hi", state="", last_q=""):
    """Return a cleaned sentence or None (disabled, failed, UNCLEAR, or implausible). Never raises."""
    try:
        out = MOCK_MAP.get(text.strip().lower()) if mode() == "mock" else _anthropic(text, lang, state, last_q) if mode() == "anthropic" else None
    except Exception:
        return None
    out = (out or "").strip().strip('"')
    if not out or out.upper().startswith("UNCLEAR") or len(out) > 200 or "\n" in out: return None
    return out
