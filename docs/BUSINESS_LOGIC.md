# Business logic - how the agent decides

All rules are implemented in `marico_agent/recommend.py` and `marico_agent/agent.py` (guardrails). Rules are deterministic and auditable; the LLM (production) only phrases and understands - it never owns prices, stock or eligibility.

## 1. WHEN to call
Eligible if **not Do-Not-Call** and a basket is **due** (see 2). Slot = retailer's `Preferred_Calling_Window`. Up to 2 retries in a different preferred window. Retailers with an open complaint go to a human first.

`priority = expected_order_value x propensity x segment_weight`
- expected_order_value = value of the stock-capped basket (top 3 due lines at billing price)
- propensity = min(1, mean(days_since_last_order / purchase_cycle) over basket lines)
- segment_weight: High 1.1, Medium 1.0, Low/Rural 0.9
Output: `outputs/call_priority.csv` (97 callable retailers ranked; 3 DNC excluded).

## 2. WHAT to recommend
For every SKU the retailer buys: `due = Days_Since_Last_Order / Purchase_Frequency_Days`.
Candidate if `due >= 0.6` **and distributor stock > 0** (hard filter). Score = `min(due,1.5) x brand_pref(1.15 if in Preferred_Brands) x sqrt(value)`; top 3 lines. Out-of-stock lines are never recommended; if a requested SKU is OOS the agent offers the nearest in-stock pack (same product -> same brand -> same category) at the retailer's own distributor.

## 3. HOW MUCH
`base = 0.5 x last + 0.2 x previous + 0.3 x avg_monthly`; `qty = base x clamp(due, 0.8, 1.25)`; capped at `2 x max(last, previous, avg)` (sanity), at MOQ floor, and at `Available_Stock_Units`. Retailer-stated quantities always win; the agent validates, never overrides.

## 4. WHEN to cross-sell
Only after the core order is captured, at most **one** offer, never if the retailer is rushed ("bas"), has complained, or declined that SKU.
- `Parachute 200 ml to 500 ml trade-up`: if P002 in order -> offer P001 (margin per piece from data: MRP - billing).
- `Saffola Gold replenishment`, `Saffola Oats`, `Livon / Set Wet`: offer the highest-scoring in-stock SKU of that family; new-to-retailer SKUs get a deliberately small trial qty (2).
- `No clear opportunity`: only a replenishment reminder for an overdue (due >= 1.0) in-stock SKU.
Refusal is accepted graciously and the SKU is not re-offered.

## 5. WHEN to escalate to a human
Explicit request; complaint; discount/scheme/credit request (agent never promises one); 2+ consecutive failures to understand (ASR/NLU); abusive tone; stock changed between read-back and confirmation; order value > `max(3 x typical order, Rs 25,000)` is placed but flagged `needs_human_review`. Each escalation logs reason + transcript and creates a callback task.

## Hard guardrails (enforced in code)
1. No order is created without an explicit yes after a full read-back (`tool_finalize` is only reachable from the AWAIT_CONFIRM state).
2. Quantity > available stock is rejected by `tool_set_line`; stock is re-validated at finalisation.
3. Unit conversions (box/carton/peti) are never guessed - agent asks for the piece count.
4. Vague quantities ("a few more") are clarified, not inferred.
5. No retailer data before identity check; wrong person -> apologise and end.
6. DNC retailers are never dialled; "don't call again" sets the DNC flag.
7. Order value always uses `Distributor_Billing_Price_INR`; MRP only quoted for reference.
