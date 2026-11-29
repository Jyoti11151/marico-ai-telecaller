"""Builds outputs/Marico_AI_Telecalling_Business_Case.xlsx - every number is a live formula off the Assumptions sheet.
Dataset-derived facts come from the 'Retailers' and 'Pilot_100' sheets (values produced by the agent's own recommender)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from marico_agent.data import Data
from marico_agent.recommend import recommended_basket, cross_sell
from marico_agent import config

D = Data(); wb = Workbook()
NAVY, TEAL, GREY, INK = "14213D", "0B6E4F", "F1F3F7", "14213D"
H = Font(bold=True, color="FFFFFF", name="Arial", size=10); B = Font(name="Arial", size=10); BOLD = Font(name="Arial", size=10, bold=True)
INPUT = Font(name="Arial", size=10, color="0000FF"); LINK = Font(name="Arial", size=10, color="008000")
fill = lambda c: PatternFill("solid", start_color=c, end_color=c)
FMT = {"%": "0.0%", "INR": '#,##0', "INR2": '#,##0.00', "n": '#,##0.0', "n0": '#,##0', "x": '0.00"x"', "": "General"}

def header(ws, row, vals, widths=None):
    for i, v in enumerate(vals, 1):
        c = ws.cell(row=row, column=i, value=v); c.font = H; c.fill = fill(NAVY); c.alignment = Alignment(wrap_text=True, vertical="center")
    if widths:
        for i, w in enumerate(widths, 1): ws.column_dimensions[get_column_letter(i)].width = w

# ============================================================ Retailers (dataset facts)
wr = wb.active; wr.title = "Retailers"
header(wr, 1, ["Retailer_ID", "Segment", "Language", "Typical_Order_Value_INR", "Est_Monthly_Sales_INR", "Purchase_Frequency_Days", "Do_Not_Call", "Calling_Window", "Cross_Sell_Tag"], [12, 18, 12, 20, 20, 20, 12, 15, 40])
for i, (rid, r) in enumerate(D.ret.iterrows(), 2):
    for j, v in enumerate([rid, r.Retailer_Segment, r.Preferred_Language, int(r.Typical_Order_Value_INR), int(r.Estimated_Monthly_Sales_INR), int(r.Purchase_Frequency_Days), r.Do_Not_Call_Flag, r.Preferred_Calling_Window, r.Cross_Sell_Opportunity], 1): wr.cell(row=i, column=j, value=v).font = B
NR = len(D.ret) + 1; wr.freeze_panes = "A2"

# ============================================================ Pilot_100 (agent's own recommender run over the 100 retailers)
wp = wb.create_sheet("Pilot_100")
header(wp, 1, ["Retailer_ID", "Callable (not DNC)", "Typical_Order_INR", "AI_Basket_INR (top-3 due, stock-capped)", "Basket_Lines", "Cross_Sell_Offer_INR", "Cross_Sell_Kind", "Headroom_x (basket/typical)"], [12, 16, 16, 30, 12, 18, 16, 20])
for i, rid in enumerate(D.ret.index, 2):
    r = D.retailer(rid); ok = r.Do_Not_Call_Flag != "Yes"; b = recommended_basket(D, rid) if ok else []
    val = sum(x["value"] for x in b); cs = cross_sell(D, rid, {x["sku"]: x["qty"] for x in b}) if ok else None
    csv_ = cs["qty"] * D.price(cs["sku"]) if cs else 0
    vals = [rid, 1 if ok else 0, int(r.Typical_Order_Value_INR), val, len(b), csv_, cs["kind"] if cs else "none"]
    for j, v in enumerate(vals, 1): wp.cell(row=i, column=j, value=v).font = B
    c = wp.cell(row=i, column=8, value=f"=IF(B{i}=1,D{i}/C{i},\"\")"); c.font = B; c.number_format = FMT["x"]
wp.freeze_panes = "A2"; NP = len(D.ret) + 1

# ============================================================ Assumptions
wa = wb.create_sheet("Assumptions", 0)
wa["A1"] = "ASSUMPTIONS - every blue cell is editable; green = derived from the supplied dataset; all calc sheets recalculate"; wa["A1"].font = Font(name="Arial", size=12, bold=True)
header(wa, 3, ["Key", "Assumption", "Unit", "Conservative", "Base", "Aggressive", "Source / rationale"], [16, 58, 8, 14, 14, 14, 80])
AR = {}; row = [4]
def sec(title):
    c = wa.cell(row=row[0], column=1, value=title); c.font = BOLD
    for j in range(1, 8): wa.cell(row=row[0], column=j).fill = fill(GREY)
    row[0] += 1
def asm(key, label, unit, cons, base, aggr, note, derived=False):
    r = row[0]; AR[key] = r
    wa.cell(row=r, column=1, value=key).font = Font(name="Arial", size=8, color="888888"); wa.cell(row=r, column=2, value=label).font = B; wa.cell(row=r, column=3, value=unit).font = B
    for j, v in zip((4, 5, 6), (cons, base, aggr)):
        c = wa.cell(row=r, column=j, value=v); c.font = LINK if derived else INPUT; c.number_format = FMT.get(unit, "General")
    n = wa.cell(row=r, column=7, value=note); n.font = B; n.alignment = Alignment(wrap_text=True, vertical="top"); row[0] += 1
def same(v): return v, v, v

sec("A. Derived from the supplied dataset (formulas on Retailers / Pilot_100 sheets)")
asm("dnc_share", "Do-Not-Call share of retailers", "%", *same(f"=COUNTIF(Retailers!G2:G{NR},\"Yes\")/COUNTA(Retailers!G2:G{NR})"), "Retailer_Preferences.Do_Not_Call_Flag", True)
asm("aov_base", "Baseline average order value (billing price)", "INR", *same(f"=AVERAGE(Retailers!D2:D{NR})"), "Retailer_Preferences.Typical_Order_Value_INR (mean)", True)
asm("cycle_days", "Mean purchase cycle (days)", "n", *same(f"=AVERAGE(Retailers!F2:F{NR})"), "Retailer_Preferences.Purchase_Frequency_Days (mean)", True)
asm("peak_share", "Share of retailers whose preferred window is 17:00-19:00 (peak)", "%", *same(f"=COUNTIF(Retailers!H2:H{NR},\"17:00-19:00\")/COUNTA(Retailers!H2:H{NR})"), "Drives peak concurrency: 40% of calls land in a 2-hour window", True)
asm("headroom", "AI basket headroom vs typical order (mean, x)", "x", *same(f"=AVERAGE(Pilot_100!H2:H{NP})"), "Agent recommender run on all callable retailers: suggested top-3 due lines vs Typical_Order_Value. Suggestion != realised; see basket_uplift", True)
asm("cs_offer_rate", "Calls where a relevant cross-sell/upsell exists", "%", *same(f"=COUNTIFS(Pilot_100!F2:F{NP},\">0\")/SUM(Pilot_100!B2:B{NP})"), "Agent cross-sell engine on the dataset (one offer max per call)", True)
asm("cs_value", "Mean value of an offer when made", "INR", *same(f"=AVERAGEIF(Pilot_100!F2:F{NP},\">0\")"), "At distributor billing price; stock-capped", True)
sec("B. Human telecalling baseline (ASSUMPTIONS - replace with Marico actuals)")
asm("h_cost", "Fully-loaded cost per telecaller (salary + seat + supervision + incentives)", "INR", 30000, 30000, 30000, "ASSUMPTION: ~Rs 20k salary + ~50% overhead, per month")
asm("work_days", "Working days / month", "n0", 25, 25, 25, "ASSUMPTION")
asm("prod_hours", "Productive hours / day", "n", 7.5, 7.5, 7.5, "ASSUMPTION")
asm("h_dials", "Dials per telecaller per day", "n0", 120, 100, 80, "ASSUMPTION: brief says humans reach only a limited number of retailers/day")
asm("h_cov", "Share of outlets a human reaches per cycle", "%", 0.60, 0.50, 0.40, "ASSUMPTION: long tail (Low / Rural) is uneconomic to call")
asm("h_connect", "Human connect rate", "%", 0.45, 0.40, 0.35, "ASSUMPTION: brief - retailers often unavailable when called")
asm("h_conv", "Human order conversion (of connected)", "%", 0.33, 0.30, 0.28, "ASSUMPTION")
asm("h_esc_min", "Human minutes per escalated call", "n", 3, 3, 3, "ASSUMPTION")
sec("C. AI agent performance (ASSUMPTIONS - validated by the A/B pilot, not by this model)")
asm("ai_attempts", "Dial attempts per eligible outlet (retries in preferred window)", "n", 1.6, 1.6, 1.6, "Design: 2 retries in different preferred windows; Call_Scenarios CS02")
asm("ai_connect", "AI connect rate (per outlet, after retries)", "%", 0.45, 0.55, 0.62, "ASSUMPTION: calling inside Preferred_Calling_Window + retries lifts contact vs blind dialing")
asm("ai_conv", "AI order conversion (of connected)", "%", 0.25, 0.32, 0.38, "ASSUMPTION: conservative case below human; value comes from reach + basket, not rapport")
asm("ai_min", "Avg connected-call duration (min)", "n", 3.0, 2.5, 2.2, "ASSUMPTION; prototype transcripts run ~2-3 min")
asm("ai_fail_min", "Billed minutes per unconnected attempt", "n", 0.3, 0.3, 0.3, "ASSUMPTION: ring + voicemail detect, telephony only")
asm("esc_rate", "Escalation to human (share of connected calls)", "%", 0.15, 0.12, 0.08, "ASSUMPTION: complaint / discount / human request / ASR failure")
asm("basket_uplift", "Realised AOV uplift from personalised basket", "%", 0.0, 0.08, 0.15, "ASSUMPTION: only a fraction of the headroom row above is realised")
asm("cs_accept", "Cross-sell acceptance when offered", "%", 0.10, 0.18, 0.25, "ASSUMPTION (one soft offer, retailer may decline)")
sec("D. Cost per minute of an AI call (INR, ASSUMPTIONS - public list-price ballparks, negotiable at volume)")
asm("c_tel", "Telephony (outbound India)", "INR2", 0.78, 0.60, 0.48, "ASSUMPTION")
asm("c_stt", "Speech-to-text (Indic)", "INR2", 0.52, 0.40, 0.32, "ASSUMPTION")
asm("c_tts", "Text-to-speech (Indic)", "INR2", 0.78, 0.60, 0.48, "ASSUMPTION")
asm("c_llm", "LLM tokens (routing: small model on happy path)", "INR2", 1.04, 0.80, 0.64, "ASSUMPTION; cached catalogue + deterministic tool layer keeps tokens low")
asm("c_infra", "Infra + QA sampling", "INR2", 0.39, 0.30, 0.24, "ASSUMPTION")
sec("E. Commercial translation")
asm("overlap", "Share of net-new AI revenue that would have been captured by other channels anyway", "%", 0.60, 0.40, 0.25, "ASSUMPTION: cannibalisation haircut (salesman visits, distributor reps). Measured in the pilot control cohort")
asm("realis", "Marico net realisation as % of distributor billing value", "%", 0.92, 0.92, 0.92, "ASSUMPTION: distributor margin sits between Marico and the retailer")
asm("gm", "Gross margin on Marico net realisation", "%", 0.40, 0.45, 0.48, "ASSUMPTION: replace with category-level actuals")
sec("F. Scale and fixed costs")
asm("out_day", "Outlets called per day at scale", "n0", *same(500000), "Brief: roadmap to 5 lakh outlets/day")
asm("days_year", "Calling days per year", "n0", *same(300), "ASSUMPTION")
asm("universe", "Outlets served by the AI channel (planning universe)", "n0", 300000, 600000, 1000000, "ASSUMPTION - replace with Marico's directly-served GT outlet count. 5 lakh/day is treated as PEAK CAPACITY, not a sustained daily rate")
asm("incr_scale", "Mature incrementality: share of AI-assisted order value that is truly incremental", "%", 0.06, 0.12, 0.20, "ASSUMPTION: most replenishment orders are repeat; incrementality is highest on tail outlets / lapsed outlets / new SKUs")
asm("peak_x", "Peak safety factor on concurrency", "x", *same(1.2), "ASSUMPTION")
asm("window_min", "Length of the peak calling window (minutes)", "n0", *same(120), "17:00-19:00")
asm("build", "One-time build + pilot cost (INR)", "INR", 16000000, 12000000, 10000000, "ASSUMPTION: engineering, telephony onboarding, QA, pilot")
asm("fixed_year", "Annual fixed run cost at national scale (INR)", "INR", 80000000, 60000000, 50000000, "ASSUMPTION: product/ML/ops team, vendor minimums, monitoring, compliance")
wa.freeze_panes = "D4"

def A(key, col): return f"Assumptions!${col}${AR[key]}"

# ============================================================ calc sheet builder
class Calc:
    def __init__(self, title, intro):
        self.ws = wb.create_sheet(title); self.R = {}; self.r = 4; self.t = title
        self.ws["A1"] = title.replace("_", " "); self.ws["A1"].font = Font(name="Arial", size=12, bold=True); self.ws["A2"] = intro; self.ws["A2"].font = Font(name="Arial", size=9, italic=True)
        header(self.ws, 3, ["Line", "Unit", "How computed", "Conservative", "Base", "Aggressive"], [56, 8, 52, 16, 16, 16])
    def sec(self, title):
        c = self.ws.cell(row=self.r, column=1, value=title); c.font = BOLD
        for j in range(1, 7): self.ws.cell(row=self.r, column=j).fill = fill(GREY)
        self.r += 1
    def add(self, key, label, unit, tmpl, how="", bold=False):
        r = self.r; self.R[key] = r
        self.ws.cell(row=r, column=1, value=label).font = BOLD if bold else B; self.ws.cell(row=r, column=2, value=unit).font = B; self.ws.cell(row=r, column=3, value=how).font = Font(name="Arial", size=9, color="666666")
        for col in "DEF":
            f = tmpl
            import re
            def sub(m):
                k = m.group(1)
                return f"{col}{self.R[k]}" if k in self.R else A(k, col)
            f = re.sub(r"\{(\w+)\}", sub, f)
            c = self.ws.cell(row=r, column=ord(col) - 64, value=f); c.font = BOLD if bold else B; c.number_format = FMT.get(unit, "General")
        self.r += 1
    def ref(self, key, col): return f"{self.t}!{col}{self.R[key]}"

# ============================================================ Funnel (per 1,000 outlets, one call cycle)
F = Calc("Funnel_per_1000", "Per 1,000 outlets, one call cycle. HUMAN status quo vs AI-first. Same outlets, same assumptions column by column.")
F.sec("Human telecalling (status quo)")
F.add("univ", "Outlets in scope", "n0", "=1000", "constant")
F.add("h_dialled", "Outlets dialled", "n", "={univ}*{h_cov}", "universe x coverage")
F.add("h_conn", "Connected conversations", "n", "={h_dialled}*{h_connect}")
F.add("h_orders", "Orders captured", "n", "={h_conn}*{h_conv}", bold=True)
F.add("h_rev", "Order value (billing price)", "INR", "={h_orders}*{aov_base}")
F.add("h_days", "Telecaller-days needed", "n", "={h_dialled}/{h_dials}")
F.add("h_costt", "Human calling cost", "INR", "={h_days}*{h_cost}/{work_days}", "days x cost per day")
F.add("h_cpo", "Human cost per order", "INR", "={h_costt}/{h_orders}", bold=True)
F.sec("AI-first telecalling")
F.add("a_elig", "Eligible outlets (not Do-Not-Call)", "n", "={univ}*(1-{dnc_share})")
F.add("a_att", "Dial attempts (incl. retries)", "n", "={a_elig}*{ai_attempts}")
F.add("a_conn", "Connected conversations", "n", "={a_elig}*{ai_connect}")
F.add("a_fail", "Unconnected attempts", "n", "={a_att}-{a_conn}")
F.add("a_orders", "Orders captured", "n", "={a_conn}*{ai_conv}", bold=True)
F.add("a_aov", "AI average order value", "INR", "={aov_base}*(1+{basket_uplift})+{cs_offer_rate}*{cs_accept}*{cs_value}", "typical x (1+basket uplift) + offer rate x accept x offer value")
F.add("a_rev", "Order value (billing price)", "INR", "={a_orders}*{a_aov}")
F.add("a_cpm", "AI cost per connected minute", "INR2", "={c_tel}+{c_stt}+{c_tts}+{c_llm}+{c_infra}")
F.add("a_c1", "Connected-call cost", "INR", "={a_conn}*{ai_min}*{a_cpm}")
F.add("a_c2", "Unconnected-attempt cost (telephony only)", "INR", "={a_fail}*{ai_fail_min}*{c_tel}")
F.add("a_esc", "Escalated calls", "n", "={a_conn}*{esc_rate}")
F.add("a_c3", "Human cost of escalations", "INR", "={a_esc}*{h_esc_min}*{h_cost}/({work_days}*{prod_hours}*60)")
F.add("a_cost", "AI total variable cost", "INR", "={a_c1}+{a_c2}+{a_c3}", bold=True)
F.add("a_cpo", "AI cost per order", "INR", "={a_cost}/{a_orders}", bold=True)
F.sec("Commercial impact (AI minus human), per 1,000 outlets")
F.add("d_orders", "Additional orders", "n", "={a_orders}-{h_orders}")
F.add("d_orders_pct", "Order uplift", "%", "={d_orders}/{h_orders}")
F.add("d_rev", "Additional order value", "INR", "={a_rev}-{h_rev}")
F.add("net_rev", "Net-new order value after cannibalisation", "INR", "=MAX(0,{d_rev})*(1-{overlap})", "haircut for orders other channels would have caught")
F.add("contrib", "Incremental gross contribution to Marico", "INR", "={net_rev}*{realis}*{gm}", bold=True)
F.add("saving", "Calling-cost saving vs human", "INR", "={h_costt}-{a_cost}")
F.add("benefit", "Total monthly benefit per 1,000 outlets", "INR", "={contrib}+{saving}", bold=True)
F.add("per_outlet", "Benefit per outlet per cycle", "INR2", "={benefit}/{univ}")
F.add("cpo_cut", "Cost-per-order reduction vs human", "%", "=1-{a_cpo}/{h_cpo}")
F.add("assort", "Assortment: SKUs in a typical suggested basket vs lines in typical history order", "n", "=3", "basket = 3 due lines; cross-sell adds a 4th (dataset: 20 SKUs, retailers buy 10)")

# ============================================================ Scale
S = Calc("Scale_5L_per_day", "Block 1 sizes the brief's 5 lakh outlets/day as PEAK capacity. Block 2 is the annual P&L for an assumed AI-served universe at realistic call cycles.")
S.sec("1. Capacity at peak: 5 lakh outlets called in one day")
S.add("out", "Outlets called in the peak day", "n0", "={out_day}")
S.add("att", "Dial attempts", "n0", "={out}*{ai_attempts}")
S.add("conn", "Connected conversations", "n0", "={out}*{ai_connect}")
S.add("orders", "Orders captured", "n0", "={conn}*{ai_conv}", bold=True)
S.add("mins", "Billed minutes", "n0", "={conn}*{ai_min}+({att}-{conn})*{ai_fail_min}")
S.add("lines", "Peak concurrent call lines required", "n0", "={mins}*{peak_share}/{window_min}*{peak_x}", "minutes x peak-window share (dataset) / window length x safety", True)
S.add("esc", "Escalated calls", "n0", "={conn}*{esc_rate}")
S.add("agents", "Human escalation agents on shift that day", "n0", "={esc}*{h_esc_min}/({prod_hours}*60)", "", True)
S.add("cpm", "AI cost per connected minute", "INR2", "={c_tel}+{c_stt}+{c_tts}+{c_llm}+{c_infra}")
S.add("dayvar", "Variable cost of the peak day (INR lakh)", "INR2", "=(({conn}*{ai_min}*{cpm})+(({att}-{conn})*{ai_fail_min}*{c_tel}))/100000")
S.add("pk_cpo", "Variable cost per order at peak (INR)", "INR2", "={dayvar}*100000/{orders}")
S.sec("2. Annual economics for the assumed AI-served universe")
S.add("uni", "Outlets served by AI", "n0", "={universe}")
S.add("cyc", "Eligible outlet-call-cycles per year", "n0", "={uni}*(1-{dnc_share})*12*(30/{cycle_days})", "universe x (1-DNC) x cycles/month (from Purchase_Frequency_Days) x 12")
S.add("avg", "Average outlets called per day", "n0", "={cyc}/{days_year}")
S.add("pkx", "Peak-day (5 lakh) as a multiple of average day", "x", "={out_day}/{avg}", "burst headroom: scheme launches, month-end loading, festival peaks")
S.add("a_conn", "Connected conversations per year", "n0", "={cyc}*{ai_connect}")
S.add("a_orders", "Orders captured per year", "n0", "={a_conn}*{ai_conv}", bold=True)
S.add("var", "AI variable cost per year (INR)", "INR", "=({a_conn}*{ai_min}*{cpm})+(({cyc}*{ai_attempts}-{a_conn})*{ai_fail_min}*{c_tel})")
S.add("a_agents", "Escalation agents (average staffing)", "n0", "={a_conn}*{esc_rate}*{h_esc_min}/({prod_hours}*60*{days_year})")
S.add("hum", "Escalation staffing cost per year (INR)", "INR", "={a_agents}*{h_cost}*12")
S.add("fix", "Fixed run cost per year (INR)", "INR", "={fixed_year}")
S.add("tot", "Total annual run cost (INR)", "INR", "={var}+{hum}+{fix}", bold=True)
S.add("tot_cr", "  in Rs crore", "INR2", "={tot}/10000000")
S.add("cpo", "All-in cost per order (INR)", "INR2", "={tot}/{a_orders}", bold=True)
S.sec("3. Counterfactual: same call volume by human telecallers")
S.add("h_tc", "Telecallers needed", "n0", "={cyc}/({h_dials}*{days_year})")
S.add("h_ann", "Annual human cost (INR)", "INR", "={h_tc}*{h_cost}*12")
S.add("h_cr", "  in Rs crore", "INR2", "={h_ann}/10000000")
S.add("save", "Annual calling cost avoided vs human-equivalent (INR cr)", "INR2", "=({h_ann}-{tot})/10000000", "theoretical: shows the cost-to-serve gap that makes tail outlets callable", True)
S.sec("4. Revenue and break-even (vs NOT calling these outlets)")
S.add("aov", "AI average order value (INR)", "INR", "={aov_base}*(1+{basket_uplift})+{cs_offer_rate}*{cs_accept}*{cs_value}")
S.add("gmv", "AI-assisted order value per year (INR cr)", "INR2", "={a_orders}*{aov}/10000000", "SANITY CHECK: compare with Marico's actual GT secondary sales for the same outlets", True)
S.add("inc", "Incremental order value per year (INR cr)", "INR2", "={gmv}*{incr_scale}")
S.add("contrib", "Incremental gross contribution per year (INR cr)", "INR2", "={inc}*{realis}*{gm}", bold=True)
S.add("net", "Net annual benefit after run cost (INR cr)", "INR2", "={contrib}-{tot_cr}", bold=True)
S.add("be", "Break-even incrementality (share of AI order value that must be new)", "%", "={tot_cr}/({gmv}*{realis}*{gm})", "AI pays for itself if true incrementality exceeds this", True)
S.add("pay", "Payback on one-time build (months)", "n", "=IF({net}>0,{build}/10000000/{net}*12,\"n/a (net <= 0)\")")
S.add("univ5", "Outlet universe implied if 5 lakh/day were SUSTAINED", "n0", "={out_day}*{work_days}/(30/{cycle_days})", "context only: why 5 lakh/day is sized as peak capacity")

# ============================================================ Sensitivity (closed-form formulas on Base column E)
Z = wb.create_sheet("Sensitivity")
Z["A1"] = "Sensitivities (Base case). All cells are formulas."; Z["A1"].font = Font(name="Arial", size=12, bold=True)
Z["A3"] = "1) AI cost per order (INR) vs call length and all-in cost per minute"; Z["A3"].font = BOLD
mins = [1.5, 2.0, 2.5, 3.0, 4.0]; cpms = [1.5, 2.0, 2.7, 3.5, 5.0]
Z.cell(row=4, column=1, value="min per call \\ INR per min").font = BOLD
for j, c in enumerate(cpms): x = Z.cell(row=4, column=2 + j, value=c); x.font = INPUT; x.number_format = "0.00"
for i, m in enumerate(mins):
    x = Z.cell(row=5 + i, column=1, value=m); x.font = INPUT
    for j in range(len(cpms)):
        col = get_column_letter(2 + j)
        f = (f"=(($A{5+i}*{col}$4*{A('ai_connect','E')}+({A('ai_attempts','E')}-{A('ai_connect','E')})*{A('ai_fail_min','E')}*{A('c_tel','E')}"
             f"+{A('ai_connect','E')}*{A('esc_rate','E')}*{A('h_esc_min','E')}*{A('h_cost','E')}/({A('work_days','E')}*{A('prod_hours','E')}*60)))"
             f"/({A('ai_connect','E')}*{A('ai_conv','E')})")
        c = Z.cell(row=5 + i, column=2 + j, value=f); c.number_format = '0.0'; c.font = B
Z["A12"] = "2) Annual net benefit for the planning universe (INR cr) vs incrementality and AI connect rate"; Z["A12"].font = BOLD
incs = [0.03, 0.06, 0.09, 0.12, 0.20]; cons = [0.40, 0.50, 0.55, 0.62, 0.70]
Z.cell(row=13, column=1, value="incrementality \\ connect rate").font = BOLD
for j, c in enumerate(cons): x = Z.cell(row=13, column=2 + j, value=c); x.font = INPUT; x.number_format = "0%"
for i, inc in enumerate(incs):
    x = Z.cell(row=14 + i, column=1, value=inc); x.font = INPUT; x.number_format = "0%"
    for j in range(len(cons)):
        col = get_column_letter(2 + j); cn = f"{col}$13"
        cyc = f"({A('universe','E')}*(1-{A('dnc_share','E')})*12*(30/{A('cycle_days','E')}))"
        aov = f"({A('aov_base','E')}*(1+{A('basket_uplift','E')})+{A('cs_offer_rate','E')}*{A('cs_accept','E')}*{A('cs_value','E')})"
        gmv = f"({cyc}*{cn}*{A('ai_conv','E')}*{aov}/10000000)"
        var = f"(({cyc}*{cn}*{A('ai_min','E')}*Scale_5L_per_day!$E${S.R['cpm']})+(({cyc}*{A('ai_attempts','E')}-{cyc}*{cn})*{A('ai_fail_min','E')}*{A('c_tel','E')}))"
        esc = f"({cyc}*{cn}*{A('esc_rate','E')}*{A('h_esc_min','E')}/({A('prod_hours','E')}*60*{A('days_year','E')}))*{A('h_cost','E')}*12"
        f = f"=$A{14+i}*{gmv}*{A('realis','E')}*{A('gm','E')}-({var}+{esc}+{A('fixed_year','E')})/10000000"
        c = Z.cell(row=14 + i, column=2 + j, value=f); c.number_format = '0.0;[Red]-0.0'; c.font = B
Z["A21"] = "3) Funnel: AI orders per 1,000 outlets vs connect rate and conversion"; Z["A21"].font = BOLD
convs = [0.20, 0.25, 0.32, 0.38]; Z.cell(row=22, column=1, value="conversion \\ connect").font = BOLD
for j, c in enumerate(cons): x = Z.cell(row=22, column=2 + j, value=c); x.font = INPUT; x.number_format = "0%"
for i, cv in enumerate(convs):
    x = Z.cell(row=23 + i, column=1, value=cv); x.font = INPUT; x.number_format = "0%"
    for j in range(len(cons)):
        col = get_column_letter(2 + j)
        c = Z.cell(row=23 + i, column=2 + j, value=f"=1000*(1-{A('dnc_share','E')})*{col}$22*$A{23+i}"); c.number_format = '0'; c.font = B
Z["A28"] = f"Compare: human status quo orders per 1,000 outlets (Base)"; Z["A28"].font = B
Z["B28"] = f"=Funnel_per_1000!E{F.R['h_orders']}"; Z["B28"].number_format = '0'
Z.column_dimensions["A"].width = 44
for j in range(2, 8): Z.column_dimensions[get_column_letter(j)].width = 14

# ============================================================ Summary (first sheet after README)
Y = wb.create_sheet("Summary", 0)
Y["A1"] = "Marico AI Telecalling - business case summary"; Y["A1"].font = Font(name="Arial", size=14, bold=True)
Y["A2"] = "All figures are live links to the calc sheets. Blue inputs on 'Assumptions' drive everything. Not Marico data - synthetic dataset + labelled assumptions."; Y["A2"].font = Font(name="Arial", size=9, italic=True)
header(Y, 4, ["Metric", "Unit", "Conservative", "Base", "Aggressive"], [62, 8, 16, 16, 16])
items = [("Per 1,000 outlets, per call cycle", None, None),
         ("Human orders", "n", ("Funnel_per_1000", "h_orders")), ("AI orders", "n", ("Funnel_per_1000", "a_orders")), ("Order uplift", "%", ("Funnel_per_1000", "d_orders_pct")),
         ("Human cost per order (INR)", "INR2", ("Funnel_per_1000", "h_cpo")), ("AI cost per order (INR)", "INR2", ("Funnel_per_1000", "a_cpo")), ("Cost-per-order reduction", "%", ("Funnel_per_1000", "cpo_cut")),
         ("AI average order value (INR)", "INR", ("Funnel_per_1000", "a_aov")), ("Incremental gross contribution (INR)", "INR", ("Funnel_per_1000", "contrib")),
         ("Total benefit per 1,000 outlets (INR)", "INR", ("Funnel_per_1000", "benefit")),
         ("Peak capacity: 5 lakh outlets in one day", None, None),
         ("Peak concurrent call lines", "n0", ("Scale_5L_per_day", "lines")), ("Human escalation agents on shift", "n0", ("Scale_5L_per_day", "agents")),
         ("Variable cost of the peak day (INR lakh)", "INR2", ("Scale_5L_per_day", "dayvar")),
         ("Annual P&L for the assumed AI-served universe", None, None),
         ("Outlets served", "n0", ("Scale_5L_per_day", "uni")), ("Orders per year", "n0", ("Scale_5L_per_day", "a_orders")),
         ("Total annual run cost (INR cr)", "INR2", ("Scale_5L_per_day", "tot_cr")), ("All-in cost per order (INR)", "INR2", ("Scale_5L_per_day", "cpo")),
         ("Human-equivalent annual cost (INR cr)", "INR2", ("Scale_5L_per_day", "h_cr")),
         ("AI-assisted order value (INR cr)", "INR2", ("Scale_5L_per_day", "gmv")),
         ("Break-even incrementality", "%", ("Scale_5L_per_day", "be")), ("Assumed incrementality", "%", ("A", "incr_scale")),
         ("Net annual benefit (INR cr)", "INR2", ("Scale_5L_per_day", "net"))]
r = 5
for lab, unit, ref in items:
    if ref is None:
        c = Y.cell(row=r, column=1, value=lab); c.font = BOLD
        for j in range(1, 6): Y.cell(row=r, column=j).fill = fill(GREY)
    else:
        Y.cell(row=r, column=1, value=lab).font = B; Y.cell(row=r, column=2, value=unit).font = B
        for j, col in zip((3, 4, 5), "DEF"):
            f = f"={A(ref[1], col)}" if ref[0] == "A" else f"={(F if ref[0]=='Funnel_per_1000' else S).ref(ref[1], col)}"
            c = Y.cell(row=r, column=j, value=f); c.font = B; c.number_format = FMT[unit]
    r += 1
Y.cell(row=r + 1, column=1, value="Reading guide").font = BOLD
for k, t in enumerate(["1. The pilot-level economics (per 1,000 outlets) come from reach: more outlets contacted inside their preferred window, at ~Rs 20-30 per order vs ~Rs 100.",
                       "2. In the annual P&L the swing factor is incrementality: the share of AI-assisted order value that is genuinely new. Break-even is shown explicitly; 5 lakh/day is sized as peak capacity.",
                       "3. Every conversion/connect/incrementality number is an ASSUMPTION until the A/B pilot (AI vs human vs control) measures it.",
                       "4. Do-Not-Call share, AOV, purchase cycle, peak-window share, basket headroom and cross-sell value are derived from the supplied workbook."], 1):
    Y.cell(row=r + 1 + k, column=1, value=t).font = B
Y.sheet_view.showGridLines = False

# ============================================================ KPIs
K = wb.create_sheet("KPIs_Pilot")
header(K, 1, ["KPI", "Definition", "Pilot target (base)", "Go/No-go gate"], [30, 62, 20, 36])
for i, row_ in enumerate([
    ("Contact rate", "Connected / eligible outlets after retries", ">= 50%", "<40% -> fix windows/dialler"),
    ("Order conversion", "Orders / connected calls", ">= 30%", ">= human control - 3 pts"),
    ("Order accuracy", "Orders with zero SKU/qty/price defects (human QA sample)", ">= 99%", "<98% blocks scale-up"),
    ("Incremental order value", "AI cohort minus control cohort per outlet-month", "> break-even incrementality", "Must exceed break-even % on Scale sheet"),
    ("Average order value", "Order value per order vs control", "+8%", ">= +3%"),
    ("Cross-sell acceptance", "Accepted offers / offers made", "18%", "<8% -> redesign offers"),
    ("Assortment depth", "Distinct SKUs per outlet per month vs control", "+0.5 SKU", ">0"),
    ("Escalation rate", "Escalated / connected", "<= 12%", ">20% -> retrain"),
    ("Cost per order", "All-in AI cost / orders", "<= Rs 30", "<= 50% of human CPO"),
    ("Retailer experience", "Post-call CSAT / opt-out rate", "CSAT >= 4/5, opt-out < 2%", "opt-out > 3% pauses"),
    ("Compliance", "DNC breaches, consent-line delivery", "0 / 100%", "any breach pauses")], 2):
    for j, v in enumerate(row_, 1): c = K.cell(row=i, column=j, value=v); c.font = B; c.alignment = Alignment(wrap_text=True, vertical="top")

wb.move_sheet("Assumptions", offset=-(wb.sheetnames.index("Assumptions") - 1))
order = ["Summary", "Assumptions", "Funnel_per_1000", "Scale_5L_per_day", "Sensitivity", "KPIs_Pilot", "Pilot_100", "Retailers"]
wb._sheets = [wb[n] for n in order]
out = os.path.join(config.OUT, "Marico_AI_Telecalling_Business_Case.xlsx"); wb.save(out); print("saved", out)
