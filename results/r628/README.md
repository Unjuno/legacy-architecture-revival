# R628–629 | How much does knowing the relation counts buy?

[R628 plan](../../research/R628.md) · [R628 replay](report.json) · [R629 plan](../../research/R629.md) · [Shift outcomes](../r629/report.json)

Eight synthetic inventories contain 64 distinct new wordings. The R61 MiniLM seed 17 head assigns four probabilities to each frame instantiated with Alice and Bob. Every arm passes a discrete table to the same R621 directed path executor. Supplied endpoints and two matched questions per story are unchanged. The teacher sees text only. Review means a simulated perfect author label for one selected key per inventory. The constrained assignment arm uses the additional fact that each relation occurs twice. This information is valuable and must be supplied independently for operational use.

| R628 policy | Wrong labels / 64 | Correct / 768 | Gains / losses vs raw |
|---|---:|---:|---:|
| Independent argmax | 10 | 606 | 0 / 0 |
| Expected uniform review | 8.75 | 625.125 | 19.375 / 0.25 |
| Smallest probability gap | 6 | 669 | 64 / 1 |
| Review disagreement first | 4 | 703 | 97 / 0 |
| Nonce names alone | 2 | 734 | 129 / 1 |
| Repair all shared mistakes | 9 | 623 | 17 / 0 |
| Equal-count assignment | 0 | 768 | 162 / 0 |
| All author labels | 0 | 768 | 162 / 0 |

**R628 primary UNCERTAIN.** Single-pass gap review gained 5.71 percentage points over uniform review (95% paired interval −1.36 to +12.79). Only “T has a branch named H” was wrong under both probes with the same label. Its intended meaning is part of, but the wording is ambiguous. Correcting it alone recovered 17 answers. Accidental rejection of a negative query can disappear after fixing just one link, so partial label repair need not improve every answer. The assignment result is a descriptive structural control. It maximizes summed natural log probabilities by duplicating each relation slot twice and solving a linear assignment. It uses no review and no extra teacher pass.

## R629 | Incorrect counts can force errors

A post-hoc intervention moved one phrase from each block to the next. Each score vector was retained once, so acquisition context did not change. This gives a known distribution shift in counts while introducing fresh paths. Compare only within each suite. The soft rule maximizes the same objective minus one per entry above two in each class, requiring every class to appear. The oracle receives counts alone.

| R629 policy | Wrong labels | Correct / 768 | Gains / losses vs raw |
|---|---:|---:|---:|
| Independent argmax | 10 | 602 | 0 / 0 |
| Soft count penalty | 9 | 638 | 50 / 14 |
| Forced equal counts | 9 | 671 | 133 / 64 |
| True counts | 0 | 768 | 166 / 0 |

**Finite suite PASS** for a two-point gain from forced equality. The net gain was 8.98 points, with block differences from −13 to +31 correct out of 96. Two blocks regressed. Adjacent blocks share acquisition batches. No independent population interval is claimed. With true multiplicities 1, 2, 2, 3 in some order, the class with three elements can occupy only two slots under equality. At least one label per block must therefore be wrong even with a perfect teacher. The observed nine errors are one above that floor. This bound concerns labels, not query errors. Correct counts do not generally identify which item belongs in each slot.

## Reproduction and cost

Use the [R621 pinned model and environment](../r621/README.md), Python 3.12.14 and SciPy 1.17.0. Intel Xeon Platinum 8573C, CPU 2, one thread, uncontrolled clock, quantized ONNX teacher, float32 embeddings, float64 assignment, eight facts per probe, one story per execution. Load and warmup 461 ms. First batch median 321 ms (303–401), second 321 ms (300–402). Median equal-count selection 56 µs, binding 5 µs and 48 executions 319 µs. Fixed policy order, one run per inventory. Selection excludes common key sorting and tie shuffling. Report ns matrices give minimum, median and maximum rows for selection, conversion and execution columns. R629 is offline replay only. Review labor, acquiring counts, isolated peak memory and direct-teacher story speed were not measured. This is an H1 and H06 diagnostic. H2, H3 and direct structural generation remain open for this task.

The first three commands replay archived data without teacher weights. The remaining commands collect into a fresh path. R629 reads the archived R628 scores. Metrics arrays give correct queries, incorrect frames, gains and losses. The R628 checker independently traverses paths and checks the assignment against all 2,520 distinct balanced labelings. R629 checks hard optima by enumeration over all four-way assignments of eight keys. Neither verifier certifies author semantics.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python scripts/check_r628.py results/r628
python scripts/r629.py results/r629/report.json
python scripts/check_r626.py results/r626
taskset -c 2 python scripts/r628.py results/new628 /tmp/r621model
taskset -c 2 python scripts/evaluate_r628.py results/new628 results/new628/rows.jsonl
python scripts/check_r628.py results/new628
```

Next compare a learned count predictor with independent argmax and equal assignment on disjoint, naturally unbalanced inventories. Charge the source of the histogram and test whether a second name probe is cheaper at matched quality.
