# Assumptions and known limits

**Data**: all inputs are synthetic. README/workbook mismatches (200 inventory rows vs 100; 19 scenarios vs 20) are flagged in `outputs/data_audit.md`; all rows were used. History and inventory are snapshots dated 2026-11-20.

**Commercial model** (`outputs/Marico_AI_Telecalling_Business_Case.xlsx`): everything blue on the Assumptions sheet is an assumption, not a Marico number - telecaller cost, dials/day, connect and conversion rates, per-minute AI cost stack, incrementality, margins, served universe, fixed costs. Green cells are derived from the workbook (DNC share, typical order value, purchase cycle, peak window share, basket headroom, cross-sell value). Conclusions to trust: structure and direction (cost per order, break-even incrementality). Conclusions to re-run with actuals before presenting as fact: absolute rupee benefits and the AI-assisted order value (sanity-check against real GT secondary sales).

**Prototype limits**: rule-based NLU (Hinglish/English fluent; other languages only for core lines and yes/no in native script); no real telephony; Web Speech API quality varies by browser; the full LLM tool-calling loop is a design, not exercised here; call durations/costs in transcripts are estimated from word counts. Not tested with real retailer audio.
