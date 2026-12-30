# R131 short counterexamples and oracle repairs

[Registered diagnostic](../../research/R131.md) at a18da06 on opened R130 development cases. **UNCERTAIN** for recovering at least half of original teacher failures by correcting answers while retaining the original questions. Each 95% bootstrap interval spans half.

|Seed|Teacher failures|Any one correction recovers|All corrected, fixed questions|Conditional interval|Clean adaptive recoveries|Adaptive regressions|
|---|---:|---:|---:|---|---:|---:|
|13001|90|38|49|44.4–64.4%|76|1|
|13002|81|32|42|40.7–63.0%|72|2|
|13003|87|42|48|44.8–65.5%|72|0|

Across 768 rows the 128-voter teacher went from 510 exact languages to 649 with fixed corrections (zero regressions), or 727 when all answers were clean from the start (220 recoveries and three regressions). Adaptive replay recovered 82 cases missed by fixed repair and lost one fixed recovery. Of the 119 residual fixed failures, every corrected trace still admits the true structure but a lower catalog ID ties it. Sixteen original failures had no flipped response. This isolates ambiguity under the actual queries and tie rule. A single correction is selected retrospectively among all wrong answers. Neither oracle is a deployable correction policy.

|Arm|Failed routes|Shortest witness length 0 / 1 / 2 / 3 / 4 / 5 / 6|Failed despite perfect length 64|
|---|---:|---|---:|
|Eight|286|60 / 91 / 70 / 38 / 14 / 12 / 1|8|
|Hybrid|274|66 / 92 / 68 / 26 / 14 / 7 / 1|9|
|Teacher|258|66 / 82 / 56 / 27 / 17 / 8 / 2|16|

For teacher key 13001033 the target 36388 and selected 30435 agree on every length-64 string yet disagree on the empty word. Shortest means the first mismatch in breadth-first product traversal, breaking ties alphabetically. Empty string is a witness, JSON null means equivalence. Short witnesses are diagnostic and do not imply that asking them early prevents failure. Compare short versus random initialization prospectively with equal query counts.

Dense replay checked all 2304 outcomes against shortlex enumeration, recomputed individual and fixed corrections and reproduced clean adaptive decisions using stable sorting. The R110 catalog and R130 exact length counts are shared. Single CPU process, 28.89 process seconds for generation, diagnostic only. Use the R130 environment and archived R123 priors and R130 traces from root.

```sh
cc -O3 -shared -fPIC experiments/faustus_minimal/dfa_reconstruction/r129.c -o /tmp/r131.so
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python experiments/faustus_minimal/dfa_reconstruction/r131.py /tmp/r131.so /tmp/new131
python scripts/check_r131.py /tmp/new131
```
