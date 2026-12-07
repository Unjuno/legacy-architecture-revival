# R101 teacher depth-adequacy pilot 002 — Amendment 001

Registered 2026-12-07, before implementation, task-row generation, labels, fitting, or scoring. This amendment clarifies the frozen pilot-002 protocol; it does not inspect or reuse attempt-004 outcomes beyond the already reported failure and does not alter its results. The overall research objective remains ACTIVE.

## Reason

Code-level review of pilot 001 found that its teacher scorer did not consume the query-head ID, although the pilot-002 preregistration described a derived-head embedding. The pilot-002 probe description also used both “64 pair vectors” and four-head outputs without fixing whether that meant 64 scalar outputs or 64 four-bit vectors. These are material interface ambiguities: an implementation choice would change the tested model and exact-table gate.

## Prospective clarifications

1. **Teacher input:** D0–D3 are mapped to embedding IDs 0–3 and supplied as an explicit query input. The query scorer combines source, target, absolute difference, product, and a learned 4-dimensional derived-head embedding. The model remains attention-free, with the registered 19 node features, five relation-specific message-passing rounds, width 64, ReLU updates, and width-64 query hidden layer. Pilot-001 code cannot be called unchanged because query-head identity must affect predictions.
2. **Probe target:** For every program and each of 64 ordered relation pairs `(a,b)`, query all four heads at the designated endpoints. The target is a four-bit vector: exactly the rule head whose body equals `(a,b)` receives a positive bit; all other head bits are negative. Thus the exact table comprises 64 vectors × 4 bits = 256 binary decisions; exact recovery requires every bit correct for every seed.
3. **Query/head and cell accounting:** The ten strata are exactly `(D0,1)`, `(D1,1..2)`, `(D2,1..3)`, `(D3,1..4)`. Each contributes one positive and one negative query per graph. Hence each graph has 20 queries total, split by head as 2/4/6/8 queries for D0/D1/D2/D3. Each of the 90 program × initialization-seed × head/depth cells scores its two queries per development graph; graph IDs are resampled as clusters separately within each fixed cell.
4. **Depth-1 rule support:** Each program has only the four registered chain rules. A depth-1 Dk witness for k>0 consists of an extensional D(k−1) edge plus the registered Dk rule's base edge. No additional base-only rules are introduced. The deeper witness recursively derives D(k−1) at depth d−1 and applies the same chain rule once.

## Decision boundary

The H, split sizes/seeds, graph size and edge counts, witness/distractor counts, optimizer and fit budget, bootstrap gate, zero-logit threshold, and pre-data/no-confirmation boundary remain as registered in [pilot 002](R101_TEACHER_DEPTH_PILOT_002_PREREGISTRATION.md). Amendment 001 creates no code, rows, labels, fits, predictions, or scores. Next permitted step: implement the clarified data-free mechanics, independent code/input audits, and CPU profile; freeze source and obtain independent source review before generating any graph rows. H1/H2/H3 remain NOT_RUN.
