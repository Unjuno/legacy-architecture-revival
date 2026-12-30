# R101 teacher depth-adequacy pilot 002 — Amendment 008

Registered 2026-12-07 before task-data generation, labels, model fits, or scoring. This adds a data-free implementation-equivalence check for the optimized collator; it does not change the registered representation or model.

Before source freeze, the smoke must compare the optimized collator tensor-for-tensor against a deliberately unoptimized independent reference on a batch containing 8 graphs and 20 queries per graph. Require bit-for-bit equality for the 19 node features (including per-query source/target markers), edge source/relation/target arrays, query source/target indices, and D0–D3 embedding IDs. The smoke must also show finite gradients reach the four-row query-head embedding. The same optimized collator is used by the trainer and is timed inside every microprofile iteration.

This check closes the optimization-preservation question raised in Amendment 007. It creates no task rows, labels, fits, predictions, or benchmark outcomes. Data generation remains gated on the complete source freeze and independent source review.
