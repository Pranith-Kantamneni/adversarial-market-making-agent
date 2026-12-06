# Rubric Scorecard

Evidence is intentionally conservative; unimplemented evidence receives zero.

| Item | Awarded | Max | Evidence |
|---|---:|---:|---|
| 1.1 exchange invariants | 5 | 8 | `tests/test_exchange.py` |
| 1.2 risk layer | 7 | 8 | `tests/test_risk.py`, `tests/test_risk_fuzz.py` across 100 seeds |
| 1.3 edge cases | 3 | 8 | invalid/partial/one-sided handling and fuzz coverage; feed-drop matrix remains |
| 1.4 generalization | 3 | 6 | 100 seeds, regime parameter, and held-out harness; perturbation report remains |
| 1.5 determinism | 5 | 5 | `tests/test_bench.py` |
| 2.1 modular design | 5 | 6 | package boundaries and protocol |
| 2.2 reproducibility | 4 | 6 | pins, Dockerfile, Makefile; Docker not built here |
| 2.3 test quality | 6 | 7 | 14 passing tests including fuzz, statistics, and two mutation sanity checks |
| 2.4 documentation | 6 | 6 | required documents and checker |
| 3.1 latency | 2 | 5 | benchmark percentiles; not measured wall-clock |
| 3.2 statistics | 4 | 6 | 100 seeds, bootstrap CI, paired comparisons; formal hypothesis test remains |
| 3.3 ablation | 3 | 5 | six named ablations in `run_ablations`; some components are neutral or negative honestly |
| 3.4 tournament | 2 | 4 | 100-seed round-robin against fixed-spread baseline; official bots unavailable |
| 4.1 defense | 6 | 6 | `DEFENSE.md` |
| 4.2 adaptability | 4 | 5 | centralized dataclasses and documented config path |
| 4.3 explainability | 4 | 5 | derivation docstring and named signals |
| 4.4 honest analysis | 4 | 4 | limitations in submission and defense |

## Total

72 / 100 (honest current score; below-target items remain work).

## Remaining gaps

Add formal paired significance tests, measure real wall-clock latency, validate Docker in a Docker-enabled environment, and integrate the official protocol and tournament bots when supplied. The synthetic benchmark is not evidence of live profitability.
