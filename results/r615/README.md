# R615–616 | Learn a batch rule or give each parent its own decision?

[R614 baseline](../r613/README.md) · [R615 plan](../../research/R615.md) · [R616 plan](../../research/R616.md) · [WordNet source and notice](../r602/README.md)

## R615 | Interpolating between edit regimes

Synthetic 512-edge deletions on a real noun graph. The high pool consists of children of the ten largest parents and contributes only links to those parents. The other pool excludes those children. Each seed supplies nested samples from both pools. Training used 80 batches with 0, 128, 256, 384 or 512 high edits. The 96 test batches used independent seeds and intermediate counts. Keys can recur. The learned decision concerns which of two existing routines to run. The MLP generates no executable code.

Mean of seven-round median deletion times in ms, including decision and feature extraction. Fresh list copies and verification excluded. Columns are high edits per batch.

| Policy | 64 | 192 | 320 | 448 | Overall |
|---|---:|---:|---:|---:|---:|
| Individual | .434 | .674 | .933 | 1.204 | .811 |
| Grouped | 1.066 | .892 | .630 | .362 | .738 |
| R614 threshold 64 | .460 | .783 | 1.043 | 1.215 | .875 |
| Measured threshold 259 | .463 | .754 | .600 | .406 | .556 |
| Neural sign | .493 | .736 | .643 | .412 | .571 |
| Projected threshold 259 | .464 | .734 | .623 | .365 | .546 |
| Per-parent rule | .511 | .502 | .384 | .287 | .421 |

* PASS for the measured threshold against R614. Paired savings were 35.32% [31.56, 39.08]. The old threshold always selected individual deletion. The measured threshold chose the faster of the two fixed actions on 94/96 batches.
* FAIL for the neural policy's 5% advantage over the measured threshold. Savings were −3.03% [−8.66, 2.59]. The MLP grouped counts up to 283, but all test actions coincided with the measured threshold. Projecting predictions onto a stump reproduced 259. Differences between identical threshold programs reflect timing noise.
* The descriptive winner counted requests per parent and scanned only lists with at least eight removals. It can mix methods inside a batch, so its action space is wider. Even choosing the better fixed action for free using observed test medians averaged .523 ms. This diagnostic is no bound on the wider action space.

Paired 97.5% intervals use 24 seed ratios after averaging the four batch medians per seed. They condition on one timing-trained model. Training measurements, including checks and logging, took 1.220 s. Empirical threshold fitting took .364 ms. MLP fitting and weight export took 6.623 ms plus .319 ms for projection. Both use the same labels. Dividing the shared collection cost plus stump fit by the observed .320 ms mean saving over R614 gives roughly 3,820 batches to recover this cost if the same mixture and performance persist. The local rule requires no training. Human tuning cost is unknown. The four-unit model uses float64 and exported scalar tanh operations. Tests re-fit archived labels, verify exported signs on all 513 counts and independently filter original edges for all arms.

## R616 | No demonstrated transfer to the full stream

Fresh R612 workload with three seeds per mixture, two disjoint 512-link cuts per seed and full rollback. Both policies have exactly the same downstream masks at all 3,342,336 request positions, independently verified by a forward reachability oracle. The R615 empirical threshold was frozen at 259.

| Policy | Reverse edits ms | Full wall ms | Thread CPU ms | Median peak KiB |
|---|---:|---:|---:|---:|
| Measured threshold | 2.337 | 613.81 | 613.69 | 159028 |
| Per-parent rule | 2.911 | 651.85 | 649.53 | 159028 |

UNCERTAIN on both gates. Local versus threshold paired fractional savings were −32.35% [−83.26, 18.57] on reverse edits including restorations and −8.39% [−25.73, 8.96] overall. These are 97.5% paired t intervals over 12 workload ratios. The warm-copy timing advantage did not reproduce in the resident workload. Attribution to locality or implementation is unresolved. Reverse edits accounted for only 0.38% of the threshold's mean total. Even eliminating that component cannot save 1% of the aggregate with all other costs fixed. The larger observed total difference cannot be explained by the measured phase difference alone.

Keep the simple stump when already fitted. For full-path improvement prioritize the cost of target-specific set construction and query lookup over more deletion-policy training. Next test compact per-synset membership against five set probes under changing targets with exact masks. No semantic, teacher or general H1–H3 conclusion.

## Reproduction

Use each meta.json environment. Single pinned CPU, uncontrolled frequency. R616 forks one isolated worker per seed and arm. Wall time includes initial reverse index, graph edits, target changes, query execution and per-stream clearing. Excludes 1,403.20 ms common extraction and parsing, workload preparation, process launch, final teardown and policy training. R616 uses R612 raw schema. In R615 train.jsonl and runs.jsonl timings are ns by arm and actions are recorded per batch. Report arrays follow increasing hub counts or min, median, max for ranges. Use fresh output paths for collection. Substitute results/r615 and results/r616 on check commands for archival replay. Fresh timing supervision can change the fitted threshold. R616 intentionally uses the archived decision.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
curl -fLsS https://wordnetcode.princeton.edu/3.0/WNdb-3.0.tar.gz -o /tmp/wn602.tar.gz
python scripts/r615.py results/new615 /tmp/wn602.tar.gz
python scripts/check_r615.py results/new615 /tmp/wn602.tar.gz
python scripts/r616.py results/new616 /tmp/wn602.tar.gz
python scripts/check_r616.py results/new616 /tmp/wn602.tar.gz
```
