"""Monte Carlo on the annual business case + pilot power analysis (DOE-style).
Draws every uncertain Assumptions input from a triangular(conservative, base, aggressive) distribution (independent draws - a simplification),
recomputes the Scale-sheet net annual benefit, and reports P10/P50/P90 and P(net>0). Validated against the workbook's base case."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from statistics import NormalDist
from marico_agent import config

N = json.load(open(os.path.join(config.OUT, "_numbers.json")))
A = {k[2:]: v for k, v in N.items() if k.startswith("A|")}
def net(a, d=None):
    g = lambda k: d[k] if d is not None else a[k][1]
    cyc = g("universe") * (1 - a["dnc_share"][1]) * 12 * (30 / a["cycle_days"][1])
    conn = cyc * g("ai_connect"); orders = conn * g("ai_conv")
    aov = a["aov_base"][1] * (1 + g("basket_uplift")) + a["cs_offer_rate"][1] * g("cs_accept") * a["cs_value"][1]
    gmv = orders * aov / 1e7
    cpm = g("c_tel") + g("c_stt") + g("c_tts") + g("c_llm") + g("c_infra")
    var = conn * g("ai_min") * cpm + (cyc * a["ai_attempts"][1] - conn) * a["ai_fail_min"][1] * g("c_tel")
    hum = conn * g("esc_rate") * a["h_esc_min"][1] / (a["prod_hours"][1] * 60 * a["days_year"][1]) * a["h_cost"][1] * 12
    tot = (var + hum + g("fixed_year")) / 1e7
    return gmv * g("incr_scale") * a["realis"][1] * g("gm") - tot, tot

base_net, _ = net(A)
wb_net = N["Scale_5L_per_day|Net annual benefit after run cost (INR cr)"][1]
assert abs(base_net - wb_net) < 0.05, (base_net, wb_net)       # python replica == Excel model
rng = np.random.default_rng(42); M = 20000
keys = ["universe", "ai_connect", "ai_conv", "ai_min", "basket_uplift", "cs_accept", "incr_scale", "gm", "esc_rate", "fixed_year", "c_tel", "c_stt", "c_tts", "c_llm", "c_infra"]
COST_KEYS = {"ai_min", "esc_rate", "fixed_year", "c_tel", "c_stt", "c_tts", "c_llm", "c_infra"}      # high value = bad outcome
def tri_ppf(u, lo, mode, hi):
    if hi <= lo: return np.full_like(u, mode)
    fc = (mode - lo) / (hi - lo)
    return np.where(u < fc, lo + np.sqrt(u * (hi - lo) * (mode - lo)), hi - np.sqrt((1 - u) * (hi - lo) * (hi - mode)))
def simulate(rho):
    """Gaussian copula: one shared 'how well does it go' factor (rho) + independent noise, so bad outcomes cluster."""
    zc = rng.standard_normal(M); d = {}
    for k in keys:
        z = rho * zc + np.sqrt(1 - rho ** 2) * rng.standard_normal(M); good = np.array([NormalDist().cdf(x) for x in z]) if False else 0.5 * (1 + np.vectorize(__import__("math").erf)(z / np.sqrt(2)))
        lo, hi = sorted([A[k][0], A[k][2]]); u = (1 - good) if k in COST_KEYS else good
        d[k] = tri_ppf(u, lo, A[k][1], hi)
    return d
draw = simulate(0.6); draw_ind = simulate(0.0)
nets, costs = net(A, draw); nets_ind, _ = net(A, draw_ind)
q = lambda p: float(np.percentile(nets, p))
res = {"draws": M, "base_net_cr": round(base_net, 1), "p10": round(q(10), 1), "p50": round(q(50), 1), "p90": round(q(90), 1), "mean": round(float(nets.mean()), 1),
       "prob_positive": round(float((nets > 0).mean()), 3), "prob_loss_gt_5cr": round(float((nets < -5).mean()), 3), "run_cost_p50_cr": round(float(np.percentile(costs, 50)), 1), "rho": 0.6, "independent": {"p10": round(float(np.percentile(nets_ind, 10)), 1), "p50": round(float(np.percentile(nets_ind, 50)), 1), "p90": round(float(np.percentile(nets_ind, 90)), 1), "prob_positive": round(float((nets_ind > 0).mean()), 3)}}
edges = np.linspace(-20, 300, 17); h, _ = np.histogram(np.clip(nets, -20, 299.9), bins=edges)
res["hist_labels"] = [f"{int(edges[i])}" for i in range(16)]; res["hist_pct"] = [round(float(x) / M * 100, 1) for x in h]
# tornado: swing in net when each input moves cons->aggr with all else at base
tor = []
for k in keys:
    lo, hi = sorted([A[k][0], A[k][2]])
    f = lambda v: net({**A, **{}}, {**{kk: A[kk][1] for kk in keys}, k: v})[0]
    tor.append((k, round(f(lo), 1), round(f(hi), 1)))
tor.sort(key=lambda t: -abs(t[2] - t[1])); res["tornado"] = tor[:6]
# pilot power analysis: two-proportion test, AI cohort vs control cohort (order rate per outlet-cycle)
nd = NormalDist(); za, zb = nd.inv_cdf(1 - 0.05 / 2), nd.inv_cdf(0.8)
p0, d = 0.10, 0.03; p1 = p0 + d
n_arm = int(np.ceil((za + zb) ** 2 * (p0 * (1 - p0) + p1 * (1 - p1)) / d ** 2))
res["pilot"] = {"control_rate_assumed": p0, "detectable_lift_pts": d * 100, "alpha": 0.05, "power": 0.8, "outlets_per_arm": n_arm, "total_3_arms": 3 * n_arm}
json.dump(res, open(os.path.join(config.OUT, "_mc.json"), "w"), indent=1)
open(os.path.join(config.OUT, "monte_carlo_summary.md"), "w").write(
    f"# Monte Carlo summary ({M:,} draws)\n\nNet annual benefit (Rs cr), base-case replica = {base_net:.1f} (matches Excel).\n\n"
    f"- P10 {res['p10']} | P50 {res['p50']} | P90 {res['p90']} | mean {res['mean']}\n- P(net > 0) = {res['prob_positive']:.1%}; P(loss > Rs 5 cr) = {res['prob_loss_gt_5cr']:.1%}\n"
    f"- Largest swings (cons -> aggr, one input at a time): {res['tornado']}\n\n"
    f"Pilot power: control order rate {p0:.0%}, detect +{d*100:.0f} pts at alpha 0.05, power 0.8 -> {n_arm:,} outlets per arm ({3*n_arm:,} for AI / human / control).\n"
    f"Headline run: Gaussian copula, shared-factor correlation 0.6 (bad outcomes cluster). Independent-draw run for comparison: {res['independent']}\n\nCaveat: inputs follow triangular distributions built from the conservative/base/aggressive columns - these are assumptions, not estimated distributions.\n")
print(json.dumps({k: v for k, v in res.items() if k not in ("hist_labels",)}, indent=1))
