# R26 bAbI Task 18 marker/BFS versus R-GCN confirmation

## Decision

**H3_PASS_NARROW_SYNTHETIC_TASK.** On the single released bAbI Task 18 size-order test member, marker propagation, ordinary BFS, and a frozen width-128 R-GCN all achieve 1,000/1,000 exact yes/no predictions. Marker is noninferior to the R-GCN under the frozen 1 percentage-point criterion. Its preregistered complete-path speed ratio versus R-GCN is 236.18× (paired story-bootstrap 95% CI 228.44–243.08), exceeding the 2× gate. Marker and BFS each use zero learned checkpoint bytes and have 28,672 KiB isolated-process VmHWM; R-GCN uses 138,416 checkpoint bytes and 214,616 KiB VmHWM.

This result supports a conditional execution-efficiency advantage for this fixed symbolic reachability implementation on this one generated, parsed-graph task and one CPU host. It is not evidence for H1 or H2, natural-language extraction, general reasoning, or a cause of historical system performance. **The overall program remains active.**

## Registered outcomes

| Method | Exact accuracy | Mean full-path ms/question | Throughput | Learned bytes | Peak RSS (KiB) |
|---|---:|---:|---:|---:|---:|
| Query-directed marker | 100.0% | 0.005714 | 175,010 q/s | 0 | 28,672 |
| FIFO BFS | 100.0% | 0.005294 | 188,885 q/s | 0 | 28,672 |
| Frozen R-GCN | 100.0% | 1.349542 | 741 q/s | 138,416 | 214,616 |

Marker−R-GCN exact-accuracy story-bootstrap 95% CI is [0, 0] percentage points. Marker/R-GCN predictions both match the independent prefix-reachability oracle on every test question; all 1,000 annotated support witnesses orient correctly and marker records zero cap hits. The registered ratio is R-GCN/marker; its story-bootstrap interval is [228.44, 243.08]. Full per-pass records and component vectors are retained in this directory. The full path includes parsing amortized over 1,000 requests, per-query graph/tensor construction, execution, decoding/serialization, and one-time model startup amortized over requests as registered. R-GCN torch import was 1.212 s and model construction/checkpoint load 0.0023 s; the total startup amortization is 1.214 ms/request.

**Diagnostic only:** subtracting the one-time R-GCN startup amortization gives an approximate R-GCN route of 0.1354 ms/question, still about 23.7× the marker route. This is a sensitivity calculation, not the preregistered decision statistic. BFS is about 7% faster than marker here, so the result supports fast explicit graph search over this eager PyTorch path; it does not establish that marker passing is the best classical mechanism.

## Hypothesis separation

- **H1 — NOT_TESTED:** no comparison changed the internal representation while holding a classical mechanism fixed.
- **H2 — NOT_TESTED:** no teacher-derived representation or knowledge was transferred into a lightweight runtime.
- **H3 — PASS, narrowly:** the fixed marker implementation satisfies the preregistered quality, speed, storage and peak-memory gates against the adequate frozen R-GCN on this test member. The simpler BFS is an additional comparator and is slightly faster than marker.
- **Historical failure causes — UNESTABLISHED:** this modern, templatic graph task cannot identify why historical systems underperformed.

## Reproducibility and provenance

The test member is `tasks_1-20_v1-2/en-10k/qa18_size-reasoning_test.txt`, SHA-256 `d34f70eb7228a276fcb3a7854174fe562c5634f4fb454a39fc3d1ad9934be3ef`, from the pinned bAbI v1.2 archive (archive SHA-256 `0364ebde659f14d11bc21744516c5ec49d3d06cb692733f66680771244998898`). The runner was frozen at commit `1763b5313a7ad58e666581d5f34b5448415855ac`; the seed-11 R-GCN checkpoint SHA-256 is `0d40525a12156a6cc0f281784bd1b0bd457ee6ef231c180406571ee680b193ff`. Three isolated one-thread workers each read the same member once. Environment: AMD EPYC 9V74; Linux 6.18.64; Python 3.12.14; PyTorch CPU 2.6.0; float32. CPU frequency/governor unavailable; energy not measured. Clock pinning was unavailable.

Reproduce from a clean checkout at the registered commit, using the repository's pinned environment and licensed archive:

```bash
.venv-r7/bin/python experiments/r26_babi_task18/h3_confirm.py \
  --run results/babi_task18_h3_20261205_r1 \
  --registered-commit 1763b5313a7ad58e666581d5f34b5448415855ac
.venv-r7/bin/python scripts/verify_r26_babi_task18_h3.py \
  --archive data/third_party/babi_v1.2/tasks_1-20_v1-2.tar.gz \
  --run results/babi_task18_h3_20261205_r1
```

The verifier independently recomputes predictions, support/oracle checks, confidence intervals, timing summaries and gates. The exact commands, access receipts, environment, per-question predictions/timings, analysis, independent audit, and hashes are archived here. The released test has been viewed and is closed to further tuning or candidate selection. The source's `Size.lua` `steps=2` behavior and released examples remain discrepant; this comparison targets the released labels under query-prefix transitive reachability. Do not generalize the result beyond this declared scope.
