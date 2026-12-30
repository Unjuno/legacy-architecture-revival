# R213 · The neural tie advantage did not repeat

[Registered comparison 9b0b4de](../../research/R213.md). On new topology-disjoint synthetic five-state tasks at 40 passive answers, empirical scoring beat assisted by 11 and zero input by four. **H06 UNCERTAIN**. None of the six lower limits cleared the −1 pp margin. Retain classical consensus as a control. Even the best observed exact recovery was only 157/384.

|Method|Exact /384|Agreement at length 68|Warm construction s|
|---|---:|---:|---:|
|Catalogue|155|90.22%|3.312|
|Consensus|157|91.01%|3.350|
|Binary counts|154|89.77%|3.320|
|Categorical counts|155|89.82%|3.319|
|Zero input|150|89.82%|3.331|
|Assisted|143|89.51%|3.401|
|Direct|0|63.36%|0.160|

Uniform random tie choice yields 146.31 expected recoveries, summing reciprocal tie size whenever the truth is eligible. 241 tasks had ties. No tie set filled the 1024 cap. Only 255 targets were eligible. Selecting among minimum-error candidates cannot fix the remaining 129. Direct repeats the R212 failure. No H1–3 or deployed inference test.

|Seed|Binary|Assisted|Zero|Binary minus assisted pp|Binary minus zero pp|
|---|---:|---:|---:|---:|---:|
|21301|58|52|57|−1.56 to 11.72|−5.48 to 7.81|
|21302|44|42|44|−5.47 to 8.59|−5.47 to 5.47|
|21303|52|49|49|−3.13 to 7.81|−4.69 to 9.38|

Central 97.5% paired bootstrap intervals conditional on training. Binary corrected 25 assisted errors and reversed 14 successes. Binary and categorical outputs matched 378 times. Binary sums log odds of selected transition indicators and enabled acceptance bits, with one pseudo-count for each binary outcome. Categorical replaces transition scores with log counts plus smoothing (log of count plus one). Constant normalizers cancel within slots. Both learn from the same 16384 R181 targets. Neither uses a neural model. See [R212](../r212/README.md) for shared controls and evaluation.

[Post hoc replication](replication.json) compares separate streams using the same three fits. Assisted minus catalogue went from +16 to −12, assisted minus consensus from +8 to −14 and assisted minus zero from +5 to −7. Across 768 distinct topologies, supplying observations to the model lost two net recoveries versus zero input. This descriptive comparison does not establish equivalence. Next test whether a joint distribution over whole candidate languages can improve long-word agreement under ambiguity, using the same evidence and scoring exact recovery separately.

## Accounting and reproduction

Loading training labels and fitting both priors took 8.76 ms. Each uses 55 float64 scores (440 bytes). Counting historical data creation adds 2.455 s. Historical data plus all three R181 neural fits took 18.812 s. Model load here took 2.13 ms. Common search setup was 3.070 s. Warm totals charge the scan to all except direct. Costs exclude logging, audit and common task creation. One pass, shared scans, fixed execution order and uncontrolled clock limit speed conclusions. [Summary](summary.json) includes medians and ranges. [Metadata](meta.json) includes combined peak. Xeon Platinum 8573C, GCC 14.2, Python 3.12.14, NumPy 2.3.5, one runner thread, batch one, float32 neural forward and float64 ranking.

Independent three-process exhaustive replay verified digests, score choices and language equivalence. Column counts were checked separately. Reaggregation matched byte for byte. From root with historical results:

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
g++ -std=c++17 -O3 -Wall -Wextra -mpopcnt -shared -fPIC "$d/r185.cpp" "$d/r186.cpp" -o "$p/search.so"
python "$d/r213.py" "$p/run" "$p/search.so"
python scripts/check_r190.py "$p/run"
python scripts/r213_analysis.py "$p/run"
python scripts/r213_replication.py "$p/run"
```
