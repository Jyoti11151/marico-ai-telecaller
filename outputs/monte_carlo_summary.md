# Monte Carlo summary (20,000 draws)

Net annual benefit (Rs cr), base-case replica = 61.0 (matches Excel).

- P10 25.8 | P50 62.1 | P90 124.1 | mean 69.6
- P(net > 0) = 100.0%; P(loss > Rs 5 cr) = 0.0%
- Largest swings (cons -> aggr, one input at a time): [('incr_scale', 24.9, 109.2), ('universe', 27.5, 105.7), ('ai_conv', 45.2, 74.6), ('ai_connect', 48.8, 69.6), ('gm', 53.0, 65.8), ('basket_uplift', 55.8, 65.6)]

Pilot power: control order rate 10%, detect +3 pts at alpha 0.05, power 0.8 -> 1,772 outlets per arm (5,316 for AI / human / control).
Headline run: Gaussian copula, shared-factor correlation 0.6 (bad outcomes cluster). Independent-draw run for comparison: {'p10': 34.4, 'p50': 61.2, 'p90': 99.8, 'prob_positive': 1.0}

Caveat: inputs follow triangular distributions built from the conservative/base/aggressive columns - these are assumptions, not estimated distributions.
