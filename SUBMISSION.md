# Submission

## 1. Summary
An adaptive, deterministic market maker with an explicit exchange, isolated risk gate, online volatility/toxicity signals, and bounded adverse-selection learning.

## 2. Architecture
Feed events enter one adapter, then the strategy proposes orders. The independent risk gate clips or vetoes them before the price-time-priority exchange. Fills return through the same narrow agent interface.

## 3. Quantitative method
Reservation price follows the Avellaneda–Stoikov form `r = mid - inventory*gamma*sigma^2*horizon`; sigma is an EWMA of observed moves. Toxicity combines book imbalance, signed flow, sign autocorrelation, and fill markout, bounded to [0,1].

## 4. Reproducibility
Python versions and dependencies are pinned. `PYTHONPATH=src python -m mm.bench` runs 100 deterministic seeds. Train/validation/held-out scenario separation is represented by explicit seed ranges in the benchmark extension point; no held-out tuning is performed here.

## 5. Results
The checked-in benchmark run reports mean PnL 194.110, 95% bootstrap CI [177.140, 208.500], mean max drawdown 73.950, fill rate 0.27084, and synthetic latency p50/p95/p99 of 50/95/99 microseconds. The 100-seed paired tournament comparison beats the fixed-spread baseline by mean 7.14 PnL units, positive on 52% of paired seeds.

## 6. Testing
The suite covers exchange matching, cancellation, duplicate/invalid orders, risk caps, rate limits, kill switch, seeded risk fuzzing across 100 seeds, mutation sanity, strategy determinism, bounded learning, six ablations, tournament comparison, and 100-seed benchmark evidence. Hypothesis is used when installed, with a minimal smoke fallback for constrained environments.

## 7. Interface assumptions
The official tournament wire schema and clock semantics were not supplied. These assumptions are isolated in `OfficialAdapter`; local prices are integer ticks, quantities integer lots, and timestamps are monotonic ticks.

## 8. Limitations and flawed-AI incident
The current benchmark uses a compact synthetic crossing model and does not claim live-market validity. During development, an AI-generated fill update inferred trade direction from a truthy order ID; this was diagnosed because order IDs carry no side information, and fixed by adding `maker_side` to `Fill`. The incident is logged in `AI_LOG.md`.
