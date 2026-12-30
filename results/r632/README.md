# R632–633 | When a mandatory relation is absent

[R632 design](../../research/R632.md) · [R632 results](report.json) · [R633 diagnostic](../../research/R633.md) · [R633 decisions](../r633/report.json)

**Recommendation.** Keep the R631 linear calibration and compile its independent predictions into a table when relation coverage is unknown. Use mandatory slots only with an independently established coverage guarantee. The cost of obtaining that guarantee is unknown.

We reproduced R631 (1,139/1,152 with mandatory slots), then froze 96 new synthetic frames in twelve banks of eight. Each bank has two forms per relation. Every six-item subset receives the same fixed-name teacher scores for its retained forms. Removing both forms of one relation gives four missing subsets per bank. Removing one each from different relations gives 24 full subsets. This intervention holds the quantized acquisition batch fixed. A six-item batch at acquisition could yield different scores. Nonce records are reserved. Directed endpoints are supplied. Each compiled table runs with the standard-library executor.

| Policy | Missing accuracy % | Errors / 288 frame slots | Full accuracy % | Errors / 1,728 frame slots |
|---|---:|---:|---:|---:|
| Raw teacher argmax | 87.47 | 30 | 87.21 | 180 |
| R631 calibrated argmax | 97.16 | 6 | 97.16 | 36 |
| Mandatory four relations | 76.41 | 51 | 98.11 | 24 |
| Optional one-unit bonus | 96.69 | 7 | 97.16 | 36 |
| True active set supplied | 98.11 | 4 | 98.11 | 24 |

**R632 FAIL.** With one relation missing, mandatory assignment lost 20.75 percentage points against calibration alone (95% paired interval −23.67 to −17.82). The descriptive full-set gain was 0.95 points (−0.46 to +2.35). The intervals use twelve inventory means, not the overlapping subsets as independent units. The optional bonus changed just one table. Correct support alone still leaves ambiguous assignments. The raw and calibrated baselines see identical text but calibration costs 64 labeled R628 examples.

## Exact path limit

For a simple chain of distinct nodes, let e be the integer number of wrong labels among six keys, p = 1 − e/6 the probability of a correct step and d the integer depth in {2,3,4}. All quantities are dimensionless. Draw keys uniformly with replacement. A positive succeeds with probability pᵈ. A mutated negative is falsely accepted only if the chosen step was mislabeled, the mutation chose that predicted label among three alternatives, and every other step was correct. Equal class weights therefore give

    A(d) = [1 + p^d − (1 − p) p^(d−1) / 3] / 2.

The reported accuracy averages the three depths equally. Perfect tables score one. Mandatory coverage of an absent relation forces e ≥ 1. Evaluating e from 1 through 6 gives a best possible **77.31%** at e = 1. Observed mandatory accuracy declined from 81.54% at depth two to 71.61% at depth four. This bound is specific to the fixed key distribution, directed simple chains, balanced query construction and mandatory policy. It does not bound general semantic reasoning.

The verifier independently maximizes over all 4,096 labelings, enumerates 36, 216 and 1,296 ordered chains for every table and checks its mutation counts. It also executes all positive and mutated queries through the standalone program for one representative per observed error count and depth (12 checks).

## R633 | Predicting which relations exist

A post-hoc selector trained on 1,024 simulated tasks per seed using the same R628 calibration pool. It outputs one of five active sets from sums and maxima of calibrated probabilities. Assignment is then restricted to that set. All 336 generated tables exactly matched independent calibrated predictions. Active-set accuracy was 95.83% in both strata. The registered result is UNCERTAIN because all paired differences are zero. No observed benefit. If a selector outputs the set of independent argmax labels, those decisions already attain the unconstrained maximum while satisfying that set. Reassignment cannot improve the objective. This explains the redundant computation for these outputs, with possible alternative optima under ties.

## Timing, provenance and replay

Intel Xeon Platinum 8573C, CPU 2, clock uncontrolled, single thread, Python 3.12.14, SciPy 1.17.0, R18 requirements and the [R621 pinned teacher](../r621/README.md). Quantized ONNX, float32 pooling, float64 assignment. Load and warmup 493 ms. Fixed-name batch of eight median 372 ms (325–548). R631 calibration including reading its pool took 7.30 ms here, excluding the archived 2.663 s of training probes and author work. R633 extra fit per seed median 80.02 ms (69.73–174.76). Median table construction including two calibration calls and binding was 281 µs versus R632 linear decoding 90 µs and binding 6 µs. Separate runs and fixed order, no throughput, RAM or H2/H3 conclusion. Timings in ns, R632 matrices give min, median and max for decoding and binding. R633 values give selector, independent and true-support accuracy, then selector and independent support correctness. R632 revision 73d06361 hit a name error before fitting or writing evaluation rows. ec35651c fixed the label comprehension. Probe data were retained unchanged.

Use fresh paths for collection. The first three commands check archived records and need no model weights. R633 reads archived R632 inputs. A new study should test whether a small independently verified schema can safely authorize constraints across authors, including zero or multiple absent classes.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python scripts/r631.py results/r631/report.json
python scripts/check_r632.py results/r632
python scripts/r633.py results/r633/report.json
taskset -c 2 python scripts/r632.py results/new632 /tmp/r621model
taskset -c 2 python scripts/evaluate_r632.py results/new632
python scripts/check_r632.py results/new632
```
