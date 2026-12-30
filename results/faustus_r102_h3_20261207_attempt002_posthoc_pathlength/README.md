# R102 attempt 001 — post-hoc development path-length diagnostic

Status: **COMPLETED DESCRIPTIVE DEV-ONLY DIAGNOSTIC; NO GATE OR MODEL SELECTION CHANGED.** This analysis uses the same development graphs that were already used for checkpoint/threshold selection. It is exploratory and not an independent evaluation.

## H / T / D / C / U

- **H:** If the failed exact-set screen were primarily caused by insufficient message-passing depth, doubling recurrent steps from K=8 to K=16 should materially reduce errors on longer shortest accepted paths. This is a descriptive diagnostic hypothesis, not a preregistered confirmatory hypothesis.
- **T:** Reconstruct the minimum traversed-edge distance for every positive `(marker,node,property)` using a separate regex-position BFS; check those positive sets against the stored development targets; replay all five frozen checkpoints at K=8 and K=16 using their already stored development-calibrated thresholds. Count recall by shortest accepted path length and false positives by property. Read only the 40 development input/target pairs.
- **D:** No pass/fail threshold was set: this post-hoc analysis cannot test a confirmatory hypothesis. Descriptively compare path-length recall and pooled FP counts across the two registered depths; do not choose or tune a model.
- **C:** Error patterns may arise from thresholds calibrated on the same development split, the target's large closure sets, class/graph imbalance, recurrent architecture, optimization, relation aggregation, or interactions. The shortest valid path is not the only signal available in a graph and does not directly establish what the GNN learned.
- **U:** One synthetic generator, one already-used development split (10 graph seeds × 4 cells), five frozen checkpoints, CPU PyTorch, no confidence intervals. Confirmation was not read. No causal or historical-failure claim follows.

## Results

The distance oracle's positive rows exactly matched the stored targets on all 40 development graphs. Pooling five checkpoint predictions × 40 graphs × 40 markers (8,000 marker-graph predictions):

| Depth | Positive rows | TP | FN | Positive recall | FP | Positive precision | FP per marker-graph |
|---:|---:|---:|---:|---:|---:|---:|---:|
| K=8 | 1,788,290 | 1,421,308 | 366,982 | 79.48% | 1,439,964 | 49.67% | 180.00 |
| K=16 | 1,788,290 | 1,454,190 | 334,100 | 81.32% | 1,362,554 | 51.63% | 170.32 |

K=16 adds 1.84 percentage points pooled recall and reduces pooled false positives by 5.4%, but still predicts about 170 extra accepted rows per marker-graph case. Shortest-path length does not produce a monotone recall curve: e.g. K=8 pooled recall is 94.6% at distance 2, 82.6% at distance 8, and 77.7% for 9+, while K=16 is 85.2%, 83.6%, and 81.4%, respectively. Property-specific curves differ substantially; Filler is especially weak for short paths, while longer-distance recall is not uniformly worse.

These results make a simple depth-only explanation insufficient for the observed near-zero exact accepted-set accuracy. They do **not** establish that depth is irrelevant or diagnose the cause: the analysis is post-hoc, uses thresholds calibrated on the same development set, and pools dependent predictions without inferential intervals. The frozen attempt remains `NOT_RUN_CONFIRMATION / DEV_SCREEN_FAIL`.

## Reproduction

From repository root:

```bash
PYTHONPATH=. python scripts/analyze_r102_dev_path_length.py \
  --data results/faustus_r102_h3_20261207_r1/data \
  --models results/faustus_r102_h3_20261207_r1/models \
  --out results/faustus_r102_h3_20261207_attemptNNN_posthoc_pathlength
```

Choose a new output suffix; the runner refuses to overwrite. `path_length_diagnostic.json` stores all 40 input/target hashes, checkpoint hashes, full length/property counts, environment, and diagnostic limits. Attempt 001 of this diagnostic is separately preserved as a runner failure before analysis output; the completed run is attempt 002.
