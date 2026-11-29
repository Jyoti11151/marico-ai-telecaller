"""Recommendation engine: replenishment scoring, qty sizing, stock-aware substitutes, cross-sell, call prioritisation.
Every formula here is mirrored in docs/BUSINESS_LOGIC.md."""
import math
import pandas as pd
from . import config
from .data import Data

def half_up(x): return int(math.floor(x + 0.5))

def sku_candidates(data: Data, rid):
    """Score every SKU the retailer has bought. Returns list of dicts sorted by score desc (stock-aware)."""
    r = data.retailer(rid); dist = r.Distributor_ID
    cycle = max(float(r.Purchase_Frequency_Days), 1.0)
    prefs = [b.strip() for b in str(r.Preferred_Brands).split(",")]
    out = []
    for h in data.history(rid).itertuples():
        L, P, A, D = h.Last_Order_Quantity_Units, h.Previous_Order_Quantity_Units, h.Average_Monthly_Quantity_Units, h.Days_Since_Last_Order
        due = D / cycle
        base = 0.5 * L + 0.2 * P + 0.3 * A                          # trend-weighted run-rate
        bump = min(config.OVERDUE_BUMP_CAP, max(0.8, due))            # overdue -> up to +25%; just ordered -> -20%
        q = base * bump
        q = min(q, config.SANITY_CAP_X * max(L, P, A))                # sanity cap
        moq = int(data.prod.loc[h.SKU_ID, "MOQ_Units"])
        q = max(moq, half_up(q))
        avail, status, _ = data.stock(dist, h.SKU_ID)
        q_cap = min(q, avail)
        brand = data.prod.loc[h.SKU_ID, "Brand"]
        pref = 1.15 if brand in prefs else 1.0
        price = data.price(h.SKU_ID)
        score = min(due, 1.5) * pref * (q_cap * price) ** 0.5 if q_cap > 0 else 0.0   # sqrt(value) dampens big-ticket dominance
        out.append(dict(sku=h.SKU_ID, last=int(L), prev=int(P), avg=int(A), days=int(D), due=round(due, 2), suggested_qty=int(q), qty=int(q_cap),
                        avail=avail, status=status, brand=brand, score=round(score, 2), value=int(q_cap * price), preferred=brand in prefs))
    return sorted(out, key=lambda d: -d["score"])

def recommended_basket(data, rid, exclude=()):
    """Top lines that are due (>= MIN_DUE_RATIO), in stock, <= MAX_BASKET_LINES."""
    c = [x for x in sku_candidates(data, rid) if x["qty"] > 0 and x["due"] >= config.MIN_DUE_RATIO and x["sku"] not in exclude]
    return c[:config.MAX_BASKET_LINES]

def substitutes(data, rid, sku, exclude=()):
    """In-stock alternatives at the retailer's distributor: same brand+category first, then same category; nearest pack size."""
    dist = data.retailer(rid).Distributor_ID; p = data.prod.loc[sku]
    def size(s):
        import re
        m = re.match(r"([\d.]+)\s*(\w+)", str(data.prod.loc[s, "Pack_Size"])); v = float(m.group(1)); u = m.group(2)
        return v * {"ml": 1, "g": 1, "litre": 1000, "kg": 1000}.get(u, 1)
    res = []
    for s in data.prod.index:
        if s == sku or s in exclude: continue
        q = data.prod.loc[s]
        if q.Category != p.Category: continue
        avail = data.stock(dist, s)[0]
        if avail <= 0: continue
        tier = 0 if q.Brand == p.Brand and q.Product_Name == p.Product_Name else 1 if q.Brand == p.Brand else 2
        res.append((tier, abs(math.log(size(s) / size(sku))), s))
    return [s for _, _, s in sorted(res)][:2]

CROSS_MAP = {
    "Saffola Gold replenishment": ["P006", "P007"],
    "Saffola Oats cross-sell": ["P009", "P010", "P011"],
    "Livon / Set Wet personal care cross-sell": ["P012", "P013", "P014", "P015"],
}

