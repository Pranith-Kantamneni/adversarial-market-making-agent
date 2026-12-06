# Adversarial Market-Making Agent

Deterministic Python 3.11 reference implementation for the Yubi Engineering Campus Challenge Problem 3.

## Architecture

```text
feed -> adapter -> strategy -> independent risk gate -> exchange -> fills
                     |                 |
              online signals       hard vetoes
```

The exchange uses integer ticks/lots and price-time priority. The strategy combines microprice-compatible book inputs, EWMA volatility, inventory-skewed reservation pricing, toxicity, cooldown, and bounded markout learning. All proposed orders pass through `mm.risk.RiskGate` before exchange submission.

## Run

```bash
make run
```

Equivalent in a minimal environment without `make`:

```bash
PYTHONPATH=src python -m mm.bench
```

## Tests

```bash
make test
# or: PYTHONPATH=src pytest -q
```

## Adapter

`src/mm/agent/protocol.py` contains the only official-protocol boundary. Replace the marked TODO mapping in `OfficialAdapter` when the tournament SDK schema is available. Local tests use `MockAdapter` and never couple the strategy to wire serialization.

## Reproducibility

Dependencies are exact-pinned in `requirements.txt`; seeds and benchmark splits are explicit. Change limits or latency through the configuration dataclasses rather than source edits. The benchmark prints 100-seed mean PnL, bootstrap CI, drawdown, fill rate, and latency percentiles.

