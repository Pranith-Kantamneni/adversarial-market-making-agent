# Adversarial Market-Making Agent Plan

## Objective

Build a deterministic, general-purpose market-making agent for the Yubi Engineering Campus Challenge. The implementation will favor explicit interfaces, online adaptation, reproducible experiments, and tests that demonstrate the exchange and risk invariants rather than relying on hardcoded market scenarios.

## Architecture

```text
market feed -> adapter -> agent.on_tick(state)
                              |
                       adaptive strategy
                              |
                    independent risk veto/clip
                              |
                    exchange matching engine
                              |
                fills/events -> agent.on_fill
```

- `src/exchange/`: price-time-priority limit order book, matching, cancels, partial fills, latency, and conservation accounting.
- `src/agent/`: narrow agent protocol and adapters. The official tournament adapter is isolated and marked with a TODO for the official wire schema; a mock adapter drives local tests.
- `src/strategy/`: fair value, Avellaneda–Stoikov reservation pricing, online volatility, toxicity, response ladder, adverse-selection learning, and opponent signals.
- `src/risk/`: a dependency direction from proposed actions into an independent risk gate. Inventory, notional, size, price-band, drawdown, and message-rate controls are enforced here.
- `src/adversaries/`: seeded noise, informed, momentum, spoofer, quote-stuffer, competing-MM, and regime-switching flow generators.
- `src/bench/`: deterministic simulation, metrics, bootstrap confidence intervals, paired comparisons, ablations, tournament round-robin, and latency reporting.
- `tests/`: unit, edge, property-based, statistical, determinism, runtime, import-boundary, and mutation sanity tests.
- `scripts/`: submission checker and reproducible benchmark helpers.

## Phases and rubric targets

### Phase 0 — contract and reproducibility skeleton

Create this plan, repository layout, exact dependency pins, configuration model, documentation templates, and deterministic seed policy. Targets 2.2, 2.4, and 4.2. No strategy behavior is tuned in this phase.

### Phase 1 — exchange, risk, and interfaces

Implement the matching engine, order and fill models, latency queue, agent protocol, mock/official adapters, and independent risk layer. Add invariant/property tests, edge-case tests, mutation sanity tests, and the import-boundary test. Targets 1.1, 1.2, 1.3, 2.1, 2.3, and 4.3.

### Phase 2 — adaptive strategy and adversaries

Implement microprice and imbalance, online EWMA volatility, documented Avellaneda–Stoikov reservation pricing, toxicity signals and rolling thresholds, response ladder, bounded markout learning, opponent awareness, and all adversary/regime generators. Test held-out regimes and parameter perturbations. Targets 1.3, 1.4, 3.3, 4.2, and 4.3.

### Phase 3 — benchmark and quantitative evidence

Build the benchmark harness and metrics, run train/validation/held-out splits over at least 100 seeds, calculate bootstrap CIs and paired tests, produce the six required ablations, tournament comparisons, and latency profiling. After this phase, score the rubric and fix any item below 80% of its maximum before continuing. Targets 1.4, 1.5, 2.2, 3.1, 3.2, 3.3, and 3.4.

### Phase 4 — defense and final audit

Write evidence-backed README, SUBMISSION, DEFENSE, AI_LOG, and RUBRIC_SCORECARD documents. Run `scripts/check_submission.py`, the complete test suite, Docker/build checks, and the under-three-minute end-to-end run. Re-score every rubric item honestly, list remaining gaps, print the final SHA, and verify the working tree. Targets 2.2, 2.3, 2.4, 4.1, 4.4, and all hard constraints.

## Five biggest risks and mitigations

1. **A plausible strategy overfits the simulator.** Keep parameters adaptive or calibrated online, separate train/validation/held-out seeds and regimes, run perturbation tests, and publish failures instead of selecting only favorable seeds.
2. **The risk layer is accidentally bypassable.** Keep it in a separate package with one-way dependencies, expose only a gated submission path, and fuzz every adversary against hard caps and kill-switch behavior.
3. **Exchange bookkeeping hides an invariant bug.** Use small explicit state transitions, conservation assertions, Hypothesis streams, duplicate/out-of-order edge cases, and mutation tests that must fail when protections are removed.
4. **Performance evidence is not credible or reproducible.** Seed every RNG, serialize benchmark output, use paired seed comparisons and bootstrap intervals, record environment/latency settings, and enforce the runtime budget in a test.
5. **The official tournament protocol is underspecified.** Isolate all protocol assumptions in one adapter, label the TODO at the boundary, provide a mock adapter, and document the exact assumptions in the final submission.

## Commit checkpoints

Each phase ends with green tests, a concise commit, and an attempted push when a remote is configured. If no remote is supplied, the commit remains local and the missing push is recorded as an explicit delivery gap rather than silently treated as complete.

