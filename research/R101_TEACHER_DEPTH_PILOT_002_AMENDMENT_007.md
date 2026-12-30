# R101 teacher depth-adequacy pilot 002 — Amendment 007

Registered 2026-12-07 before task-data generation or fitting. This freezes what the pre-data CPU profile counts. No pilot outcome or task data were inspected.

The CPU-cap projection must include the full per-batch path actually used by `train.py`: graph feature construction/collation, forward pass, binary cross entropy, backward pass, optimizer update, and development collation/forward/loss. The microprofile rebuilds the collated tensors inside each timed iteration; it must not time only the model over a cached batch. It may use an optimized collator that computes query-independent degree features once per graph and then duplicates them with per-query source/target markers, provided its tensors are bit-for-bit equal to a deliberately unoptimized independent reference for node features, edge indices, query endpoints, and head IDs. This equivalence is checked in the data-free smoke. The optimized collator is used by the frozen trainer and included in the source hash.

Previous pre-data profiles 005–009 measured model compute with collation excluded. Preserve their reports as exploratory estimates, but do not use them to clear the registered CPU-cap gate. Attempt 010 is the first profile under this full-path accounting. No task rows, labels, fits, or scores are produced by this amendment.
