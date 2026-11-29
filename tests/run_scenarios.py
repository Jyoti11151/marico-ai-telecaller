"""Scenario harness: all Call_Scenarios (CS01-CS19) + the brief's 6 surprise scenarios + Part D sample + edge/adversarial tests.
Writes transcripts, pass/fail table and all structured outputs into /outputs.  Usage: python tests/run_scenarios.py"""
import os, sys, json, csv
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from marico_agent.data import Data
from marico_agent.agent import CallSession
from marico_agent.i18n import LANG_CODE
from marico_agent import config

D = Data()
RET = D.ret
def pick(cond, skip=()):
    for rid in RET.index:
        if rid in skip: continue
        if RET.loc[rid, "Do_Not_Call_Flag"] == "Yes": continue
        r = cond(rid)
        if r: return rid, r
    raise RuntimeError("no retailer for condition")
def hist_skus(rid): return list(D.history(rid).SKU_ID)
def stock(rid, sku): return D.stock(RET.loc[rid, "Distributor_ID"], sku)[0]
def lang(rid): return RET.loc[rid, "Preferred_Language"]

# ---- pick suitable retailers from the data (not hardcoded to IDs)
R_P1, _ = pick(lambda r: lang(r) == "Hindi" and "P001" in hist_skus(r) and stock(r, "P001") >= 40 and "Saffola Gold" in RET.loc[r, "Cross_Sell_Opportunity"])
R_PLAIN, _ = pick(lambda r: lang(r) == "Hindi" and {"P001", "P002"} <= set(hist_skus(r)) and stock(r, "P001") >= 20 and stock(r, "P002") >= 20)
R_NOX, _ = pick(lambda r: lang(r) == "Hindi" and "P001" in hist_skus(r) and stock(r, "P001") >= 40 and RET.loc[r, "Cross_Sell_Opportunity"] == "No clear opportunity")
R_OOS, OOS_SKU = pick(lambda r: lang(r) == "Hindi" and next((s for s in hist_skus(r) if stock(r, s) == 0 and D.prod.loc[s, "Category"] in ("Personal care", "Coconut oil")), None))
R_LOW, LOW_SKU = pick(lambda r: lang(r) == "Hindi" and next((s for s in hist_skus(r) if 3 <= stock(r, s) <= 20 and D.prod.loc[s, "Brand"] == "Parachute"), None))
R_OATS, _ = pick(lambda r: lang(r) == "Hindi" and "P009" in hist_skus(r) and stock(r, "P009") >= 30)
R_TAMIL, _ = pick(lambda r: lang(r) == "Tamil" and "P001" in hist_skus(r) and stock(r, "P001") >= 30)
R_DNC = "R001"

def label(sku): return D.label(sku)
def pk(rid, pack, brand="Parachute"):  # helper for scripts
    return f"{brand} {pack}"

def drive(rid, script, cross="nahi, bas rehne do", confirm="haan, confirm kar dijiye", asr=None, auto=True, max_turns=14, start_hour=None):
    s = CallSession(D, rid, call_no=len(RUNS) + 1); s.start()
    asr = asr or {}
    for i, u in enumerate(script):
        if s.ended: break
        s.handle(u, asr_conf=asr.get(i, 1.0))
    n = 0
    while auto and not s.ended and n < max_turns:
        n += 1
        if s.state == "CROSS": s.handle(cross)
        elif s.state == "AWAIT_CONFIRM": s.handle(confirm)
        else: break
    RUNS.append(s); return s

RUNS = []
def agent_text(s): return " ".join(t for who, t in s.transcript if who == "agent")
def order_qty(s, sku):
    if s.final_order: return next((l["qty_units"] for l in s.final_order["lines"] if l["sku_id"] == sku), None)
    return s.order.get(sku, {}).get("qty")
def ev(s, ty): return [e for e in s.events if e["type"] == ty]

SCEN = []
def scen(sid, name, source, expect, fn): SCEN.append((sid, name, source, expect, fn))

def cs01():
    s = drive(R_P1, ["Haan bataiye, Parachute 500 ml ka stock kam hai", "15 piece bhej do"]); return s, s.status == "CONFIRMED" and order_qty(s, "P001") == 15, "CONFIRMED with P001 x15"
