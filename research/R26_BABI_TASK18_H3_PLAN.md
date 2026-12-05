# R26 bAbI Task 18 marker/BFS versus R-GCN

Status: **FROZEN TRAIN-ONLY BASELINE ADEQUACY PREREGISTRATION; no H3 test result.** The official Task 18 test member must remain unopened until the train-only R-GCN gate passes and a separate confirmatory runner/verifier/resource harness has been committed.

## Scope and source

This study concerns only the released Facebook, Inc. bAbI tasks v1.2 `en-10k` Task 18 size-order QA data (CC BY 3.0; Weston et al., 2015, arXiv:1502.05698, DOI 10.48550/arXiv.1502.05698). It is not a reproduction of the pinned generator's `steps=2` shortest-path implementation. The train-only audit found that released answers align with transitive size-order reachability at each query prefix, while the generator source/data discrepancy remains unresolved. No natural language generalization, H1, H2, or historical-cause claim is in scope.

The official archive SHA-256 is `0364ebde659f14d11bc21744516c5ec49d3d06cb692733f66680771244998898`. The only input for this adequacy screen is `tasks_1-20_v1-2/en-10k/qa18_size-reasoning_train.txt`; do not open, parse, hash, or evaluate validation/test members. Each example is the facts available immediately before one query. Map `small fits inside big` and `big is bigger than small` to the same directed edge `small → big`. A “fit in” query asks reachability from the first entity to the second; a “bigger than” query reverses the query endpoints.

## Hypotheses and decision

- **H:** A compact attention-free graph learner can learn the released Task 18 answer mapping from the same prefix graphs and query endpoints well enough to serve as a credible comparator for a later narrow H3 comparison.
- **T:** Train three fixed two-layer relational graph-convolution classifiers (seeds 11, 22, 33) on train-only story-grouped splits. Each model receives an unweighted directed adjacency matrix over locally sorted entities and two binary node features (`is_query_source`, `is_query_target`). The padded node dimension is the maximum entity count observed in the train file. It uses one relation transform per layer, shared root transform, sum aggregation, ReLU, and target-node readout. Binary output is `yes`/`no`; there are no entity-name embeddings, pretrained encoders, attention, symbolic search, or test-time teacher calls. Per seed, stories are shuffled by Python `random.Random(seed)` over sorted train story IDs; the first 10% are the untouched adequacy-scoring set, the next 10% are the early-stopping set, and the remaining 80% are used for fitting. Maximum 100 epochs, Adam lr 0.001, batch 128, gradient-norm cap 1.0, patience 10, exact accuracy for checkpoint selection. The score set is not used for training or early stopping.
- **A/reference:** Prefix-aware transitive reachability is the semantic oracle and a query-directed marker-propagation implementation; both must agree on every internal-holdout row. This is an algorithmic/mechanics control, not an H3 comparison result.
- **D:** Comparator adequacy **PASS** only if mean exact accuracy over the three R-GCN seed-specific internal holdouts is at least 0.95 and each seed is at least 0.90. Otherwise `FAIL_COMPARATOR_ADEQUACY`, H3 `NOT_RUN`, and do not open test. No tuning or rerun on these viewed internal holdouts is allowed after the fixed result; a failed screen is archived.
- **C:** Generated templatic inputs may make this binary relation task unusually easy; locally sorted node IDs are arbitrary within each graph; R-GCN sum aggregation and optimization can still fail. The classical solution is explicitly supplied as a data/semantics oracle, so 100% classical accuracy does not show that the learned model discovered the mechanism.
- **U:** One generated task, one train file and one split family; no blind evaluation, lexical extraction, OOD, H1/H2, energy, backend-neutral timing or historical-cause result. The source/generator mismatch remains.

## Frozen outputs and audit

Use `experiments/r26_babi_task18/rgcn_adequacy.py` and the separately implemented `scripts/verify_r26_babi_task18_rgcn.py`. Require a clean repository at the registered commit and the pinned archive digest. The runner opens only the Task 18 train member. Save all three checkpoints, grouped split/story IDs and hashes, per-row score predictions, per-seed confidence intervals, training/encoding time, model bytes, environment, checksums and an independent verifier report in a new immutable `results/babi_task18_rgcn_adequacy_20261205_r1/` archive. The verifier independently parses the train source, rebuilds graph tensors, reloads checkpoints and recomputes every saved prediction and decision. Test is not to be opened by either program.

If and only if the adequacy gate passes, register the H3 confirmation as a separate protocol before any test access. It must compare marker propagation, BFS and the frozen R-GCN on identical prefix graphs, establish exact classical/oracle parity on the test split, capture RSS in fresh method-isolated processes through `/proc/<pid>/status` (not inherited `ru_maxrss`), and measure complete paths with matched batch/thread/backend conditions. H3 would require quality noninferiority within 1 pp plus at least 2× end-to-end speed and model/peak-memory no greater than the R-GCN; report a distinct code-path implementation and single-host limitation. If adequacy fails, stop this Task 18 H3 line and pursue a fresh candidate without changing the viewed train holdouts.

## Train-only outcome (2026-12-05)

The preregistered run is archived at [`babi_task18_rgcn_adequacy_20261205_r1`](../results/babi_task18_rgcn_adequacy_20261205_r1/README.md). All three seeds reached 100.00% on their separate score stories (997, 993 and 996 questions), passing the ≥95% mean / ≥90% per-seed gate. The independently implemented verifier passes every checkpoint prediction and split with zero mismatches. This permits preparation of the separate H3 protocol; it is not an H3 result and the official Task 18 test remains unopened.

The follow-on [H3 confirmation protocol](R26_BABI_TASK18_H3_CONFIRMATION_PLAN.md), dedicated worker/coordinator and independent test verifier are now separately preregistered. The official test is still unopened; no test command is authorized until this second protocol and all code are committed cleanly.

## Provenance

The dataset attribution, license text and immutable source details are in [`data/third_party/babi_v1.2/README.md`](../data/third_party/babi_v1.2/README.md). Generator discrepancy and train-only semantics audit are in [`R26 candidate audit`](R26_BABI_TASK18_CANDIDATE_AUDIT.md) and [`train-only result`](../results/babi_task18_candidate_20261205_r1/README.md).
