# bAbI Task 19 marker propagation vs R-GCN: H3 confirmation

Status: **H3_PASS_NARROW_SYNTHETIC_TASK**, independently audited. This is a narrow result for one generated task configuration and one official test split. It is not evidence for H1, H2, learned language extraction, FAUSTUS/KODIAK in full, or historical failure causes. The overall research goal remains active.

## Registered question and decision

The preregistered [protocol](../../../research/R3_BABI_TASK19_H3_RGCN_CONFIRMATION_PLAN.md) asked whether fixed project-authored marker propagation can match a compact attention-free relational GCN while being at least 2× faster end-to-end and no larger in learned parameters or peak process memory. It fixed the model checkpoint, parser, methods, batch size, timing repetitions, bootstrap units/seeds, and gates before test access. The clean registration commit was `7692b5615631c8256cbe2028eb4da1ae487e31b7`. The runner records that the test member had not previously been opened.

| Measure | Marker propagation | BFS reference | R-GCN |
|---|---:|---:|---:|
| Exact direction-sequence accuracy | 1,000/1,000 (100%) | 1,000/1,000 (100%) | 1,000/1,000 (100%) |
| Mean complete path | 0.01505 ms/question | 0.02294 ms/question | 0.30416 ms/question |
| Throughput | 66,424 q/s | 43,584 q/s | 3,288 q/s |
| Peak isolated-process RSS | 36,916 KiB | 36,396 KiB | 238,456 KiB |
| Serialized learned parameters | 0 B | 0 B | 344,948 B checkpoint |

Marker minus R-GCN paired accuracy difference is 0.00 percentage points, with story-cluster bootstrap 95% CI [0.00, 0.00]. R-GCN/marker complete-path speedup is **20.20×**, story-cluster 95% CI **[19.67×, 20.67×]**. The registered quality, speed, learned-parameter storage and memory gates all pass. Marker has no learned weights; its zero in the parameter column does not mean it has no code or runtime dependencies.

## What was timed

All methods ran in separate single-thread CPU processes on an AMD EPYC 9V74, Linux x86_64, Python 3.12.14. CPU frequency/governor were unavailable. Energy was not measured. Seven batch-1 passes per method were saved. The complete path includes input parsing (with answer-gold parsing excluded from the parser timer), one-time graph construction amortized over questions, per-query execution, and output conversion/serialization. R-GCN adjacency/tensorization was timed per query. Components below are means from raw per-query timings:

| Component (µs/question) | Marker | BFS | R-GCN |
|---|---:|---:|---:|
| Input parser, amortized once | 9.064 | 13.046 | 8.297 |
| Graph construction, amortized once | 2.985 | 5.187 | 2.630 |
| Per-query adjacency/tensor construction | 0.000 | 0.000 | 76.267 |
| Search / model execution | 2.734 | 4.567 | 214.928 |
| Output conversion/serialization | 0.272 | 0.144 | 2.043 |
| Sum (complete path) | 15.055 | 22.944 | 304.165 |

The R-GCN worker also recorded 1.331 s Torch import, 0.0126 s checkpoint load and 238,456 KiB peak RSS. These startup values are reported separately; the registered speed gate is the warm per-question complete path. The observed comparison is specifically Python scalar marker/BFS versus PyTorch CPU R-GCN. The large gap may depend substantially on the small-graph tensorization and framework-call overhead; this is a result for these complete implementations and environment, not an isolated estimate of abstract architecture cost. A matched compiled/native-backend replication on another task is still needed before claiming a general architecture-level advantage.

## Verification and preserved audit failures

The committed runner `experiments/babi_task19/h3_confirm.py` was fixed and committed before test access. It writes all 1,000 per-method predictions, seven per-query timing decompositions, worker environments, analysis, randomized execution order, and checksums. Test member SHA-256 is `023e391f0d7f79c9e6ae1c46c093e2d0dbd50ab8fbd8965e037a75e3614c20e5`; source archive SHA-256 is `0364ebde659f14d11bc21744516c5ec49d3d06cb692733f66680771244998898`. The selected R-GCN checkpoint and train-derived class map are pinned in the protocol and manifest.

The first independent verifier invocation exposed an audit-code shape bug (`TypeError`); after that was fixed, another check incorrectly expected separately measured parser wall times to be bit-identical and reported three parser-time mismatches. Neither altered predictions, timing records, method selection, test usage, or decision criteria. Both audit failures are preserved in `audit_attempts.json`. The audit correction was committed separately as `e8a83dcd706651f92d449b66003813ac750b1387`. It recomputes all three methods independently, redoes the frozen bootstrap analysis, checks component sums and parser amortization arithmetic, and verifies every run checksum. Final audit: **PASS**, zero errors; saved in `verifier_output.json`.

## Reproduction and data provenance

From a clean checkout of registration commit `7692b5615631c8256cbe2028eb4da1ae487e31b7`, run once into a fresh output directory:

```sh
.venv-r7/bin/python experiments/babi_task19/h3_confirm.py \
  --run results/babi_task19_h3_rgcn_20261204_r1 \
  --registered-commit 7692b5615631c8256cbe2028eb4da1ae487e31b7
```

Then use the independent audit correction commit or later:

```sh
.venv-r7/bin/python scripts/verify_babi_task19_h3.py \
  --archive data/third_party/babi_v1.2/tasks_1-20_v1-2.tar.gz \
  --run results/babi_task19_h3_rgcn_20261204_r1
```

Data: Facebook, Inc., bAbI tasks v1.2, CC BY 3.0; Weston et al. (2015), arXiv:1502.05698. The archive contains derived predictions/timings, not duplicated raw test text. It is subject to the project data notice. Run archive contents and SHA-256 digests are enumerated in `SHA256SUMS`.

## Interpretation and next work

This result supports **H3 for this specific synthetic, parsed-graph Task 19 workload and these implementations**. It does not demonstrate that representation improvement caused historical systems to fail, does not test transfer from a modern teacher, and does not satisfy the overall goal. Marker is also slower than BFS here, so the result is about comparison with the adequate learned R-GCN, not superiority over every symbolic algorithm. The parser is deterministic and all methods receive a gold-equivalent graph; no language understanding is involved. There is one host, one split, fixed two-step answers and no OOD/template shift.

Next work should preserve this test as closed to further selection, pursue a rights-cleared H1/H2 task, and replicate any efficiency claim with another classical mechanism/task and a backend-matched optimized neural baseline. Continue primary-source fidelity work on FAUSTUS/SHRUTI; this proxy does not validate their complete historical systems.
