# R149 conditional mask recovery — diagnostic PASS

[Registration](../../research/R149.md), code 7755dd5. All 768 R147 development rows. T supplies correct transitions, A uses the archived classical selection. The mask is the four acceptance bits. Counts of equivalent languages.

|Transitions|Direct D mask|Majority, zero ties|Majority, D ties|Minimum loss among minimal machines|
|---|---:|---:|---:|---:|
|T, diagnostic only|71|649|648|666|
|A, available|21|223|223|224|

With T, majority minus direct paired percentage points were 75.00 [69.14,80.86], 74.22 [67.97,79.69], 76.56 [71.09,81.64]. Each exceeds the 20-point gate. The 24 noisy answers uniquely favor the correct mask on 567 tasks, tie it with others on 190 and exclude it on 11. At least one state had no observed word **ending** there on 168 tasks. Unvisited here refers to endpoints only.

The high conditional recovery requires correct transitions. Using the classical transitions, the minimum-loss minimal rule reproduces the intact R147 count. A searches minimal machines, so unrestricted mask optimality does not follow from its definition alone. The independent checker verified on these 768 rows that A's mask also minimizes loss over all 16 masks for its chosen transitions. D tie resolution offers no aggregate advantage. Keep classical joint selection. Next compare adaptive questions chosen to distinguish competing transition graphs with standard balanced acquisition at equal cost and noise, using no gold components.

The runner enumerated masks and checked language equivalence. Independent replay counted labels by endpoint, verified every loss and selection and used canonical identity for equivalence (both transition sources have canonical reachable numbering and the target is minimal). Audit contrasts give mean, bounds, gains and losses. R148 hardware, Python 3.12.14, integer CPU, one thread, 4.28 process seconds for the runner. No fitting or deployment timing.

```sh
OPENBLAS_NUM_THREADS=1 python experiments/faustus_minimal/dfa_reconstruction/r149.py /tmp/new149
OPENBLAS_NUM_THREADS=1 python scripts/check_r149.py /tmp/new149
```
