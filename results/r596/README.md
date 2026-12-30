# R596–597 | When missing collision rules can be inferred

[Acquisition baseline](../r595/README.md) · [R596 protocol](../../research/R596.md) · [R597 protocol](../../research/R597.md) · [R596 report](report.json) · [R597 transitions](../r597/report.json)

Synthetic extension of the R595 pair executor. These rules are invented for identifiability tests and have no historical or natural-language interpretation. A task has five named types and ten Boolean cross-type edges in lexicographic order. Exclude the empty graph. The observation is the ten-bit incidence vector equivalent to a complete probe with one witness per type, including negative information. The hidden same-type bit is one iff the type has at least two distinct neighbors. A single label hit is allowed. Every possible pair is therefore either observed or tested.

R596 groups all 1,023 tasks by relabeling before splitting (576 train, 160 unused development, 287 final). Each family receives equal weight in quality metrics. Direct generation uses a 517-parameter float64 tanh MLP with five binary outputs, copying the ten observations as hard constraints. Assisted construction projects these bits onto the closest of six common degree thresholds, breaking ties toward smaller thresholds. The classical fit minimizes training bit errors over the same six thresholds. It has explicit degree features and the correct hypothesis class. Copying alone assumes no hidden rules. Each construction compiles a discrete table and executes five fresh self-pair queries without the model. The model is called once at construction in each neural arm. No free-form generation or external teacher.

| Arm | Exact table | Self-query accuracy | Exact after hidden inversion | Mean build + check + five queries, µs |
|---|---:|---:|---:|---:|
| Copy | 8.33% | 25% | 41.67% | 11.81 |
| Fit | 100% | 100% | 0% | 29.74 |
| Direct | 100% | 100% | 0% | 130.28 |
| Assisted | 100% | 100% | 0% | 150.92 |

R596 PASS conditional on this grammar. Direct gains 91.67 points over copying and zero over fitting. Both paired intervals collapse to these observed values to rounding across ten seeds. All runs reached 200 epochs. Convergence warnings are retained. Projection added no accuracy. The inverted condition complements all five hidden bits without changing observations. It reverses the advantage over copying. No indication that learned generation is necessary here.

Common split and training data preparation took 13.95 ms. Fitting took 33.93 ms versus 187.68 ms mean neural training per seed shared by both neural arms. Charging one build to each of 287 tasks gives approximately 42.47 ms fitted and 225.07 ms direct including training, excluding common preparation. Neither measured cost component favors direct generation. For repeated execution the successful methods return the same table. Timings are descriptive, single observation per arm per graph per seed in randomized order. They start at encoded input and include Python dispatch, table construction, validation, execution and concept decoding. They exclude raw observation collection, scoring, logging and interpreter startup. No end-to-end speed claim. Batch one, CPU affinity and clock snapshot in meta.json, frequency uncontrolled. runs.jsonl stores each arm's bits and three durations in ns. report.json gives their minima, medians, maxima and means with total last. Macro columns are exact, query accuracy, inverted exact and inverted query accuracy.

## One more observation

R597 PASS on the shared convention. Frozen R596 predictions, no retraining. Replay every five-bit inversion mask in lexicographic order. The all-zero and all-one masks form the shared subset. Query the first same-type pair and propagate its discrepancy across the other four. Both direct and fitted went from 50% to 100% exact on those four, fixing 2,870 cases without regressions. Repeating an already known cross observation or correcting just the observed bit leaves those four unchanged by construction.

Across all independent masks the same propagation fixed 2,870 and broke 2,870 per method, leaving 86,100 unchanged. Exact recovery remained 6.25%. Conditional on the observed first bit, all 16 remaining assignments occur equally often with identical available information. Any single deterministic completion matches exactly one. Randomizing cannot improve this expectation. This limit assumes independent uniform inversions and no further information. Repeated seeds are paired replays, not independent new tasks. Transition keys are before and after success bits. Individual results are reconstructible from R596 rows and the mask enumeration in scripts/r597.py.

H08/H10 feasibility only, H06 conditional propagation, no H09 advantage observed. H1–H3, memory, real semantic quality, maintenance and energy remain untested here. Next compare active querying and abstention under partial correlation with a priced observation budget.

## Reproduction

Run from the root with the versions in meta.json. Use fresh output paths to retrain. For archived replay use the last two commands with results/r596 and results/r597.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python scripts/r596.py results/new596
python scripts/r596.py results/new596 check
python scripts/r597.py results/new596 results/new597
```
