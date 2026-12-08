# Controlled property-inheritance scale and fit budget profile 001

Registered 2026-12-08 after the narrow model resource profile and before any registered train/development/confirmation data generation, label access, fitting, or task scoring. The full five-seed design remains `NOT_RUN`; this is a data-free systems profile on fresh in-memory fixtures only.

## H / T / D / C / U

- **H:** The current five-seed design may or may not fit the 21,600 process-CPU-second cap once study-scale feature extraction, teacher adequacy, all-query H2 direct/extraction routes, and the registered lightweight heads are included. The small model smoke is not enough to decide.
- **T:** Reuse the already hash-verified pinned local MiniLM/FLAN artifacts; verify hashes again. On deterministic in-memory synthetic worlds only, profile MiniLM batched fact encoding at 16/64-entity scales and candidate batch sizes 1/16/64/256 with 64-token truncation and the frozen mean-pooling path. Profile FLAN direct answering and triple extraction at input lengths generated from 16/64-entity worlds, batch size 1, greedy generation bounded at 8 tokens; record inputs and output token hashes/counts only. Profile registered-scale input workloads and wall/CPU/RSS, never scores/labels. Separately run one bounded synthetic-head fit at the frozen linear-head shape to measure optimizer cost, then fit the same head on a deterministic representative number of independent synthetic feature rows to estimate registered training work. Do not run an accuracy loop or inspect generated answer text.
- **D:** `PASS_PROFILE_ONLY` if pinned hashes are unchanged, all timed scales/batches complete, the report records per-component CPU/wall/RSS and exact workload sizes, and an explicit projection for all five seeds and all scheduled paths remains under 21,600 process CPU-seconds and 12 GiB peak RSS with a 1.5× CPU safety factor. `NOT_RUN_BUDGET_EXCEEDED` if the projection exceeds either cap; otherwise `UNCERTAIN` if a planned path is unprofiled or projection uncertainty crosses the cap. A pass authorizes only a later fit/scorer/source freeze; it does not authorize data generation by itself.
- **C:** Tiny input timings may fail to scale linearly because batching, sequence length, tokenization, allocations, and CPU contention change cost. CPU backend behavior may not represent other hardware. A per-row fit microprofile may not capture convergence variation; use the worst-case registered iteration/epoch limits rather than observed early stopping.
- **U:** No task quality, teacher adequacy, extraction quality, H1/H2/H3, end-to-end efficiency, or historical failure cause is tested. Output-token hashes cannot support correctness claims. The projection is specific to this frozen host/runtime and design.

## Current evidence boundary

The previous profile measured MiniLM batches of 24 and 96 fact sentences and one FLAN direct-answer query from a 16-entity world. It passed a narrow model-load/forward gate but did not measure the registered 20,000 train worlds per seed. Initial sample counts must not be treated as approved for generation until this scale projection and the fit/scorer path are frozen.

## Execution and next gate

Implement the separate script and write to a new attempt directory. Keep measurements append-only. Include data-free profile code/config hashes. If the frozen sample counts cannot fit the total budget, write a pre-data amendment that explicitly reduces the study while retaining five independent seeds and independently evaluating H1/H2/H3 gates; otherwise register the exact projected budget. Then independently audit fit/scorer/replay implementations and checksum them before generating only train/development partitions. Confirmation remains gated by the registered adequacy criteria.
