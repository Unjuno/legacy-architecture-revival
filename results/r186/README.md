# R186 · Computing full responses only for voters halved selection time

**PASS** on the [preregistered H02 selector test](../../research/R186.md) (ff0be18). With the same native implementation, lazy voting (L) cut mean active time by 50.8% versus eager voting (F). Mean warm construction time fell by 7.4%. Ranking is now about 95% of the L build. All 1152 builds reproduced the independently verified [R183 W](../r183/README.md) shortlist digest, 16 question and answer pairs, final rank and 11-byte table. Thus exact recovery remains 365/384 and uniform length-68 accuracy 99.54%. This is an offline improvement. Deployment did not change and H2/H3 were not tested.

|Arm|Mean scan ms|Mean active ms|Active min / median / max ms|Mean warm build ms|
|---|---:|---:|---|---:|
|P NumPy eager|10.075|15.935|8.913 / 15.585 / 46.642|26.054|
|F C++ eager|10.387|0.971|0.501 / 0.620 / 5.544|11.387|
|L C++ lazy|10.043|0.478|0.171 / 0.261 / 5.482|10.549|

|Block|L / F active [95%]|L faster /128 active|L / F warm build [95%]|
|---|---|---:|---|
|18601|0.523 [0.394,0.691]|114|0.930 [0.880,0.981]|
|18602|0.504 [0.381,0.663]|113|0.940 [0.892,0.992]|
|18603|0.452 [0.339,0.598]|114|0.910 [0.866,0.956]|

All active-time upper bounds were below 0.75. Paired percentile bootstrap of ratios of means, 10000 task draws per block of 128. Secondary build differences include scan variation. Only 0.493 ms of the observed 0.838 ms mean build difference directly reflects selection time. P also differs in array layout, ranking implementation, language and callback overhead. The P comparison cannot isolate algorithmic benefit. One timing per arm and task, randomized order, conditional on this session. Large maxima relative to medians caution against treating these means as hardware constants.

## Why the cache works

At each of 16 steps only the 16 current leaders vote on 511 possible words. F computes every candidate's response vector up front. L computes it when the candidate first votes. For the other candidates L traverses just the selected word to update every loss. Both choose the earliest best-balanced word distinguishing the top two. A stable counting sort handles integer losses and ties by initial rank. The same callback returns the simulated noisy answer.

L expanded a mean 48.54 distinct voters out of 1024 (range 27–88) and evaluated 15824.70 individual words for uncached candidates. At most 256 different candidates can vote in 16 rounds. Reserving one byte per answer thus takes 130816 bytes versus 523264 in F. This is response storage only. Combined process peak was 271980 KiB. Reuse of a cached answer never substitutes for a fresh noisy observation.

## Reproduction and limits

Same synthetic R183 traces, [R185 Z](../r185/README.md) search and fixed 24-word panel in every arm. Warm timing starts with 40 stored observations and includes a fresh scan, 16 adaptive calls and packing. P converts the pool to NumPy integers within the build but outside its selector timer. F and L include callback wrapping and native input validation in their selector timers. Setup excluded from warm comparisons took 3.184 s for the catalogue, 39.0 ms for groups and 27.9 ms for masks. Initial acquisition, validation of the experiment, logging, energy and deployment excluded. No generator calls. One CPU thread, task batch one, uncontrolled frequency, Xeon Platinum 8573C, GCC 14.2, CPython 3.12.14, NumPy 2.3.5, scikit-learn 1.8.0, integer search and voting.

runs.jsonl contains task order, raw timings in ns, search counts, digests, decisions and models. Native work arrays list full vectors, uncached single-word evaluations and reserved response bytes. audit.json gives total, scan and selector ms in that order, with minimum, median and maximum rows in range_ms. The checker verified all search counters against R185 Z. Twelve additional pools compared both native policies with an independent NumPy implementation, including tied losses, invalid candidates and callbacks, and exact cache accounting.

```sh
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
g++ -std=c++17 -O3 -Wall -Wextra -mpopcnt -shared -fPIC "$d/r185.cpp" "$d/r186.cpp" -o "$p/lib.so"
python "$d/r186.py" "$p/run" "$p/lib.so"
python scripts/check_r186.py "$p/run" > "$p/run/audit.json"
python scripts/r186_edges.py "$p/lib.so"
```

Next prioritize a fresh comparison against a learned sequence model at deployment. Keep this construction cost separate from raw-input inference latency and charge the catalogue explicitly when estimating reuse.