def cross_sell(data, rid, order_lines, declined=()):
    """Return ONE cross-sell/upsell offer or None. order_lines = {sku: qty}. Never offers OOS or declined SKUs; qty is stock-capped."""
    r = data.retailer(rid); dist = r.Distributor_ID; tag = str(r.Cross_Sell_Opportunity)
    cands = {c["sku"]: c for c in sku_candidates(data, rid)}
    def mk(sku, qty, kind, reason):
        avail = data.stock(dist, sku)[0]; qty = min(qty, avail)
        if qty <= 0 or sku in declined or sku in order_lines: return None
        return dict(sku=sku, qty=int(qty), kind=kind, reason=reason, margin_unit=data.mrp(sku) - data.price(sku))
    if tag.startswith("Parachute 200 ml"):
        if "P002" in order_lines and "P001" not in order_lines:
            q = max(1, half_up(order_lines["P002"] * 0.4))
            o = mk("P001", q, "trade-up", "500 ml pack par aapka margin zyada banta hai (per piece Rs {m1} vs Rs {m2} on 200 ml).")
            if o: o["m1"], o["m2"] = o["margin_unit"], data.mrp("P002") - data.price("P002"); return o
        return None
    if tag in CROSS_MAP:
        pool = [s for s in CROSS_MAP[tag] if s not in order_lines]
        pool.sort(key=lambda s: -(cands[s]["score"] if s in cands else -1))
        for s in pool:
            if s in cands and cands[s]["due"] >= 0.5: q = cands[s]["suggested_qty"]
            elif s in cands: continue
            else: q = 2                                      # new-to-retailer trial = deliberately small
            o = mk(s, q, "cross-sell", "aapke store par yeh regularly chalta hai." if s in cands else "yeh category aapke store ke liye achhi chalti hai, trial ke liye chhota pack.")
            if o: return o
        return None
    # "No clear opportunity": only a replenishment reminder for an overdue in-stock history SKU (not a hard sell)
    for c in sorted(cands.values(), key=lambda x: -x["score"]):
        if c["sku"] not in order_lines and c["sku"] not in declined and c["due"] >= 1.0 and c["qty"] > 0:
            return dict(sku=c["sku"], qty=c["qty"], kind="reminder", reason="yeh aapke regular order mein hai aur ab due lag raha hai.", margin_unit=data.mrp(c["sku"]) - data.price(c["sku"]))
    return None

def call_priority(data, window_hour=None):
    """Rank retailers for outbound calling. Eligibility: not DNC; replenishment due. score = EOV x propensity."""
    rows = []
    for rid in data.ret.index:
        r = data.retailer(rid)
        if r.Do_Not_Call_Flag == "Yes":
            rows.append(dict(retailer_id=rid, name=r.Retailer_Name, eligible=False, reason="Do-Not-Call", score=0, window=r.Preferred_Calling_Window)); continue
        b = recommended_basket(data, rid)
        eov = sum(x["value"] for x in b)
        if not b:
            rows.append(dict(retailer_id=rid, name=r.Retailer_Name, eligible=False, reason="nothing due / nothing in stock", score=0, window=r.Preferred_Calling_Window)); continue
        prop = min(1.0, sum(x["due"] for x in b) / len(b))                      # mean due-ratio of basket, capped at 1
        seg = {"High": 1.1, "Medium": 1.0, "Low": 0.9, "Rural / Semi-urban": 0.9}.get(r.Retailer_Segment, 1.0)
        rows.append(dict(retailer_id=rid, name=r.Retailer_Name, language=r.Preferred_Language, distributor=r.Distributor_ID, segment=r.Retailer_Segment,
                         eligible=True, reason="due", lines=len(b), expected_order_value_inr=eov, propensity=round(prop, 2),
                         score=round(eov * prop * seg), window=r.Preferred_Calling_Window))
    df = pd.DataFrame(rows).sort_values("score", ascending=False).reset_index(drop=True)
    df.insert(0, "rank", df.index + 1)
    return df