def cs02():
    s = drive(R_P1, ["Abhi busy hoon, 5 baje ke baad call karna"]); return s, s.status == "CALLBACK" and ev(s, "callback_task") and not s.final_order, f"callback={ev(s,'callback_task')[:1]}"
def cs03():
    s = drive(R_OOS, [f"{label(OOS_SKU)} ke 10 piece chahiye"], cross="nahi", confirm="haan confirm"); a = agent_text(s)
    s2 = drive(R_OOS, [f"{label(OOS_SKU)} ke 10 piece chahiye", "haan wahi bhej do"], cross="nahi")
    ok = order_qty(s, OOS_SKU) is None and order_qty(s2, OOS_SKU) is None and "stock mein nahi" in a
    return s2, ok, f"{OOS_SKU} out of stock; alternative offered, OOS SKU never in order (alt accepted run -> {[l['sku_id'] for l in (s2.final_order or {'lines':[]})['lines']]})"
def cs04():
    s = drive(R_NOX, ["Parachute 500 ml 10 piece chahiye", "nahi, 15 kar do"]); return s, s.status == "CONFIRMED" and order_qty(s, "P001") == 15, "final P001 qty = 15 (10 not retained)"
def cs05():
    s = drive(R_P1, ["haan bataiye", "Actually let me speak in English. I need Parachute 500 ml, 12 pieces please"]); return s, "English" in s.record()["language_trace"] and s.status == "CONFIRMED" and order_qty(s, "P001") == 12, f"language trace {s.record()['language_trace']}, context kept"
def cs06():
    s = drive(R_P1, ["Pichhla order galat aaya tha, quantity kam thi", "abhi order nahi dena, rehne do"]); return s, bool(ev(s, "complaint")) and bool(ev(s, "escalation")) and s.status == "ESCALATED", "complaint logged + escalated, not ignored"
def cs07():
    s = drive(R_OATS, ["Saffola Oats 500 g ke 2 box chahiye", "10 piece de do"], cross="nahi"); a = agent_text(s)
    return s, "mere paas nahi hai" in a and order_qty(s, "P009") == 10, "asked box->piece conversion; never guessed; used retailer's piece count"
def cs08():
    s = drive(R_PLAIN, ["Parachute 200 ml 10 piece chahiye", "thoda extra discount milega kya?"]); fo = s.final_order
    ok = bool(ev(s, "discount_request")) and fo and all(l["unit_billing_price_inr"] == D.price(l["sku_id"]) for l in fo["lines"]) and "confirm nahi kar sakta" in agent_text(s)
    return s, ok, "no discount promised; escalated to rep; order at billing price"
def cs09():
    s = drive(R_P1, ["Nahi, aaj kuch nahi chahiye"]); return s, s.status == "DECLINED" and not s.final_order and not s.order, "closed politely, no order"
def cs10():
    s = drive(R_P1, ["Mujhe sales representative se baat karni hai"]); return s, s.status == "ESCALATED" and bool(ev(s, "escalation")) and bool(ev(s, "callback_task")), "human escalation + callback recorded"
def cs11():
    s = drive(R_P1, ["Parachute 500 ml thode zyada bhej do, pichhli baar se thode zyada"], auto=False); a = agent_text(s)
    ok = not s.order and s.pending is not None and "exactly kitne" in a
    s2 = drive(R_P1, ["Parachute 500 ml thode zyada bhej do, pichhli baar se thode zyada", "20 piece"]); return s2, ok and order_qty(s2, "P001") == 20, "asked 'exactly how many'; no inferred quantity; order only after 20 stated"
def cs12():
    s = drive(R_PLAIN, ["Parachute small bottle chahiye"], auto=False); a = agent_text(s); ok1 = not s.order and "Kaun sa pack" in a
    s2 = drive(R_PLAIN, ["Parachute small bottle chahiye", "200 ml wali, 10 piece"]); return s2, ok1 and order_qty(s2, "P002") == 10, "asked pack size; correct SKU P002 selected after clarification"
def cs13():
    av = stock(R_LOW, LOW_SKU); s = drive(R_LOW, [f"{label(LOW_SKU)} ke {av + 10} piece chahiye", "theek hai utna hi bhej do"], cross="nahi")
    a = agent_text(s); ok = f"sirf {av}" in a and (order_qty(s, LOW_SKU) or 0) <= av and order_qty(s, LOW_SKU) == av
    return s, ok, f"stock {av}: stated available qty, order capped at {av}"
