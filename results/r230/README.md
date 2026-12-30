# R230 · Earlier refresh changed every question sequence for one net recovery

[Protocol f66a637](../../research/R230.md) · [runs](runs.jsonl) · [analysis](summary.json) · [environment](meta.json). Synthetic replay of R228, all 384 tasks. The first 48 observations are fixed. O keeps the original 1,024 candidates and their tie order, updating their losses. N ranks the entire catalogue on all 48 observations and keeps 1,024 in loss then catalogue order. The first letter selects the list asking questions 49–56. The second selects the list answering the final reconstruction problem.

|Route|Exact /384|Correct /38,400 long words|Mean warm suffix ms|
|---|---:|---:|---:|
|OO original|366|38,223|0.641|
|ON change final list|367|38,240|untimed|
|NO change question source|367|38,190|untimed|
|NN change both|367|38,189|3.443|

**H06 FAIL** on this census. Eight of nine excluded targets re-entered at 48, but NN recovered only one of those nine. Against OO, NN corrected two errors and introduced one. The net gain of one exact language accompanied 34 fewer correct predictions on length-68 words. Against R229 strict late refresh there was one win and one loss. Avoid an unconditional rescan here.

**H07 descriptive**. Every eight-question sequence changed at least once. On the original final list, changing the question source corrected one error without losses. On the refreshed final list it corrected one and introduced one. For this latter contrast the three paired 95% intervals in percentage points were [-2.34, 0], [0, 0], [0, 2.34]. Very few discordances, reused tasks and a degenerate interval preclude a general claim. Membership and tie order changed together. The next control should keep original order for shared candidates to isolate the effect of admitting new candidates.

The simulator matches flip positions between policies, including repeat observations. Exactly eight extra calls per route. Time starts with the initial pool and 48 answers available. It includes updating or rebuilding the pool, active selection, simulated answers, validation, serialization and 100 predictions via the same 11-byte interpreter. Shared setup 0.988 s and acquisition through 48 excluded. Same process, uncontrolled clock, one thread, batch one, GCC 14.2.0 AVX2 integer scan. Three randomized pairs per task. Raw ns arrays give preparation, selection, serving and total. Summary sums task medians separately and reports min, median and max totals. Changes are gains, losses and unchanged. No teacher comparison or H1–3 decision.

## Reproduction from root

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
g++ -std=c++17 -O3 -mavx2 -mpopcnt -shared -fPIC "$d/r230.cpp" "$d/r228.cpp" -o "$p/search.so"
python "$d/r230.py" "$p/run" "$p/search.so"
python scripts/test_r230.py "$p/run" "$p/search.so"
python scripts/r230_analysis.py "$p/run"
```

The Python replay used the scalar mask path and recomputed every refreshed row's 48-answer loss. All 768 question sequences and 1,536 winner checks passed. Reanalysis matched byte for byte.
