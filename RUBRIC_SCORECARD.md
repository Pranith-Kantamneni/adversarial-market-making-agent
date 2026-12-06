# Rubric Scorecard

Evidence is intentionally conservative; unimplemented evidence receives zero.

| Item | Awarded | Max | Evidence |
|---|---:|---:|---|
| 1.1 exchange invariants | 5 | 8 | `tests/test_exchange.py` |
| 1.2 risk layer | 5 | 8 | `tests/test_risk.py` |
| 1.3 edge cases | 2 | 8 | invalid/partial/one-sided handling present; broader fuzz gaps |
| 1.4 generalization | 1 | 6 | deterministic 100-seed harness, no perturbation report |
| 1.5 determinism | 5 | 5 | `tests/test_bench.py` |
| 2.1 modular design | 5 | 6 | package boundaries and protocol |
| 2.2 reproducibility | 4 | 6 | pins, Dockerfile, Makefile; Docker not built here |
| 2.3 test quality | 3 | 7 | 9 passing tests; mutation suite not complete |
| 2.4 documentation | 6 | 6 | required documents and checker |
| 3.1 latency | 2 | 5 | benchmark percentiles; not measured wall-clock |
| 3.2 statistics | 3 | 6 | 100 seeds and bootstrap CI; paired tests absent |
| 3.3 ablation | 0 | 5 | not yet implemented |
| 3.4 tournament | 0 | 4 | official protocol unavailable |
| 4.1 defense | 6 | 6 | `DEFENSE.md` |
| 4.2 adaptability | 4 | 5 | centralized dataclasses and documented config path |
| 4.3 explainability | 4 | 5 | derivation docstring and named signals |
| 4.4 honest analysis | 4 | 4 | limitations in submission and defense |

## Total

59 / 100 (honest current score; below-target items remain work).

## Remaining gaps

Broaden property-based risk fuzzing, add train/validation/held-out adversary scenarios, implement six ablations and paired tests, measure real latency, add mutation sanity tests, and validate Docker plus official protocol assumptions.

