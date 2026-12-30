# R217 · One answer buys more on pairs in this sample

[Protocol fc50ff1](../../research/R217.md). **H06 UNCERTAIN** for balanced versus random questions on larger ties. The all-task difference was +2.04 pp, but no block cleared the +1 pp lower limit. Prefer pairs first under this budget given [R216](../r216/README.md). Allocation superiority remains exploratory.

|Allocation|Extra answers|No extra answer|Random draw|Random expectation|Balanced|
|---|---:|---:|---:|---:|---:|
|Pairs|129|343|350|347.81|388|
|Larger ties|129|343|344|348.37|364|

All counts are exact recoveries over the same 768 fresh synthetic five-state tasks. Within block each allocation gets the smaller of the pair and larger-tie counts. Choose smaller ties first, then input order. [Selected keys](plans.json) include 67 triples, 33 fours, 24 fives and five sixes in the larger arm. All tasks start with 40 answers. The 41st flip is shared between potential queries per task. The balanced word maximizes the smaller side among all 511 words, breaking ties in shortlex order. The decoder chooses the highest structural consensus rank matching the answer and retains first if none match. A pair therefore uses exactly the R216 decision.

|Seed|Calls|Balanced minus expected random on larger ties, pp|Larger minus pairs, balanced, pp|
|---|---:|---:|---:|
|21701|48|0.87 to 4.76|−5.86 to 1.56|
|21702|35|0.74 to 4.29|−5.08 to 0.78|
|21703|46|−0.24 to 2.06|−8.98 to −2.34|

Paired 95% intervals use 10000 bootstrap samples per block, recalculating budget and selection each time. Only the first contrast determines the decision.

## Where improvement disappears

For a fixed word and ranking, a binary response selects at most two tables. Of 129 larger ties, 50 excluded the truth from the minimum-loss set. Another 36 contained it but neither possible response selected it. The remaining 43 were recovered, including 21 gains and no reversals. For pairs all 90 eligible truths were reachable and 87 recovered (47 gains, two reversals). The chosen word matters even before noise. This bound applies to this fixed decision, not every possible word. Next compare one label per pair against two adaptive labels on half as many larger ties, keeping total calls fixed.

## Audit and accounting

Acquisition computed potential outcomes for all 442 tied tasks. The table counts simulated policy calls, not all offline evaluations. [Stage sums](summary.json) for the shared scan and consensus were 7.772 s. Selected balanced probes added 40.90 ms on pairs or 35.10 ms on larger sets. Random draws added 3.00 or 4.93 ms respectively. These exclude allocation sorting, external label latency, setup, verification and storage. No deployment or H1–3 claim. Single pass, batch one, one runner thread, Xeon Platinum 8573C, uncontrolled clock, GCC 14.2, Python 3.12.14, NumPy 2.3.5, byte tables, integer votes. See [metadata](meta.json) for shared peak and setup.

Independent three-process enumeration checked shortlist digests, rankings, both queries and winners, exact random expectations, reachability and language equivalence. Scalar sorting checked allocations and repeated aggregation reproduced both JSON outputs byte for byte. From root with historical results:

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
g++ -std=c++17 -O3 -Wall -Wextra -mpopcnt -shared -fPIC "$d/r185.cpp" "$d/r186.cpp" -o "$p/search.so"
python "$d/r217.py" "$p/run" "$p/search.so"
python scripts/check_r190.py "$p/run"
python scripts/r217_analysis.py "$p/run"
```
