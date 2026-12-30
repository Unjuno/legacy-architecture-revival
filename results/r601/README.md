# R601 | The preferred exact solver changes at three probes

[Protocol](../../research/R601.md) · [paired analysis](report.json) · [prior comparison](../r600/README.md)

R599 synthetic four-mode mixture, fresh signature split, 384 paired histories per depth, 24 observations per history. Four seeds, 16 held-out signatures. A history determines a policy. Each replay draws a hidden mask from the same prior, probes distinct self-pairs, compiles a collision table and decodes five queries. We integrate over all 32 masks. Exact recovery means all hidden bits match. Empirical optimality refers only to the observed history.

| Probes | Method | Exact % | Build µs | Replay µs | Build + one replay µs | Offline ms |
|---|---|---:|---:|---:|---:|---:|
| 2 | Enumeration | 77.55 | 28.17 | 12.42 | 41.65 | 1.17 |
| 2 | DP | 77.55 | 36.98 | 12.73 | 51.27 | 0.98 |
| 2 | Greedy | 76.30 | 45.47 | 12.56 | 60.17 | 0.98 |
| 2 | Neural | 57.14 | 190.61 | 12.99 | 206.54 | 232.51 |
| 3 | Enumeration | 84.43 | 279.89 | 12.72 | 296.19 | 19.36 |
| 3 | DP | 84.43 | 57.00 | 12.93 | 71.98 | 2.71 |
| 3 | Greedy | 84.17 | 66.34 | 13.03 | 82.70 | 2.71 |
| 3 | Neural | 71.46 | 225.44 | 13.17 | 243.33 | 314.86 |

**PASS** at depth three. Paired DP savings were 75.43% [73.54, 77.32] versus enumeration. At depth two DP was slower by 23.74% [18.20, 29.27]. All 768 exact policy pairs matched including ties. The audit used separate recursive partitioning to check both solvers and greedy. Retraining reproduced all 3,072 trees with all mask predictions.

## Why the ranking changes

For five Boolean coordinates a state records unknown, zero or one for each coordinate. At a terminal state the score is the highest compatible history count. Earlier states maximize the sum of their two child scores over unused coordinates. The two children partition the observations, so this recursion counts correct predictions without double counting. Reusing states reached in different query orders costs 1 + 10 + 40 + 80 states through depth three. Enumeration considers 5 × (4 × 3²)² = 6,480 trees versus 80 at depth two. It also reuses terminal scores. Its additional NumPy tables grow from 4,480 to 777,600 bytes, excluding temporary arrays and Python objects. No peak RAM claim.

The single-pass MLP predicts preorder axis slots from the histogram divided by six, with illegal axes masked during decoding. DP provides the training decisions for 2,200 histories per seed. All methods fill leaves by the same modal rule. This differs from R600's score regression. Greedy splits by count balance. Probe budget, observations and execution are matched within depth. Training sees synthetic DP supervision. No model is needed after the tree is emitted.

## Cost boundaries

Online means use three randomized rounds and separate medians per history for each column, so columns need not add. Offline includes shared lattice preparation, plus either enumeration index preparation or mean data creation, DP labeling and neural fitting. At depth three, charging these costs once for 96 histories gives 47.79 ms enumeration, 9.62 ms DP, 10.65 ms greedy and 338.22 ms neural with one replay per history. Projecting 100 replays per history from separate build and replay columns gives 168.38, 132.35, 134.18 and 462.98 ms respectively. This projection assumes unchanged latency and stable priors. Both exact solvers emit identical trees, so their recurring execution costs should coincide apart from measurement noise. The speedup concerns policy construction. No external probe delay, history acquisition, test fixture preparation, energy, natural-language semantics or H1–H3 teacher gate was measured.

Single pinned CPU, uncontrolled clock, batch one, NumPy integer arrays, float64 neural regression. See meta.json for versions, CPU snapshot, preparation ns and per-seed training triples (label generation ns, fit ns, epochs). Each runs.jsonl arm stores a nested tree with integer mask leaves, 32 predictions in lexicographic order and three pairs of build ns and mask replay ns. Report range arrays list minimum, median and maximum for build, weighted replay and total. To audit archived results use results/r601 on the second command.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python scripts/r601.py results/new601
python scripts/check_r601.py results/new601
```

Next measure whether the construction advantage survives paid-in-time observations and reuse on a real source-gated task. Do not extrapolate the two measured depths to a scaling law.
