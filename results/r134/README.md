# R134 learned question proposals — FAIL

[Registered design](../../research/R134.md), runner ab2f9c3. Exact synthetic recoveries per 256 and paired learned minus continue percentage points.

|seed|continue|reciprocal|learned|difference [95%]|
|---|---:|---:|---:|---|
|13401|177|168|158|−7.42 [−11.33, −3.91]|
|13402|170|171|160|−3.91 [−7.03, −0.78]|
|13403|164|166|157|−2.73 [−5.47, −0.39]|

Learned gained 9, lost 45 and left 714 unchanged versus continue. Mean length-64 agreement fell in every block too. Fit took 7.652 s on existing traces (9.96 ms per task over 768, excluding initial R133 collection). No quality-matched payback. Median construction including simulated answers was 2.58–2.70 ms learned versus 2.21–2.33 ms continue. Same fixed DFA deployment, zero generator calls by construction. See audit.json for exact counts, agreement and median construction and 64-string execution µs, then paired differences, limits, gains and losses. R133 hardware and timing conventions, setup 5.304 s through R128 exclusions. No separate peak RAM, energy or monetary measurement.

Rank one alone has 1709 of 3064 votes. Every possible split therefore puts more than half on its side. Minimizing imbalance always minimizes the weight joining rank one. This is a structural consequence of the fitted distribution. It ignores whether current leaders are tied or far apart. Test a likelihood that depends on observed mismatch gaps next. No conclusion about general generation or direct decoding.

Dense replay of 2304 routes reproduced the fit, calls, outputs, identities and backward agreement counts. Follow R133 compile step and retain archived prior inputs.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python experiments/faustus_minimal/dfa_reconstruction/r134.py /tmp/r133.so /tmp/new134
python scripts/check_r134.py /tmp/new134
```
