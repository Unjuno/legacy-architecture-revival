# R598 | Two observations under partial correlation

[Protocol](../../research/R598.md) · [R596–597](../r596/README.md) · [raw predictions](runs.jsonl) · [analysis](report.json)

R596 inversion masks now have four common patterns and a uniform background. The common patterns were designed to favor branching. The five shape names are randomly reassigned per seed. A known degree rule gives the baseline. The learner sees 64 historical discrepancy masks and observes zero to two current self-pair answers. It predicts the most frequent compatible training mask and compiles the resulting table with the R595 executor. The graph is just a carrier. We evaluate all 32 possible masks with their exact probability weights. No language model, online training or new semantic evidence.

| Policy | Probes | Exact % | Self-rule accuracy % | Exact after rotation % | Fit median µs | Build and five queries median µs |
|---|---:|---:|---:|---:|---:|---:|
| Prior mode | 0 | 20.625 | 69.75 | 8.75 | 11.64 | 11.21 |
| Best fitted single | 1 | 41.25 | 82.88 | 16.25 | 59.92 | 11.64 |
| First two | 2 | 47.50 | 86.00 | 22.50 | 17.45 | 11.24 |
| Best fitted fixed pair | 2 | 62.50 | 90.00 | 30.00 | 131.46 | 11.64 |
| Greedy balanced splits | 2 | 81.875 | 93.88 | 33.125 | 63.03 | 11.67 |
| Best fitted tree | 2 | 82.50 | 94.00 | 33.125 | 1117.62 | 11.94 |

PASS on adaptive versus fitted fixed. The 20-point paired gain was identical in all 32 seeds. An independent integer partition enumeration verified both empirical optimality and attainment of the population optimum on every run. Each tree can select one correct mask per leaf. A fixed pair separates at most three common patterns, giving at most (3 × 33 + 1)/160. The adaptive tree can first read the branch bit and then the relevant bit for that branch, giving 4 × 33/160. Uniform shifts give every two-probe policy 4/32 exact. The gain depends on correlations surviving deployment.

The descriptive adaptive minus greedy difference was 0.625 points with a 95% paired interval of −0.65 to 1.90 points. Full search evaluated 80 trees against ten fixed pairs. Greedy compared five initial and four branch choices per child and fit about 17.7 times faster than full search. Prefer greedy for this pilot unless exact optimality is required. Versus fixed, adaptive fixed 1,056 and broke 32 out of 5,120 integer probability units, leaving 4,032 unchanged. These are weighted transitions, not independent samples. See transitions.json for before/after correctness.

Times are descriptive, one fit per seed and one replay per mask and arm, unweighted across masks. Python integers, one pinned CPU, batch one, uncontrolled frequency. Fit starts at counts. Replay starts at encoded baseline and includes simulated answer access, selection, compilation, checks and five decoded self queries. Graph generation, baseline computation, history collection and external observation latency are excluded. The second adaptive probe must wait for the first. Fixed pairs could run concurrently. No real-world break-even or H1–H3 conclusion. H06 conditional transfer only. H07 iterative training remains untested.

Each arm stores the tree (root, zero child, one child for depth two), fit ns and lexicographic mask records containing ordered probe indices, predicted mask index, bit errors, build ns and execution ns. Report rows use original, rotated and uniform priors, columns exact and bit accuracy. Timing arrays give minimum, median and maximum. Replay with the versions in meta.json and a fresh path for collection.

```sh
export OPENBLAS_NUM_THREADS=1
python scripts/r598.py results/new598
python scripts/r598.py results/new598 check
python scripts/check_r598.py results/new598
```

Next test a learned policy against greedy at fixed observation count under unfamiliar correlation patterns, charging training and sequential latency separately.
