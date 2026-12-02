# Marico x IIT Madras: AI-Powered General Trade Telecalling (candidate submission)

[![Live demo](https://img.shields.io/badge/LIVE%20DEMO-marico--ai--telecaller.onrender.com-0b6e4f?style=for-the-badge)](https://marico-ai-telecaller.onrender.com/)
Jyoti Ranjan Sethi (MA25M013), IIT Madras. Submission map, as the brief requests:

| Required item | Where |
|---|---|
| Solution presentation, max 5 slides (architecture, technology stack, key integrations) | `submission/01_Solution_Presentation.pptx` / `.pdf` |
| Scalability approach, 2-3 slides (pilot to 5 lakh retailers, geographies, languages) | `submission/02_Scalability_Approach.pptx` / `.pdf` |
| GitHub repository: working prototype and source code | this repository (`server.py`, `marico_agent/`, `web/`, `tests/`) |
| Supporting (optional): detailed business case | `Marico_AI_Telecalling_Deck.pptx` (23 slides), `outputs/Marico_AI_Telecalling_Business_Case.xlsx`, `docs/` |

Quick start: `pip install -r requirements.txt && python server.py` then open http://localhost:8000 (voice demo, use Chrome) and http://localhost:8000/dashboard.

---

> ## 🔴 LIVE DEMO: **[https://marico-ai-telecaller.onrender.com](https://marico-ai-telecaller.onrender.com/)**
> Voice agent (open in **Chrome**, allow the microphone) | [Business dashboard](https://marico-ai-telecaller.onrender.com/dashboard)
> Free hosting: the first load after idle can take about 50 seconds. Redeploy your own copy in one click via [Render](https://render.com/deploy?repo=https://github.com/Jyoti11151/marico-ai-telecaller) (`render.yaml`).

---
# Marico AI Telecalling Agent - General Trade (prototype + business case)

Submission by **Jyoti Ranjan Sethi** (MA25M013, M.Tech Industrial Mathematics & Scientific Computing, IIT Madras) for the Marico x IIT Madras candidate challenge.

An AI sales agent that calls a retailer, verifies identity, speaks their language, recommends from purchase history and stock, captures quantities (incl. colloquial ones), reads the order back, gets explicit confirmation and emits a structured order. Synthetic data only; no real calls.

## Quick start
```bash
pip install -r requirements.txt
python run_demo.py R005 --sample       # the brief's Part D dialogue, end to end
python run_demo.py R039                # interactive: type the retailer's replies
python run_demo.py --calllist          # who to call first (ranked)
python server.py                       # browser voice demo -> http://localhost:8000
python tests/run_scenarios.py          # 19 Call_Scenarios + 6 surprise + Part D + 11 edge = 37 tests; rewrites outputs/
python tools/build_model.py && python tools/export_outputs.py   # rebuild business case (recalculate in LibreOffice/Excel)
python tools/monte_carlo.py            # 20,000-draw correlated Monte Carlo on the annual case + pilot power analysis
```
Try `R001` (Sharma Traders, the retailer in the brief's sample): it is **Do-Not-Call** in the data, so the agent refuses to dial.

## Layout
- `marico_agent/` - agent (state machine + guardrails), NLU, templates, recommender, data layer
- `tests/run_scenarios.py` - full scenario harness; results in `outputs/scenario_results.csv`, transcripts in `outputs/transcripts.md`
- `Marico_AI_Telecalling_Deck.pptx` - 22-slide formal submission deck (source: `deck/build_deck.js`)
- `outputs/` - orders.json/csv, call_log.jsonl, callbacks/escalations/dnc/insights CSVs, call_priority.csv, recommendations.csv, data_audit.md, business case xlsx
- `docs/` - BUSINESS_LOGIC.md, ARCHITECTURE.md, ASSUMPTIONS.md
- `web/` + `server.py` - browser voice UI

## Results
37/37 scenarios pass (see `outputs/scenario_results.csv`). Fuzz check: AI-initiated basket call on all 97 callable retailers -> 97 confirmed orders, 0 stock or price violations.
See `docs/ASSUMPTIONS.md` for what is real, derived and assumed.


## v2: integrated platform (LLM layer, database, APIs, dashboard, telephony adapter)
```
python server.py                      # voice demo http://localhost:8000  |  dashboard http://localhost:8000/dashboard
python tests/run_scenarios.py         # 37 conversation scenarios
python tests/test_platform.py         # 22 platform tests (+ tests/test_llm.py: 35 LLM guardrail tests) (API, DMS, telephony webhook, LLM guardrails, dashboard)
python tools/build_dashboard.py       # self-contained snapshot: outputs/dashboard.html (open by double-click)
# order capture:  curl -X POST localhost:8000/api/orders -d '{"retailer_id":"R005","lines":[{"sku_id":"P001","qty":12}]}'
# optional LLM:   MARICO_LLM=anthropic ANTHROPIC_API_KEY=... python server.py   (off by default; never decides confirmation)
# real DMS:       DMS_URL=https://dms.example/orders python server.py             (default: in-process mock)
# telephony:      point a Twilio-style voice webhook at  POST /telephony/voice?rid=<RetailerID>
```
### v3: LLM-assisted agent (see `docs/LLM_LAYER.md`)
```
MARICO_LLM=anthropic ANTHROPIC_API_KEY=... python server.py   # Claude understands unreadable speech, phrases replies naturally / in 10 languages, writes the post-call note
python tests/test_llm.py                                       # 35 offline guardrail tests (mock LLM, mutation-checked protected turns)
curl localhost:8000/api/status                                 # LLM mode, model, key configured?, counters
```
The LLM only phrases and understands. Stock, price, MOQ, confirmation and compliance turns stay in code; every LLM output is validated (`llm.faithful`) and falls back to the rule-built reply.

Honest scope: the live Claude call and live carrier telephony are implemented as adapters but were not run against real services; the DMS is a mock; understanding is rule-based unless the LLM is enabled.


## v3.1 - native-script understanding + new UI
- Hindi (and other Indic) speech recognition returns **Devanagari**; `marico_agent/scripts.py` romanises it at the single `nlu.norm()` entry point, so every rule works unchanged. 34 parity tests in `tests/test_native_script.py`.
- Redesigned voice demo (`web/index.html`): light/dark theme, call-stage stepper, typing indicator, retailer profile + "why this basket" table, live cart, tool-call feed, call stats, outcome card with LLM/rule sales note, order/transcript download, hands-free mode, Roman/Devanagari suggestions, STT language + voice settings, 8 one-click scripted demo calls.
- New endpoints: `GET /api/retailers/<id>`, `GET /api/demos?retailer_id=`, `/static/*`; `view` object on `/api/start` and `/api/turn`.

**LLM provider:** set `MARICO_LLM=gemini` + `GEMINI_API_KEY` (free key from aistudio.google.com) to use Google Gemini (default `gemini-2.5-flash`); `MARICO_LLM=anthropic` + `ANTHROPIC_API_KEY` still works. Same guardrails either way.
