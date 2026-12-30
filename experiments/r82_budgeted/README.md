# R82 budgeted order-invariant typed-record H1 screen

This is a separate, development-only implementation of the preregistered R82 budgeted screen. It does not alter the historical `experiments/r82_typed_ir/` implementation or any prior result archive.

The design fixes nine fit networks (`8200–8208`, 200 QEs each), sixteen development networks (`9300–9315`, 64 QEs each), three paired model seeds (`101`, `113`, `127`), and two epochs. The B route parses conjunction pairs independent of input order and canonicalizes them by network schema order before compiling to ProbLog. Confirmation generation is not supported.

## Source freeze and execution order

The preregistered design is in `research/R82_ORDER_INVARIANT_H1_BUDGETED_PREREGISTRATION_20261226.md`, with [amendment 001](../../research/R82_ORDER_INVARIANT_H1_BUDGETED_AMENDMENT_001_20261226.md) fixing fresh aliases and templates. Keep this order:

1. Run `tokenizer_preflight.py` with the pinned local tokenizer and `verify_mechanics.py` in the pinned environment. It checks 32 pair-order permutations and rejects eight malformed records without task data.
2. Run the exact data-free resource profile against the committed source and pinned local model. Do not generate data unless the 15%-margin projection is at most 32,000 process CPU-seconds.
3. Run the builder against that exact clean registered commit. It supports only the fit and development splits.
4. Run `audit_data.py` with the pinned tokenizer. The auditor independently validates split sizes, syntax, token round trips and every development ProbLog oracle before any model fit.
5. Run `run_route.py` for A and B at seed 101, independently verify both, and stop if B solver validity is below 95%. Only then proceed to seeds 113 and 127.
6. Independently verify each completed route/seed. The finalizer requires all six cells for a full result and reports a deterministic 10,000-draw paired hierarchical bootstrap interval.

Use the exact pinned environment from `requirements-lock.txt`; CPU execution uses the preregistered local snapshot `google/flan-t5-small@0fc9ddf78a1e988dac52e2dac162b0ede4fd74ab`. No paid API, online inference, or confirmation data is used.

All output directories must be new. Preserve partial runs and their checkpoints; never overwrite archived results. `run_route.py` requires an independently passing data audit and exact clean registered commit.
