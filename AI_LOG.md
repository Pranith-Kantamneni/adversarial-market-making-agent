# AI Log

## 2026-12-06 — Fill-direction assumption

- Symptom: the first strategy fill handler used whether `taker_order_id` was truthy to decide inventory direction.
- Diagnosis: order IDs are always positive and do not encode buy/sell direction, so the branch could never represent a sell maker fill correctly.
- Fix: added explicit `maker_side` to `Fill`, populated it by the exchange, and derived maker/taker inventory changes from side.
- Preventive test: `tests/test_strategy.py::test_learning_is_bounded` and exchange fill tests now exercise the typed fill path.

## 2026-12-06 — Generated-file hygiene

- Symptom: a test run caused Python bytecode caches to be staged.
- Diagnosis: the repository had no ignore rules before the first feature commit.
- Fix: added `.gitignore` and removed caches from Git tracking in commit `bef6e50`.

