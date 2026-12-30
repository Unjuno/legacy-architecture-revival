# bAbI Task 19 attention-free GRU comparator adequacy — FAIL

Status: **COMPARATOR_ADEQUACY_FAIL; H3 NOT_RUN**. The protocol was frozen in commit `a3628531e98e7a7ff768bb90f3a18e1f5a67b38a`; a first pre-data launcher import failure and the code-path correction are separately preserved in [the failure archive](../babi_task19_gru_adequacy_20261204_r1_launcher_failure/README.md). The corrected runner was committed as `4a46a4a67961df23f1a52c3f7a9c3cc1b1fde28c` before opening the train/validation members and fitting.

## Registered result

The attention-free GRU encoder/decoder reached mean exact validation accuracy **11.27%** (width 64), **15.63%** (width 128), and **21.00%** (width 256, selected). The fixed adequacy gate was 95%. Every candidate is inadequate, so no H3 test is authorized by the protocol. The official test member was not opened, hashed, extracted or scored.

| Width | Seed 11 | Seed 22 | Seed 33 | Mean | Per-seed story-cluster 95% intervals |
|---:|---:|---:|---:|---:|---|
| 64 | 11.3% | 10.8% | 11.7% | 11.27% | [9.4,13.4], [8.9,12.7], [9.8,13.8]% |
| 128 | 18.7% | 10.7% | 17.5% | 15.63% | [16.3,21.2], [8.8,12.6], [15.2,19.9]% |
| 256 | 22.4% | 19.9% | 20.7% | 21.00% | [19.9,25.0], [17.4,22.4], [18.2,23.3]% |

The fixed BFS and marker references each scored 100% on this validation split. The best GRU has 1,788,176 parameter bytes (1,792,361 serialized checkpoint bytes), peak whole-process RSS 406,660 KiB, and 0.272–0.283 ms/query for the measured model inference path; adding the shared validation parser's 0.00755 s per 1,000 examples yields 0.280–0.290 ms/query. For scale, the prior corrected symbolic feasibility run reported 21.78 µs/query for BFS and 22.29 µs/query for marker propagation, but these are distinct process runs and must not be treated as a controlled H3 comparison. The GRU screen only diagnoses comparator adequacy and did not freeze a matched H3 benchmark protocol.

## Interpretation and limits

Exact accuracy improves with hidden width but remains far below the fixed gate. At width 256, individual direction-position accuracies are only 39.6–41.2%. Error inspection shows frequent repeated-direction outputs and seed sensitivity. This is consistent with a weak learned route-composition capability in this particular one-layer GRU/input serialization/training budget; it does not identify which component caused the failure and does not prove an intrinsic neural-model limit. Prior sparse-feature MLP and tree/forest adequacy failures are separate. Do not pool them as if they were one estimator.

This screen gives no H3 result, because the learned comparator failed adequacy before the test comparison. It tests neither H1 nor H2, raw-language learning, out-of-distribution generalization, all simple neural architectures, or historical causation. It is not evidence that the symbolic algorithms have an advantage over an adequate learned baseline. Next work should use a graph-inductive-bias baseline or a distinct task rather than keep tuning this viewed validation split. The bAbI test remains closed for this GRU family.

## Inputs, environment and reproduction

- Source: Facebook, Inc., bAbI tasks v1.2, CC BY 3.0; Weston et al. (2015), arXiv:1502.05698. The original archive and embedded license are preserved at [`data/third_party/babi_v1.2`](../../../data/third_party/babi_v1.2/README.md).
- Source archive SHA-256: `0364ebde659f14d11bc21744516c5ec49d3d06cb692733f66680771244998898`.
- Train member SHA-256: `59854cc0f60642e16f5c8d887dd4d4b1a44b072e2499f1605119f0f88309097d`.
- Validation member SHA-256: `b188a6a68134cc3662e8b4efa1e0d8d1e594400063c69b4f090f9a5825593719`.
- Environment: Python 3.12.14, PyTorch 2.6.0+cpu, NumPy 2.5.5, AMD EPYC 9V74 80-Core Processor, one torch thread. See `environment.json` and `requirements_resolved.txt`.
- Raw per-question predictions for all nine models: `validation_predictions.jsonl`; trained checkpoints: `gru_width*_seed*.pt`; training summary: `summary.json`; vocabulary: `vocabulary.json`; independent audit: `verifier_output.json`.
- Reproduce from the clean registered code commit, using a fresh output directory: `.venv-r7/bin/python experiments/babi_task19/gru_adequacy.py --run <fresh-empty-dir> 4a46a4a67961df23f1a52c3f7a9c3cc1b1fde28c`.
- Independently audit with `.venv-r7/bin/python scripts/verify_babi_gru_adequacy.py --archive data/third_party/babi_v1.2/tasks_1-20_v1-2.tar.gz --run <run-dir>`.
- `sha256sum -c SHA256SUMS` verifies this archive. The independent verifier recomputes every validation prediction from saved checkpoints and confirms all registered metrics/decisions; audit: **PASS**, zero errors.

No GPU, paid API, or external compute was used. Energy was not measured. Model fit costs are recorded per seed in `summary.json` and total approximately 1,416 CPU seconds across nine models (excluding independent audit). This dataset's source generator is synthetic; findings are bounded to this task and split.
