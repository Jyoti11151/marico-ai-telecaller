"""Order-capture API logic for external callers (SFA app, WhatsApp bot, a human telecaller console). Same hard guardrails as the voice agent:
retailer must exist and not be do-not-call, SKU must exist, qty >= MOQ and <= distributor stock, value at billing price (never MRP)."""
import datetime as dt
from . import db, integrations

def capture(D, payload, channel="api"):
    errs = []; rid = payload.get("retailer_id"); lines_in = payload.get("lines") or []
    if rid not in D.ret.index: return None, [f"unknown retailer_id {rid!r}"]
    r = D.retailer(rid)
    if r.Do_Not_Call_Flag == "Yes": return None, [f"{rid} is marked do-not-call"]
    if not lines_in: return None, ["lines is empty"]
    merged = {}
    for l in lines_in:
        sku, q = l.get("sku_id"), l.get("qty")
        if sku not in D.prod.index: errs.append(f"unknown sku_id {sku!r}"); continue
        if not isinstance(q, int) or isinstance(q, bool) or q <= 0: errs.append(f"{sku}: qty must be a positive integer"); continue
        merged[sku] = merged.get(sku, 0) + q
    lines = []
    for sku, q in merged.items():
        avail = D.stock(r.Distributor_ID, sku)[0]; moq = int(D.prod.loc[sku, "MOQ_Units"])
        if q < moq: errs.append(f"{sku}: qty {q} below MOQ {moq}"); continue
        if q > avail: errs.append(f"{sku}: qty {q} exceeds distributor stock {avail}"); continue
        lines.append({"sku_id": sku, "name": D.label(sku), "qty_units": q, "selling_unit": D.unit(sku), "unit_billing_price_inr": D.price(sku),
                      "line_value_inr": q * D.price(sku), "stock_checked": True, "origin": channel})
    if errs: return None, errs
    n = db.rows("SELECT COUNT(*) n FROM orders WHERE order_id LIKE ?", (f"ORD-{dt.date.today():%Y%m%d}-{rid}-API%",))[0]["n"] + 1
    val = sum(l["line_value_inr"] for l in lines); typical = float(r.Typical_Order_Value_INR)
    order = {"order_id": f"ORD-{dt.date.today():%Y%m%d}-{rid}-API{n:03d}", "call_id": None, "retailer_id": rid, "distributor_id": r.Distributor_ID, "lines": lines,
             "order_value_inr": val, "confirmation_status": "CONFIRMED", "explicit_confirmation_utterance": None, "needs_human_review": val > max(3 * typical, 25000)}
    db.save_order(order, channel); return integrations.push_order(order), []
