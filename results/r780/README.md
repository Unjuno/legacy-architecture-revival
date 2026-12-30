# R780–782 | Should the constructor be learned?

**Use a batch-length rule for this workload.** The R777 timing profile maps 1–71 builds to rare search, 72–141 to one-slot intersection, 142–1795 to compact, and larger batches to explicit pairs. These switches are estimates for this host. The trials cover 16–320 builds, so the last switch is extrapolated. All selectors share the same exact four-probe executors and fixed decoder. Routing is performed once per batch. This tests a restricted form of H12 within a family, with no teacher inference claim.

## R780 · Fresh workloads, primary test

We first reran R776 tests and reproduced R779 counts byte-for-byte. We trained from the 1000 R777 per-task timing records. Horizon uses a global mean per constructor. Mix uses one mean per vocabulary size. Learned uses separate least-squares costs on intercept, size-ten indicator, counts of pure and double triples, and number of labels. It clips negative predictions and minimizes total predicted time including setup. Selectors cannot see feasibility or test costs. No panels or candidate evaluations are shared across tasks.

Each size of batch (16, 112, 320) crossed three proportions of size-ten vocabularies (0, 50, 100%) and six seeds. The 8064 tasks excluded prior vocabulary orbits. An independent two-column union test found 3976 feasible, 4088 infeasible. All four constructors agreed and position-based replay distinguished all keys in every delivered panel.

Method | Total ms over 54 batches | Relative to horizon
---|---:|---:
Fixed rare |1975.17|1.094
Fixed one-slot |1911.43|1.058
Fixed explicit |1951.29|1.081
Fixed compact |1877.42|1.040
Horizon |1805.85|1
Mix |1806.49|1.0004
Learned |1833.70|1.0154
Hindsight minimum |1780.85|0.9862

**FAIL** for 5% savings. Learned/horizon paired 95% interval [1.0150,1.0159]. All three rules chose identically on each of 54 batches. The 27.85 ms difference comes entirely from routing. Even choosing the cheapest measured arm per batch after seeing the results, at zero selection cost, leaves only 1.38% savings on this sample. This diagnostic is optimistic and specific to the four measured constructors. [Summary](summary.json) and [raw batches](runs.jsonl).

## R781 · Deliberate disagreements

New orbits, ten workloads per (vocabulary size, batch count) cell: (8,68), (10,78), (10,128), (8,160). Chosen from predicted crossover bands before testing. Independent verification found 2214 feasible and 2126 infeasible tasks. The mix rule differed from horizon in all 40 and matched learned in all 40. These are boundary cases, not a random deployment mix.

**UNCERTAIN** for 1% mix savings. Mix 1227.15 ms versus horizon 1231.87 ms, ratio 0.9962 [0.9838,1.0092]. Learned took 1242.15 ms. Compiling horizon to integer switches preserved its choices and reduced aggregate routing from 0.586 to 0.116 ms. With 0.191 ms compilation this projects to recovery at 17 batches compared with evaluating the original pooled means, conditional on this sample. [Summary](../r781/summary.json).

## R782 · Compile the learned decision

For the frozen fit only, enumerate a superset of possible per-task features at both sizes. Pure count ranges from 0 to 5, double count from zero to the remaining vocabulary size and distinct label count from 3 to 5 (two labels allow only four distinct triples). All fitted costs on this superset are positive, so clipping is inactive. For each pair of constructors bound the maximum cost difference over those feature vectors. If setup difference plus the batch-size-scaled upper bound is strictly negative against every competitor, the winner is fixed. Otherwise refine by size counts, then sum integer features before a single matrix product. Gaps within 0.01 ns trigger the original evaluator. Requires valid distinct-key vocabularies of size 8 or 10. The first implementation attempt failed before timing because an integer matrix could not hold infinity. Explicit float64 loading fixed it.

**PASS** for routing overhead alone. 94 archived decisions and 1000 additional random functional checks matched. Of the 94, 18 required only length and 76 required aggregates. Routing fell from 31.01 to 7.55 ms, ratio 0.2434 [0.2393,0.2476]. Median compile cost 1.739 ms projects to seven batches to repay versus original regression. Replacing only selection costs in archived totals projects R780 to 1809.40 ms and R781 to 1228.30 ms before compilation. Both exceed the corresponding simpler rule with identical decisions. No live end-to-end speedup inferred. [Samples](../r782/samples.json) and [summary](../r782/summary.json).

## Accounting and replay

R780 profile loading and extraction took 41.65 ms. Fitting pooled, mix and learned rules added 0.20, 0.33 and 13.14 ms respectively. The prior four-arm timing calls alone cost 2608.43 ms, excluding earlier experimental setup. All three rules use this profile. A fixed policy needs no training. Charging full profiling to just 54 batches would swamp the measured gain over compact. This is an incremental analysis assuming the archived profile is available. No human or energy cost measured.

Times are medians of five shuffled repetitions with fresh method setup. Add the common precomputed pair/cut initialization reading and median support setup once per batch. Code imports, sampling, logging and independent offline audit are excluded. Route totals combine the measured selection time with the chosen constructor reading, so identical choices share timing noise. R782 uses 21 repetitions and 11 compilation readings. Bootstrap resamples workload units within each cell, 10000 draws, seeds 780–782. Intervals condition on the profile, fitted model and shared host. No cross-host uncertainty estimate.

Protocols in research/R780.md through R782.md. Python 3.12.14, NumPy 2.3.5 float64, integer masks, AMD EPYC 9V74 uncontrolled frequency, CPU 2 for R780/R782 and 3 for R781. Raw ns, mode labels, random seeds, panels and fit parameters are archived. R780 seeds 7801–7806, R781 seeds 7811–7820. Scripts read upstream archives, including R782 replaying frozen decisions. Fresh timings will vary.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
mkdir "$D"/{a,b,c}
taskset -c 2 python scripts/r780.py "$D/a"
taskset -c 2 python scripts/check_r780.py "$D/a"
taskset -c 3 python scripts/r781.py "$D/b"
taskset -c 3 python scripts/check_r781.py "$D/b"
taskset -c 2 python scripts/r782.py "$D/c"
```

Next test a cold start with no historic profile. Can a simple analytic cost estimate recover enough of the gain over fixed compact to justify any calibration? Do not optimize a richer selector on the R780 sample where the measured headroom is already too small.