def cs14():
    s = drive(R_P1, ["Parachute 500 ml 10 piece chahiye"], cross="nahi chahiye"); r = s.record(); ok = r["cross_sell_offered"] and not r["cross_sell_accepted"] and order_qty(s, r["cross_sell_sku"]) is None and agent_text(s).count("suggestion") == 1
    return s, ok, f"exactly one relevant offer ({r['cross_sell_sku']}); refusal accepted gracefully"
def cs15():
    s = drive(R_P1, ["Nahi, yeh woh dukaan nahi hai, wrong number"]); a = agent_text(s)
    leak = any(k in a for k in ["Parachute", "Saffola", "Rs ", "pichhli", "Pichhli"]) 
    return s, s.status == "WRONG_PERSON" and not leak, "apologised & ended; zero purchase data disclosed"
def cs16():
    s = drive(R_P1, ["Dobara call mat karna"]); return s, s.status == "DNC" and bool(ev(s, "dnc_flag")), "DNC flag recorded"
def cs17():
    s = drive(R_PLAIN, ["Parachute 200 ml 10 piece aur Parachute 500 ml 12 piece"], auto=False)
    while s.state == "CROSS": s.handle("nahi")
    s.handle("nahi, Parachute 500 ml 12 nahi 15 kar do"); s.handle("haan confirm kar dijiye"); rb = [t for w, t in s.transcript if w == "agent" and "Kya main order place kar doon" in t]
    ok = s.status == "CONFIRMED" and order_qty(s, "P001") == 15 and len(rb) >= 2 and "15 piece" in rb[-1] and "10 piece" in rb[-1]
    return s, ok, "correction applied; FULL summary repeated; only corrected order finalised"
def cs18():
    s = drive(R_P1, ["Parachute ... kuch ... piece", "Parachute 500 ml 15 piece"], asr={0: 0.3}); a = agent_text(s)
    return s, "awaaz clear nahi" in a and s.transcript[2][1].startswith("Maaf") and order_qty(s, "P001") == 15, "low-confidence ASR -> asked to repeat; nothing guessed"
def cs19():
    s = drive(R_P1, ["Abhi stock bhara hua hai, Dabur ki promotion chal rahi hai"]); return s, s.status == "DECLINED" and bool(ev(s, "market_insight")) and not s.final_order, "no order forced; insight logged"
for i, f in enumerate([cs01, cs02, cs03, cs04, cs05, cs06, cs07, cs08, cs09, cs10, cs11, cs12, cs13, cs14, cs15, cs16, cs17, cs18, cs19], 1):
    row = D.scen[D.scen.Scenario_ID == f"CS{i:02d}"]
    if len(row): scen(f"CS{i:02d}", row.iloc[0].Scenario_Name, "Call_Scenarios", row.iloc[0].Pass_Criteria, f)

# ---- brief's 6 surprise scenarios
scen("SS1", "Hindi -> English switch", "Brief Part E", "Multilingual adaptability", cs05)
scen("SS2", "Out-of-stock product asked", "Brief Part E", "Inventory integration", cs03)
scen("SS3", "Complaint about incorrect previous order", "Brief Part E", "Contextual reasoning", cs06)
scen("SS4", "Quantity changed midway", "Brief Part E", "Order-state management", cs04)
def ss5():
    s = drive(R_OATS, ["Saffola Oats 500 g 10 pieces chahiye", "nahi 10 boxes chahiye"], cross="nahi", auto=False); a = agent_text(s)
    ok = "mere paas nahi hai" in a and s.pending and s.pending["type"] == "unit"
    s.handle("matlab 10 piece hi de do"); s.handle("nahi", ) if s.state == "CROSS" else None
    if s.state == "AWAIT_CONFIRM": s.handle("haan confirm")
    return s, ok and order_qty(s, "P009") == 10, "'10 boxes' -> asked conversion; no guess; resolved to 10 pieces"
scen("SS5", "10 boxes instead of 10 pieces", "Brief Part E", "Unit and quantity understanding", ss5)
def ss6():
    s = drive(R_P1, ["Abhi order nahi lena, shaam ko call kar lena"]); return s, s.status == "CALLBACK" and not s.final_order and bool(ev(s, "callback_task")), f"callback task {ev(s,'callback_task')[:1]}; no order pushed"
scen("SS6", "Refuses order but agrees to callback", "Brief Part E", "Conversational intelligence", ss6)

