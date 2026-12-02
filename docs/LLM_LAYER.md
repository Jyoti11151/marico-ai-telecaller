# LLM layer: what it does, what it cannot do

Off by default (`MARICO_LLM` unset = pure rules). `MARICO_LLM=anthropic` + `ANTHROPIC_API_KEY` turns on Claude (model `MARICO_LLM_MODEL`, default `claude-haiku-5-5` for latency). `MARICO_LLM=mock` is an offline stand-in used by the tests.

## Three jobs
| Job | Where | What the LLM does | How it is fenced |
|---|---|---|---|
| Understand | `agent.handle` / `_rescue` | Restates speech the rules cannot read as one plain sentence (temperature 0) | The sentence goes back through the **same rule parser**. Skipped at confirmation and for low-confidence audio. |
| Speak | `agent._speak` | Makes a rule-built reply sound natural, and writes it in the retailer's language (Tamil, Telugu, Gujarati, ... where templates only exist in English) | `llm.faithful()` must accept it: identical numbers, product/brand names kept in Latin letters, same question shape, no invented discount/scheme/credit/URL, bounded length. Otherwise the template is spoken. |
| Hand over | `server.finish` -> `llm.summarize` | Post-call note for the sales rep: summary, sentiment, intent, follow-up, risk flags | Strict JSON validation; facts win over prose (an order cannot be turned into "decline"); rule-based fallback. |

## Never rephrased (PROTECTED_KEYS in `agent.py`)
Greeting and recording disclosure, identity check, order read-back, confirmation, price quotes, discount deflection, complaint/human hand-over, repeated-failure escalation, do-not-call acknowledgement. `tests/test_llm.py` unprotects each key in turn (mutation check) and fails if the behaviour changes.

## What it cannot do
- Decide stock, price, MOQ, eligibility or call priority (all in `recommend.py` / the tool layer).
- Place or change an order: `tool_finalize` is only reachable from AWAIT_CONFIRM, and the LLM is bypassed there. A prompt-injected utterance can at worst become a "haan" that moves the call to the read-back, which still needs a rule-detected yes.
- See stock levels or prices (they are not in any prompt).

## Operational guards
Timeouts (2.5-4 s) with silent fallback; circuit breaker (3 failures -> 60 s off); hourly cap `MARICO_LLM_HOURLY_CAP` (default 400) so a public demo cannot run up a bill; per-call cap `LLM_MAX_CALLS_PER_SESSION` (24); the parameter `temperature` is dropped automatically if a model rejects it. `GET /api/status` shows mode, model, whether a key is configured, and counters.

## Honest status
Offline guardrail tests pass (35 LLM tests, 37 scenarios, 22 platform tests). The live Anthropic call path is written but can only be exercised once an API key is set on the server; until then the app runs in rules mode and the demo page says so.
