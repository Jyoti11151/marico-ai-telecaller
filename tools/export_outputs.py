"""Exports audit, call priority, sample recommendations and a numbers.json (read back from the recalculated model) for the deck."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from openpyxl import load_workbook
from marico_agent.data import Data
from marico_agent.recommend import call_priority, recommended_basket, cross_sell
from marico_agent import config
D = Data(); O = lambda n: os.path.join(config.OUT, n)
a = D.audit()
open(O("data_audit.md"), "w", encoding="utf-8").write("# Data-quality audit\n\n" + "\n".join(f"- **{x['severity'].upper()}** - {x['finding']}" for x in a) + "\n")
cp = call_priority(D); cp.to_csv(O("call_priority.csv"), index=False)
rows = []
for rid in D.ret.index:
    if D.retailer(rid).Do_Not_Call_Flag == "Yes": continue
    b = recommended_basket(D, rid); cs = cross_sell(D, rid, {x["sku"]: x["qty"] for x in b})
    for x in b: rows.append(dict(retailer_id=rid, sku=x["sku"], name=D.label(x["sku"]), suggested_qty=x["qty"], last=x["last"], prev=x["prev"], avg_monthly=x["avg"], days_since=x["days"], due_ratio=x["due"], stock=x["avail"], value_inr=x["value"], role="basket"))
    if cs: rows.append(dict(retailer_id=rid, sku=cs["sku"], name=D.label(cs["sku"]), suggested_qty=cs["qty"], value_inr=cs["qty"] * D.price(cs["sku"]), role="cross_sell:" + cs["kind"]))
import pandas as pd; pd.DataFrame(rows).to_csv(O("recommendations.csv"), index=False)
wb = load_workbook(O("Marico_AI_Telecalling_Business_Case.xlsx"), data_only=True); N = {}
for sh in ("Funnel_per_1000", "Scale_5L_per_day"):
    for r in wb[sh].iter_rows(min_row=4, values_only=True):
        if r[0] and isinstance(r[3], (int, float)):
            k = f"{sh}|{r[0].strip()}"
            while k in N: k += "#2"
            N[k] = [r[3], r[4], r[5]]
for r in wb["Assumptions"].iter_rows(min_row=4, values_only=True):
    if r[0] and r[3] is not None: N[f"A|{r[0]}"] = [r[3], r[4], r[5]]
sens = [[c for c in r[:6]] for r in wb["Sensitivity"].iter_rows(min_row=13, max_row=18, values_only=True)]
N["sens_net"] = sens
res = pd.read_csv(O("scenario_results.csv")); N["tests"] = {"total": len(res), "pass": int((res.result == "PASS").sum())}
json.dump(N, open(O("_numbers.json"), "w"), indent=1)
print("exported", len(N), "numbers;", N["tests"])