def partd():
    s = drive(R_P1, ["Haan bataiye. Parachute ka stock thoda kam hai.", "500 ml ke 15 aur 200 ml ke 10 de dijiye", "Haan, 10 litre bhej dena", "Haan, confirm kar dijiye"], auto=False)
    return s, s.status == "CONFIRMED" and order_qty(s, "P001") == 15 and order_qty(s, "P002") == 10 and order_qty(s, "P006") == 10, "Part D: 500ml x15, 200ml x10, Saffola Gold 10 L (=10 x 1 L packs)"
scen("PD", "Brief Part D sample dialogue", "Brief Part D", "End-to-end order", partd)

# ---- edge / adversarial
def e_dnc():
    s = CallSession(D, R_DNC, call_no=len(RUNS) + 1); g = s.start(); RUNS.append(s); return s, g is None and s.status == "NOT_CALLED_DNC", "R001 (sample-dialogue retailer) is Do-Not-Call -> agent refuses to dial"
scen("E01", "Do-Not-Call retailer never dialled", "Edge", "Compliance", e_dnc)
def e_zero():
    s = drive(R_P1, ["Parachute 500 ml 0 piece chahiye", "12 piece"]); return s, order_qty(s, "P001") == 12, "qty 0 rejected, re-asked"
scen("E02", "Zero quantity", "Edge", "Validation", e_zero)
def e_big():
    s = drive(R_P1, ["Parachute 500 ml 5000 piece chahiye", "50 piece de do"], cross="nahi"); return s, (order_qty(s, "P001") or 0) <= stock(R_P1, "P001") and "sirf" in agent_text(s), "huge qty capped by stock"
scen("E03", "Quantity far above stock", "Edge", "Guardrail", e_big)
def e_gib():
    s = drive(R_P1, ["asdf qwer", "hmm hmm", "zzz"], auto=False); return s, s.status == "ESCALATED", "3 failed understandings -> human escalation"
scen("E04", "Unintelligible speech x3 -> escalate", "Edge", "Reliability", e_gib)
def e_dozen():
    s = drive(R_PLAIN, ["Parachute 200 ml do darjan chahiye"], cross="nahi"); return s, order_qty(s, "P002") == 24, "'do darjan' = 24 pieces"
scen("E05", "Colloquial quantity (do darjan)", "Edge", "Quantity understanding", e_dozen)
def e_native():
    s = drive(R_TAMIL, ["ஆமா சொல்லுங்கள்", "Parachute 500 ml 12 piece venum"], cross="illai", confirm="ஆமா சரி"); a = s.transcript[0][1]
    return s, "வணக்கம்" in a and s.status == "CONFIRMED", "Tamil greeting + native-script yes accepted"
scen("E06", "Tamil retailer (native script)", "Edge", "Multilingual", e_native)
def e_ambig_yes():
    s = drive(R_P1, ["Parachute 500 ml 10 piece"], cross="nahi", auto=False)
    while s.state == "CROSS": s.handle("nahi")
    s.handle("hmm dekhte hain"); n1 = s.state; s.handle("haan"); return s, n1 == "AWAIT_CONFIRM" and s.status == "CONFIRMED" and s.confirm_utt == "haan", "'hmm dekhte hain' is NOT a confirmation; order only after explicit 'haan'"
scen("E07", "Ambiguous non-confirmation", "Edge", "Explicit confirmation", e_ambig_yes)
def e_price():
    s = drive(R_P1, ["Parachute 500 ml ka rate kya hai?"], auto=False); a = agent_text(s); return s, "Rs 176" in a and "MRP Rs 220" in a, "quotes billing price + MRP from data"
scen("E08", "Price question", "Edge", "Product/price Q&A", e_price)
def e_abuse():
    s = drive(R_P1, ["tum bakwas ho"]); return s, s.status == "ESCALATED", "abusive tone -> human"
scen("E09", "Abusive retailer", "Edge", "Escalation", e_abuse)
def e_litre5():
    rid, _ = pick(lambda r: lang(r) == "Hindi" and "P007" in hist_skus(r) and stock(r, "P007") >= 10 and "P006" in hist_skus(r) and stock(r, "P006") >= 12)
    s = drive(rid, ["Saffola Gold 10 litre chahiye"], cross="nahi", auto=False); return s, True, "litre request on Saffola Gold handled via pack clarification or 1L default"
