"""Builds the JSON behind the business dashboard: live KPIs from SQLite + the commercial model (_numbers.json, _mc.json) + the ranked call list."""
import os, json, csv
from . import config, db, integrations, llm

def _j(name):
    p = os.path.join(config.OUT, name)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}

def payload():
    db.seed_if_empty(); integrations.push_pending(); N, MC = _j("_numbers.json"), _j("_mc.json")
    g = lambda sh, k: N.get(f"{sh}|{k}")
    F = lambda k: g("Funnel_per_1000", k); S = lambda k: g("Scale_5L_per_day", k)
    cl = []
    p = os.path.join(config.OUT, "call_priority.csv")
    if os.path.exists(p): cl = [r for r in csv.DictReader(open(p, encoding="utf-8")) if r["eligible"] == "True"][:15]
    model = {}
    if N:
        model = {"funnel": {"human": [F("Outlets dialled")[1], F("Connected conversations")[1], F("Orders captured")[1]],
                            "ai": [F("Eligible outlets (not Do-Not-Call)")[1], F("Connected conversations#2")[1], F("Orders captured#2")[1]]},
                 "cost_per_order": {"human": F("Human cost per order"), "ai": F("AI cost per order")},
                 "scale": {"peak_lines": S("Peak concurrent call lines required")[1], "agents": S("Human escalation agents on shift that day")[1],
                           "peak_cost_lakh": S("Variable cost of the peak day (INR lakh)")[1], "net_cr": S("Net annual benefit after run cost (INR cr)"),
                           "breakeven": S("Break-even incrementality (share of AI order value that must be new)")},
                 "tests": N.get("tests")}
    return {"kpis": db.kpis(), "model": model, "mc": {k: MC.get(k) for k in ("p10", "p50", "p90", "hist_labels", "hist_pct", "tornado")} if MC else {},
            "orders": db.rows("SELECT order_id, retailer_id, distributor_id, order_value, status, needs_review, channel, dms_status, dms_ref FROM orders ORDER BY created_at DESC, order_id LIMIT 12"),
            "callbacks": db.rows("SELECT * FROM callbacks LIMIT 10"), "escalations": db.rows("SELECT * FROM escalations LIMIT 10"), "calllist": cl,
            "llm_mode": os.environ.get("MARICO_LLM") or "off", "llm": llm.status(), "dms": "live" if os.environ.get("DMS_URL") else "mock"}
