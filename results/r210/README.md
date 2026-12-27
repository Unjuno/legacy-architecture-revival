# R210 · Global rank frequencies hurt active reconstruction on this sample

[Protocol d30388b](../../research/R210.md). Retain uniform voting. Learned selection corrected one uniform failure but broke ten successes (−2.34 pp). H06 **UNCERTAIN** under the all-block rule. The third block still allows a useful gain. These data do not establish a general disadvantage of learned question selection.

|Seed|Uniform|Reorder|Analytic|Learned|Learned minus uniform, pp|Learned minus reorder, pp|
|---|---:|---:|---:|---:|---:|---:|
|21001|117|117|116|113|−7.03 to 0|−7.03 to 0|
|21002|123|121|123|117|−9.38 to −0.78|−8.59 to 1.56|
|21003|122|122|122|123|0 to 3.13|0 to 3.13|
|Total /384|362|360|361|353| | |

Paired central 97.5% block bootstrap. Each task uses the same 48 observations and original decoder. Only the last eight adaptive probes change. All four policies search 511 words, requiring disagreement between the two leaders, and maximize the smaller vote mass among 16 candidates. See [R194](../r194/README.md) for analytical noise weights and [R209](../r209/README.md) for ordering. The learned component is a categorical rank model with deterministic query selection. It generates no DFA directly. No H1/H2/H3 test.

## Why inspect ties?

On 1152 prior synthetic tasks, 71 targets fell outside the first 16 at 48 observations and contributed no rank. With one pseudo-count per rank, the leader takes 957 of 1097 votes. This exceeds all other ranks combined. Thus the smaller vote mass always opposes the leader. The second rank always opposes it by construction, so only ranks three through sixteen decide between eligible questions. This remains true even if the leaders have identical loss.

[Post hoc stratification](ambiguity.json) shows six reversals and one gain in 54 initially tied cases, four reversals and no gains in 330 unique cases. These groups can differ in difficulty. Test a distribution conditioned on loss ties on fresh tasks before attributing failures to the global weights.

## Costs and verification

[Fit](fit.json) took 15.296 s including 3.058 s catalogue setup and reconstruction of archived shortlists. Original data collection is sunk and excluded. Reusing the fit across 384 tasks charges about 39.83 ms per task. The policy stores 16 int32 counts (64 bytes), separate from the audit file. [Construction](summary.json) summed to 4.152 s uniform, 4.236 s reorder, 4.174 s analytic and 4.171 s learned, or 19.467 s learned including the full fit. There is no demonstrated saving to amortize versus uniform. Shared setup, data generation and peak process memory are in [metadata](meta.json). Stage sums include the shared scan and two question rounds, exclude logging, verification and outer dispatch. One run per task in fixed branch order, uncontrolled clock, no inference speed claim.

GCC 14.2, Xeon Platinum 8573C, CPU batch one, one runner thread, Python 3.12.14, NumPy 2.3.5. Byte tables, int32 votes except int64 analytic. Independent three-process replay checked catalogue digests, exclusions, queries, labels and product equivalence. Training used previously audited losses and digest-checked pools. Rank counts and first-place labels were cross-checked against previous results. Summary replay was byte-identical.

From root with historical results:

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
g++ -std=c++17 -O3 -Wall -Wextra -mpopcnt -shared -fPIC "$d/r185.cpp" "$d/r186.cpp" -o "$p/search.so"
python "$d/r210_fit.py" "$p/fit.json" "$p/search.so"
python "$d/r210.py" "$p/run" "$p/search.so" "$p/fit.json"
python scripts/check_r190.py "$p/run"
python scripts/r210_analysis.py "$p/run"
```
