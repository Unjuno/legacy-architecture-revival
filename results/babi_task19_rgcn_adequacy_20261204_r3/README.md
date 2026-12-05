# bAbI Task 19 relational GCN comparator adequacy — PASS

Status: **COMPARATOR_ADEQUACY_PASS; H3 NOT_RUN**. The protocol was committed before any split evaluation. Two R-GCN runner failures occurred before external validation scoring and are preserved in [failure 1](../babi_task19_rgcn_adequacy_20261204_r1_runner_failure/README.md) and [failure 2](../babi_task19_rgcn_adequacy_20261204_r2_runner_failure/README.md). The corrected complete run is this r3 archive. The test member was not opened, hashed, extracted or scored by the runner or verifier.

## Registered validation outcome

The fixed two-layer, width-128 R-GCN achieved **100% exact direction-sequence accuracy** on all 1,000 validation questions for each seed (11, 22, 33). Mean and minimum seed accuracy are 1.000, passing both frozen adequacy requirements (mean ≥0.95, each seed ≥0.90). Story-cluster bootstrap intervals are [1.000,1.000]. Fixed BFS and marker references also score 100% on this validation set. The independent verifier independently reloads each checkpoint and matches all 3,000 predictions, class mappings, bootstrap intervals, and the decision with zero errors.

| Seed | Validation exact | Story-cluster 95% CI | Fit seconds | Params | Checkpoint bytes | Model path µs/query | Complete path µs/query* |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 11 | 100.0% | [100.0,100.0]% | 5.54 | 340,016 B | 344,948 B | 19.92 | 87.61 |
| 22 | 100.0% | [100.0,100.0]% | 5.79 | 340,016 B | 344,948 B | 17.47 | 85.16 |
| 33 | 100.0% | [100.0,100.0]% | 5.79 | 340,016 B | 344,948 B | 17.22 | 84.92 |

*Complete validation path includes parser time amortized across questions, per-query reciprocal graph/adjacency construction, batch-1 CPU inference, and answer class decoding. It is a descriptive candidate-screen measurement, not a matched comparison with the older symbolic feasibility run.

Peak whole-process RSS was 331,832 KiB. Environment: Python 3.12.14, PyTorch 2.6.0+cpu, AMD EPYC 9V74 80-Core Processor, one torch thread. No GPU, paid API, or external compute was used; energy was not measured.

## Interpretation and boundary

The graph-structured baseline resolves the adequacy problem that defeated the sparse MLP/tree and unstructured GRU candidates on this task: its explicit relational message passing learns the two-step answer from the same parsed graph and query. Its entity-name-independent node features are only `is_source` and `is_target`, with relation-specific adjacency. This is validation evidence for this one task/split and model. The very narrow generated task, fixed two-step output and 9,000 training examples limit generalization.

This is **not H3**: all three methods tie at validation ceiling, the test split is unopened, and R-GCN latency here is not a paired benchmark. No learned text extraction, H1, H2, OOD generalization, broad architecture efficiency, or historical-causation claim follows. Because the comparator gate passed, a separate complete-path H3 protocol can now be frozen. Seed 11 is the predeclared tie-break candidate (smallest seed among three equal validation accuracies); no test prediction has been generated.

## Reproduction and provenance

- Dataset: Facebook, Inc., bAbI tasks v1.2, CC BY 3.0; Weston et al. (2015), arXiv:1502.05698. Source and license: [`data/third_party/babi_v1.2`](../../../data/third_party/babi_v1.2/README.md).
- Source archive SHA-256: `0364ebde659f14d11bc21744516c5ec49d3d06cb692733f66680771244998898`.
- Train member SHA-256: `59854cc0f60642e16f5c8d887dd4d4b1a44b072e2499f1605119f0f88309097d`; validation member SHA-256: `b188a6a68134cc3662e8b4efa1e0d8d1e594400063c69b4f090f9a5825593719`.
- Registered runner commit: `6ffe611c4dfd795d88bcccf13d5c4fbc81483437`.
- Run from a clean checkout of that commit into a fresh directory: `.venv-r7/bin/python experiments/babi_task19/rgcn_adequacy.py --run <fresh-empty-dir> 6ffe611c4dfd795d88bcccf13d5c4fbc81483437`.
- Independently verify: `.venv-r7/bin/python scripts/verify_babi_rgcn_adequacy.py --archive data/third_party/babi_v1.2/tasks_1-20_v1-2.tar.gz --run <run-dir>`.
- Three frozen checkpoints, raw predictions, labels, measurements, exact dependencies and verifier output are archived here. `sha256sum -c SHA256SUMS` verifies all result files.
- No raw bAbI text is duplicated in this archive. Derived weights are labeled under the included source data notice.