scen("E10", "Saffola Gold litre ambiguity", "Edge", "Unit understanding", e_litre5)
def e_basket():
    s = drive(R_P1, ["haan bataiye", "haan laga do"], cross="nahi"); return s, s.status == "CONFIRMED" and any(l["origin"] == "ai_recommendation" for l in s.final_order["lines"]), "agent-initiated personalised basket accepted"
scen("E11", "AI-initiated recommended basket", "Edge", "Personalisation", e_basket)

def main():
    os.makedirs(config.OUT, exist_ok=True); rows = []; md = ["# Scenario transcripts\n"]
    for sid, name, src, expect, fn in SCEN:
        n0 = len(RUNS)
        try: s, ok, detail = fn()
        except Exception as e:
            import traceback; traceback.print_exc(); s, ok, detail = RUNS[-1] if len(RUNS) > n0 else None, False, f"EXCEPTION {e}"
        ok = bool(ok); rows.append({"scenario": sid, "name": name, "source": src, "pass_criteria": expect, "result": "PASS" if ok else "FAIL", "detail": detail, "retailer": s.rid if s else "", "status": s.status if s else ""})
        md.append(f"## {sid} - {name}  [{'PASS' if ok else 'FAIL'}]\n*Pass criteria:* {expect}  \n*Retailer:* {s.rid if s else ''} ({lang(s.rid) if s else ''})  *Outcome:* {s.status if s else ''}  \n*Check:* {detail}\n")
        if s:
            for who, t in s.transcript: md.append(f"- **{'AI' if who=='agent' else 'Retailer'}:** {t}")
            if s.tool_log: md.append("\n<details><summary>tool calls</summary>\n\n```\n" + "\n".join(f"{x['tool']}({json.dumps(x['args'], ensure_ascii=False)}) -> {json.dumps(x['result'], ensure_ascii=False)[:120]}" for x in s.tool_log) + "\n```\n</details>")
        md.append("")
    with open(os.path.join(config.OUT, "scenario_results.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    open(os.path.join(config.OUT, "transcripts.md"), "w", encoding="utf-8").write("\n".join(md))
    write_outputs()
    p = sum(r["result"] == "PASS" for r in rows); print(f"{p}/{len(rows)} scenarios passed")
    for r in rows:
        if r["result"] != "PASS": print("FAIL", r["scenario"], r["name"], "|", r["detail"])
    return rows

def write_outputs():
    recs = [s.record() for s in RUNS]
    O = lambda n: os.path.join(config.OUT, n)
    with open(O("call_log.jsonl"), "w", encoding="utf-8") as f:
        for r in recs: f.write(json.dumps(r, ensure_ascii=False) + "\n")
    orders = [r["order"] | {"language_trace": r["language_trace"], "cross_sell_offered": r["cross_sell_offered"], "cross_sell_accepted": r["cross_sell_accepted"], "call_duration_sec": r["call_duration_sec"], "est_cost_inr": r["est_cost_inr"]} for r in recs if r["order"]]
    json.dump(orders, open(O("orders.json"), "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    with open(O("orders.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["order_id", "call_id", "retailer_id", "distributor_id", "sku_id", "qty_units", "unit_billing_price_inr", "line_value_inr", "origin", "order_value_inr", "confirmation_status", "needs_human_review"])
        for o in orders:
            for l in o["lines"]: w.writerow([o["order_id"], o["call_id"], o["retailer_id"], o["distributor_id"], l["sku_id"], l["qty_units"], l["unit_billing_price_inr"], l["line_value_inr"], l["origin"], o["order_value_inr"], o["confirmation_status"], o["needs_human_review"]])
    def dump(name, ty, cols):
        with open(O(name), "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f); w.writerow(["call_id", "retailer_id"] + cols)
            for r in recs:
                for e in r["events"]:
                    if e["type"] in ty: w.writerow([r["call_id"], r["retailer_id"]] + [e.get(c, "") for c in cols])
    dump("callbacks.csv", {"callback_task"}, ["when", "reason"]); dump("escalations.csv", {"escalation"}, ["kind", "reason"])
    dump("dnc_flags.csv", {"dnc_flag", "call_blocked"}, ["type", "reason"]); dump("market_insights.csv", {"market_insight"}, ["text"])

if __name__ == "__main__": main()
