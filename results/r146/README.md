# R146 matched perturbations — FAIL

[Plan](../../research/R146.md), runner cfc1985. Diagnostic only. Of 4096 R144 training structures, 4074 had an eligible observed zero and replacement. Each frozen network saw the same perturbations. Equivalent language counts and paired two flips minus one replacement in percentage points.

|Decoder|One flip|Two flips|One replacement|Difference [95%]|
|---|---:|---:|---:|---|
|Classical|770|420|1308|descriptive|
|14401|3369|2061|2775|−17.53 [−19.46, −15.54]|
|14402|3395|2119|2810|−16.96 [−18.92, −15.00]|
|14403|3390|2164|2920|−18.56 [−20.54, −16.59]|

The predicted five-point advantage for changing two answer bits reversed in every block. Moving one observed zero to a different word of equal clean truth changes two presence bits. Two flips also change two bits but affect two observations and can introduce contradictory evidence. One flip was less damaging than the replacement. Thus the full-panel collapse in R145 does not establish greater local sensitivity to presence bits. Neither diagnostic identifies a unique memorization mechanism. Avoid comparing trained-on targets to the untrained classical control as a deployment ranking.

Dense audit verified 12222 panels and 36666 network predictions. Same schema and machine as R145, 17.39 process CPU seconds, no fitting. Contrast histograms count two-flip losses, ties and gains. Next isolate the value of multiple observation panels per training language under a fixed optimization budget on unseen structures.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python experiments/faustus_minimal/dfa_reconstruction/r146.py /tmp/new146
python scripts/check_r145.py /tmp/new146 --r146
```
