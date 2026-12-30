# R195 · Prefer unseen probes at equal balance

[Protocol](../../research/R195.md), ad13d5c. Fresh synthetic five-state tasks exclude earlier topologies through R194. Both policies share the first 40 observations, 1024 candidates and flip stream indexed by call (5% noise). The [uniform policy](../r194/README.md) always takes the first maximally balanced word separating the two leaders. Novelty breaks only balance ties, using 511 bytes to remember words across the entire task. Repetition is allowed when every optimal probe has been used. Both update every loss, retain candidate order and return one 11-byte DFA.

## Reproduction on Linux

```sh
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
g++ -std=c++17 -O3 -Wall -Wextra -mpopcnt -shared -fPIC "$d/r185.cpp" "$d/r186.cpp" -o "$p/search.so"
for a in uniform novelty; do
    python "$d/r195.py" "$p/run" "$p/search.so" "$a" || exit 1
    python scripts/check_r190.py "$p/run/$a" || exit 1
done
python scripts/r194_analysis.py "$p/run"
```

Separate processes initialize the catalogue. The checker independently enumerates candidates, reconstructs every probe with a set of previous words and tests language equivalence. Shared analysis reproduced the R194 audit byte for byte. Single CPU thread, batch one, int32 votes, GCC 14.2, uncontrolled clock. See arm-specific meta.json for CPU, versions, setup and peak RSS. One sequential timing per task includes adaptive questions, simulated answers and final selection. Initial data, catalogue setup and replay are separate. No generative model or H2/H3 inference.

## H06 UNCERTAIN

At 48 answers, novelty reduced repeats by 56% but gained one exact language (+0.26 pp). Of 183 changed probe sequences, only eight changed the output table and just one changed correctness (a win). Seven targets were absent from the shared shortlist.

|Seed|Uniform exact|Novelty exact|Novelty minus uniform, 95% interval pp|
|---|---:|---:|---:|
|19501|106|106|0 to 0|
|19502|105|106|0 to 2.34|
|19503|113|113|0 to 0|

Paired percentile bootstrap, 10000 resamples per block of 128 tasks. Two intervals are degenerate and the middle block includes the one-point threshold. The data resolve neither superiority nor equivalence.

|Adaptive calls per task|Policy|Exact /384|Repeated calls|Binary symbols|
|---|---|---:|---:|---:|
|8|Uniform|324|468|18416|
|8|Novelty|325|206|18804|
|16|Uniform|367|1283|37301|
|16|Novelty|367|587|38479|

Repeated calls include collisions with the initial 40 observations. Symbols count only adaptive inputs. At 16 calls, one win and one reversal cancelled. Novelty used more symbols for the same number of questions. First eight probes took 118.84 ms total for uniform (median 0.167 ms, range 0.118–5.460) and 119.54 ms for novelty (0.184, 0.138–3.151). Identical scan code took 3.918 versus 3.553 s, so timing variation precludes a speed claim.

Keep uniform as default. R194 and R195 moved query choices much more than recovery. Return to [R188](../r188/README.md) and test whether the lower-evidence 48-answer regime makes the optimized teacher useful enough to justify compilation. Evaluate all tasks, retain the direct table control and charge conversion cost.
