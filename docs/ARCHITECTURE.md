# Architecture

## Prototype (this repo)
```
 Browser mic/speaker (Web Speech API)  or  terminal / scripted tests
              |  text + ASR confidence
              v
   server.py  ->  CallSession (agent.py)  : state machine + guardrails
                     |-- nlu.py        language id, yes/no, intents, SKU + quantity parsing (Hinglish/English/native yes-no)
                     |-- i18n.py       reply templates (hi, en full; 9 more languages core native-script lines)
                     |-- recommend.py  basket, qty sizing, substitutes, cross-sell, call priority
                     |-- tool layer    check_inventory, set_line, compute_order_value, finalize_order,
                     |                 create_callback_task, escalate_to_human, flag_do_not_call, log_market_insight
                     v
   data.py  <- Marico_Synthetic_Data.xlsx   (production: DMS / SFA / inventory APIs)
              |
              v
   outputs: orders.json/csv, call_log.jsonl, callbacks.csv, escalations.csv, dnc_flags.csv, market_insights.csv
```
States: GREETING -> DISCOVERY / OFFER_BASKET -> CLARIFY -> CROSS -> AWAIT_CONFIRM -> END, with interrupts for callback, escalation, DNC, wrong person.

**Honest scope note:** the prototype's NLU/NLG is rule-based (deterministic, testable, no API keys). The tool layer, state machine and guardrails are exactly what an LLM would call in production; the LLM replaces `nlu.py` + `i18n.py` (understanding colloquial speech, native-language generation), not the business rules. Browser speech APIs stand in for telephony STT/TTS.

## Production stack (proposed)
| Layer | Choice (swappable) | Why |
|---|---|---|
| Telephony | Indian CPaaS (Exotel / Ozonetel / Plivo) with SIP + DND scrub | outbound India, compliance, regional numbers |
| STT | Streaming Indic ASR (e.g. Sarvam / Google / Azure / Deepgram) with shop-noise tuning | 10 languages + code-mixing |
| LLM | Small fast model for the happy path, larger model for exceptions (routing); tool-calling over the tool layer | cost + latency |
| TTS | Streaming Indic neural voices, one persona per language | natural, <300 ms first audio |
| Orchestrator | Stateless workers + Redis session state; idempotent order POST | horizontal scale, retry-safe |
| Data | Catalogue/price cached in memory; live stock via DMS API with TTL; Postgres for calls/orders | stock freshness |
| Quality | Transcript store, 2-5% human QA sample, LLM-as-judge, red-team suite = the 37 scenarios | accuracy >= 99% gate |
| Integration | Order JSON -> DMS/SFA webhook; callbacks -> sales-rep app; insights -> CRM | closes the loop |

Latency budget per turn (target < 1.2 s): ASR endpointing 250 ms + LLM 450 ms + TTS first byte 250 ms + network 200 ms. Barge-in supported by streaming TTS cancel.

## Scale to 5 lakh outlets/day (peak)
Sized in `Scale_5L_per_day` of the business case: ~3,400 concurrent lines at the 17:00-19:00 peak (40% of retailers prefer that window - from the dataset), ~220 escalation agents on a peak day. Levers: carrier/vendor multi-sourcing with failover, per-vendor rate limits, regional deployment, deterministic fast-path for repeat orders (shorter calls), prompt/catalogue caching, call-window smoothing (pre-book callbacks), autoscaled workers, SLOs: 99.5% availability, order accuracy >= 99%.

## Roadmap
0. Prototype (done) -> 1. 500-outlet shadow mode (human listens, AI drafts) -> 2. 10k outlets, 2-3 states, live DMS + A/B vs control -> 3. national ramp. Gates: accuracy >= 99%, opt-out < 2%, incrementality above break-even (see model).
Compliance: TRAI/DND scrubbing, call-recording consent line (already in greeting), DPDP Act data handling, retention policy, audit log of every order and its confirmation utterance.

## Integrated platform (added in v2) - what is built vs simulated

| Brief tool category | Module | Status |
|---|---|---|
| LLM for conversational intelligence | `marico_agent/llm.py`, hook in `agent.handle` | Built. `MARICO_LLM=anthropic` + `ANTHROPIC_API_KEY` enables Claude to rewrite speech the rules cannot read into one plain sentence, which is re-parsed by the same deterministic NLU. Offline `mock` mode is tested; the live API call is implemented but was **not exercised** (no key in the build environment). The LLM never sees stock/prices, never calls tools, and is **bypassed in AWAIT_CONFIRM** so only the rule-based explicit yes can place an order. |
| STT / TTS | `web/index.html` (Web Speech API); `/telephony/voice` (`<Gather input="speech">`, `<Say>`) | Browser demo built. Carrier-side speech is delegated to the voice platform. |
| Voice AI platform / telephony API | `marico_agent/telephony.py`, `POST /telephony/voice?rid=R005` | Twilio-style TwiML adapter, unit-tested with simulated webhooks. **No live carrier connected.** Exotel/Plivo/Knowlarity use the same pattern. |
| Python | whole repo | Built (stdlib server; pandas/openpyxl for data and model). |
| Excel / CSV / lightweight DB | input workbook, `outputs/*.csv`, `marico_agent/db.py` (SQLite `outputs/marico.db`) | Built. Tables: calls, orders, order_lines, callbacks, escalations, outbox. |
| APIs for order capture and integration | `server.py`, `ordersvc.py`, `integrations.py` | Built. `POST /api/orders` (validated: stock, MOQ, billing price, do-not-call), `GET /api/orders[/id]`, `/api/calls`, `/api/callbacks`, `/api/escalations`, `POST /mock/dms/orders` (idempotent), `POST /api/dms/retry`. Set `DMS_URL` to push to a real distributor system with an `Idempotency-Key` header; failures stay in the outbox for retry. The DMS here is a **mock**. |
| Dashboard | `web/dashboard.html` at `/dashboard`; static snapshot `outputs/dashboard.html` (`python tools/build_dashboard.py`) | Built. Live KPIs from SQLite, commercial model, Monte Carlo risk, ranked call list. |

Order flow: call ends CONFIRMED -> `finish()` -> SQLite (call + order + lines) -> DMS push (idempotent) -> dashboard.

## LLM layer (v3)
`marico_agent/llm.py` adds three validated LLM jobs on top of the rule engine - understand unreadable speech, phrase replies naturally and in the retailer's language, write the post-call handover note. Protected turns (disclosure, read-back, confirmation, prices, discounts, escalation, DNC) are never rephrased and the LLM is bypassed at confirmation. Full contract, guards and test strategy: `docs/LLM_LAYER.md`.
