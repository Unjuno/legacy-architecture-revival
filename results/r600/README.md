# R600 | Aligning policy coordinates helps more than adding histories

[Protocol](../../research/R600.md) · [R599](../r599/README.md) · [report](report.json)

Same synthetic two-probe executor as R599. Four seeds, 16 held-out Hamming-distance signatures, 24 test histories per signature and seed. All 32 hidden masks evaluated exactly for each of 1,536 histories. Test signatures are separate from training within this run. Earlier pilots used the same universe. Each training history has 24 observations. The larger training set includes the smaller one.

| Policy | Exact table % | Median policy µs | Online session ms | Offline ms |
|---|---:|---:|---:|---:|
| Scalar greedy | 76.77 | 64.22 | 44.46 | 0 |
| Vector greedy | 76.77 | 46.58 | 33.51 | 1.14 |
| Vector empirical optimum | 78.58 | 43.12 | 34.74 | 1.14 |
| Raw 2,200 | 57.19 | 136.48 | 77.27 | 386.88 |
| Aligned 2,200 | 66.59 | 177.68 | 127.36 | 397.28 |
| Raw 8,800 | 57.11 | 136.20 | 82.57 | 1,032.29 |
| Aligned 8,800 | 69.65 | 177.60 | 112.78 | 1,329.86 |

Alignment PASS at 2,200 histories, +9.40 percentage points [5.32, 13.49]. Raw data increase FAIL against the two-point target, −0.08 [−0.82, 0.67]. Intervals are paired 97.5% across signature means conditional on this split. Alignment corrected 40,480 and broke 17,376 of 245,760 weighted units. These are probability masses scaled by 160 per history. Increasing data after alignment added 3.06 points descriptively. Even that model trailed empirical search by 8.93 points. No general data scaling claim.

Inverting coordinates with more than 12 ones and sorting by minority frequency reduces arbitrary axis variation. The same transformation permutes 80 training targets. When the root flips, its answer branches exchange places. Decoding restores original axes before filling leaves with empirical modes. Ties retain name dependence. The intervention includes output alignment, so the gain cannot be attributed solely to input order. Training epochs also vary under the unchanged stopping rule. This tests representation within a neural policy and leaves the broader H1–H3 claims open.

Costs are descriptive. Online is the mean per seed sum of 384 measured policy builds plus one probability-weighted replay each. Replay covers simulated probe access, table construction, validation and five decoded self queries. Offline charges the common partition index where used, cumulative training task generation, alignment where used and fitting, once per model. Zero denotes no such setup for scalar greedy. Excludes environment setup, history acquisition, graph generation and external probe latency. Timing tails reversed the ordering of vector methods between median policy and aggregate time. No speed winner inferred between them. No memory, energy or natural-language comparison.

One pinned CPU, uncontrolled clock, one history per call, integer counts and float64 models. See meta.json for clock snapshot, versions, seeds in protocol order and training costs. Size keys give cumulative raw preparation and extra alignment ns. Model keys give fit ns and epochs. Each runs.jsonl arm stores original tree, policy ns, 32 predicted mask indices and 32 replay durations in ns in lexicographic mask order. Report ns rows are minimum, median and maximum across histories for policy, uniform mean replay and policy plus prior-weighted replay. Transition keys encode raw then aligned correctness at 2,200 histories.

The audit checks the full coordinate permutation and branch semantics for every history and tree, scalar versus vector greedy parity, exact search against scalar enumeration and every predicted mask against independent leaf grouping. Run from root using a new directory for collection or results/r600 for audit alone.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python scripts/r600.py results/new600
python scripts/check_r600.py results/new600
```

Prefer empirical search for accuracy in this small grammar. Next test the size at which enumerating all policies becomes costly against a classical recursive optimizer before attributing any benefit to neural generation.

A second full training run reproduced all 10,752 policy choices and their mask predictions.
