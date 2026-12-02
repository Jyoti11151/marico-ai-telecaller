"""Central assumptions. Every commercial number here is an ASSUMPTION (editable) - see docs/ASSUMPTIONS.md."""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
XLSX = os.environ.get("MARICO_XLSX", os.path.join(ROOT, "data", "Marico_Synthetic_Data.xlsx"))
OUT = os.path.join(ROOT, "outputs")
AS_OF = "2026-11-20"            # all Order_Date + Days_Since_Last_Order == this date (verified in audit)

# recommendation / business rules
MAX_BASKET_LINES = 3            # suggest at most 3 lines up-front
MIN_DUE_RATIO = 0.6             # SKU considered "due" when days_since/cycle >= this
OVERDUE_BUMP_CAP = 1.25
SANITY_CAP_X = 2.0              # never suggest > 2x the max of (last, prev, avg) qty
REVIEW_VALUE_FLOOR_INR = 25000  # orders above max(3x typical, this) are flagged for human review
MAX_FAILED_UNDERSTAND = 2
LLM_MAX_CALLS_PER_SESSION = 24   # budget guard: LLM calls (rescue + phrasing) per call; beyond it the rules speak

# per-minute cost stack, INR (ASSUMPTIONS - public list-price ballparks, negotiable at scale)
COST_PER_MIN = {"telephony": 0.60, "stt": 0.40, "tts": 0.60, "llm": 0.80, "infra_qa": 0.30}
SECONDS_PER_WORD = 0.42         # ~143 wpm speaking rate
TURN_LATENCY_SEC = 1.0
