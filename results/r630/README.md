# R630–631 | Are learned counts worth generating?

[R630 plan](../../research/R630.md) · [R630 summary](report.json) · [R631 ablation](../../research/R631.md) · [R631 records](../r631/report.json)

Twelve disjoint synthetic inventories contain six new frames each. Each inventory includes all four relations, with either one tripled or two doubled. The R61 MiniLM seed 17 head sees only instantiated text. We trained on the 64 fixed-name R628 scores and author labels. No R630 labels enter fitting. Each R630 seed generates 1,024 training tasks from that same pool, then fits three small networks. Resampling adds combinations without adding independent knowledge. Within each relation the evaluation generator repeats its forms to six slots to keep sampling uniform. It issues a positive and a one-relation mutation per story with supplied endpoints. All arms export the same discrete relation table to the standalone R621 path executor. No network runs in that executor.

| Method | Frame errors / 72 | Correct queries / 1,152 | Accuracy % |
|---|---:|---:|---:|
| Fixed names, argmax | 8 | 1,008 | 87.50 |
| Nonce names, argmax | 5 | 1,048 | 90.97 |
| Four mandatory slots | 5 | 1,086 | 94.27 |
| Nearest legal counts from probability sums | 7 | 1,050 | 91.15 |
| Learned counts and assignment | 3 | 1,106 | 96.01 |
| Direct table MLP | 3 | 1,095 | 95.05 |
| Independent local MLP | 3 | 1,095 | 95.05 |
| Supplied true counts, diagnostic | 0 | 1,152 | 100 |
| R631 linear calibration | 2 | 1,108 | 96.18 |
| R631 calibration plus mandatory slots | 1 | 1,139 | 98.87 |

**R630 primary UNCERTAIN.** Learned counts gained 1.74 percentage points over mandatory slots (paired 95% interval −1.17 to +4.65). The count decoder selected one of ten positive histograms from classwise sums and maxima. It recovered nine histograms exactly. Each of the other three forced one wrong label. The assignment maximizes summed log probabilities. In the presence control, one slot is reserved for each relation and each free slot pays the best log score for its row. This enforces coverage without knowing actual counts.

The direct decoder labels every row from its log probabilities and the pooled summary, with no search or repair. It generated nine exact tables, but removing the summary reproduced every one of its 72 decisions. H08 feasibility applies only to finite knowledge tables. Neither the inference algorithm nor arbitrary rules were generated. The direct and count arms missed equally many labels but lost different queries. Counts gained 103 answers and lost five versus raw, direct gained 89 and lost two.

**R631 post-hoc UNCERTAIN.** One linear fit on the original 64 examples gained 1.13 points over direct generation (−1.36 to +3.61), narrowly missing the lower-bound criterion. Adding mandatory slots fixed 44 answers versus direct and lost none. The best practical point estimate is exploratory. The coverage assumption is supplied and could be wrong outside this grammar. Confirm it against missing relations on an untouched inventory before adoption. No direct teacher story benchmark, isolated memory gate, H2 or H3 system pass follows here.

## Costs and integrity

Intel Xeon Platinum 8573C, CPU 2, clock uncontrolled, single thread, Python 3.12.14, SciPy 1.17.0, R18 requirements and [R621 model](../r621/README.md). Quantized ONNX with float32 pooling, float64 downstream training. Archived R628 fixed-name acquisition totals 2.663 s excluding initialization and unknown author effort. Charge that once for a learned method or divide by the number of inventories sharing the training pool. R630 teacher load and warmup took 0.463 s. One fixed-name batch of six cost a median 257 ms (232–373), nonce batch 245 ms (233–331). Each arm consumes just its specified batch.

R630 median sampling and feature preparation took 49 ms per fit block, shared among networks. Count training took 169 ms, direct 826 ms, local 806 ms. Twelve independent fits per method measure seed variation. A deployed fit can be reused. All 36 fits reached the registered 100 epochs with scikit-learn convergence warnings, also on refit. No claim of convergence. Count construction and binding had separate medians of 545 and 13 µs. R631 trained once in 9.87 ms. Its calibrated assignment and binding together took a median 223 µs per inventory and execution took 349 µs per 48 sequential stories. Fixed order, single measurements per block, no speed ranking from these microtimings. Human labeling, file delivery and upstream training are excluded. In particular, raw mandatory slots require no R628 supervision.

The first attempt stopped after warmup due to an incorrect inventory module reference. The empty probe log and metadata remain in results/r630_attempt1. Collection succeeded after fixing that reference. R630 evaluation code revision is 346bfebc. The checker verifies all constrained choices against 4,096 assignments per block and replays paths by DFS. Metrics arrays contain correct answers, frame errors, exact histograms, gains and losses against raw, and exact tables. Timing matrices show minimum, median and maximum rows for generation, binding and execution. R631 metrics omit histogram and exact-table counts and use direct as reference. Timings are in ns in raw records.

## Reproduce

Use fresh paths for acquisition. The archive checks below require no teacher weights. R631 reads archived scores and direct outcomes.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python scripts/check_r630.py results/r630 --refit
python scripts/r631.py results/r631/report.json
taskset -c 2 python scripts/r630.py results/new630 /tmp/r621model
taskset -c 2 python scripts/evaluate_r630.py results/new630 results/new630/rows.jsonl
python scripts/check_r630.py results/new630 --refit
```
