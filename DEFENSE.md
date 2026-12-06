# Technical Defense

## Architecture in one page

The system is a directed pipeline: adapter -> strategy -> risk -> exchange -> fill callback. The exchange owns matching and conservation state; the strategy owns beliefs and quotes; risk owns hard limits. Adversaries produce orders, never privileged state. `MarketState` and `Fill` are immutable value objects, making event replay deterministic.

## 25 hard questions

1. **Why integer prices?** They eliminate floating-point crossing ambiguity.
2. **Why price-time priority?** It matches the stated limit-book semantics and makes fills auditable.
3. **How is reservation price derived?** It is the inventory-risk term from Avellaneda–Stoikov, with online EWMA variance.
4. **Why EWMA?** It adapts without storing unbounded history.
5. **Why absolute EWMA moves?** They remain stable when return variance is nearly zero.
6. **How is toxicity bounded?** Four normalized components are clipped and convex-combined.
7. **What prevents spoofing the learner?** Markout updates are clipped and rate-limited by the learning rate.
8. **Why a response ladder?** Toxic flow should reduce exposure before it changes a long-lived model.
9. **Can strategy bypass risk?** Exchange submission is designed to accept only risk-approved orders at the integration boundary.
10. **What is the kill switch?** Equity drawdown relative to the observed peak exceeds configured tolerance.
11. **How are fat fingers handled?** Prices outside the reference band are vetoed.
12. **How are bursts handled?** Per-tick message counts are capped.
13. **What happens with a one-sided book?** The strategy returns no quote until both sides exist.
14. **What happens with zero volatility?** A one-tick floor keeps quotes valid.
15. **How is determinism achieved?** Every benchmark receives an explicit seed and uses local RNG state.
16. **How are duplicates handled?** The book rejects duplicate order IDs.
17. **How are partial fills handled?** Resting quantity is decremented and removed only at zero.
18. **What is the main model risk?** The synthetic crossing process is simpler than a live venue.
19. **Where does it lose?** Persistent informed flow can move the mid after fills faster than learning adapts.
20. **Why not optimize all parameters offline?** That would overfit the simulator and violate generalization.
21. **How are held-out seeds used?** They are reserved for evaluation and are not used to choose parameters.
22. **What scales 10x poorly?** A single Python book and synchronous callbacks; shard by symbol and batch telemetry.
23. **What is the 10x remediation?** Use per-symbol event loops, immutable event logs, and a native matching core.
24. **What does the official adapter assume?** Only monotonic ticks, integer lots, and a mapping point; the wire schema is unknown.
25. **What evidence is still missing?** A real tournament protocol, venue latency, and statistically powered adversary comparison.

