# R229 · Restoring coverage recovered only one language

[Registration 142b81b](../../research/R229.md) · [raw decisions](runs.jsonl) · [summary](summary.json) · [environment](meta.json)

**H06 FAIL** on the finite R228 replay. The 16 active questions were chosen from the original pool. Rescoring all 3,705,306 languages using all 56 answers restored all nine missing targets to the top 1,024. Replacing the old winner only on strictly lower loss recovered one of nine against a five-case threshold. No regressions. Exact recovery rose from 366 to 367 of 384. Taking the catalogue leader even on ties gained one and lost two, leaving 365. A different tie order alone can hurt.

[Post hoc diagnosis](diagnostic.json) gives task key, gold loss minus minimum and zero-based refreshed rank for each remaining failure. All eight unresolved exclusions had strictly positive gaps, six by one answer and two by two answers. Even perfect tie handling cannot recover these eight under minimum observed error. Across all 17 residual failures six tied for minimum. The fixed questions and noisy responses constrain this result. Test refreshing **before** further active questions to let newly admitted candidates influence which distinctions are observed.

## Marginal decision cost

Each omitted candidate had at least as many errors at 40 as the last retained candidate. Further observations cannot erase errors. If the incumbent's updated error count is at most that cutoff, no omitted candidate can strictly improve it. This certificate requires the original minimum to be recomputed within the retained set at 56. It preserves the strict winner only, without providing a refreshed list.

|Seed|Scans /128|Gated / full time [paired 95%]|
|---|---:|---:|
|22801|1|0.0043 [0.00015,0.01284]|
|22802|3|0.0199 [0.00015,0.04548]|
|22803|6|0.0341 [0.00894,0.06336]|

**H02 PASS** for skipping refresh. Decisions matched on all 384 tasks. Mean marginal task median 0.059 ms gated versus 3.008 ms full. Sparse scan counts limit bootstrap precision. Inputs include the updated incumbent and initial cutoff, available inside the original selector. Timings exclude computing those inputs, original acquisition, serving and shared index setup (1.055 s). No end-to-end speed or teacher claim. Single thread, batch one, uncontrolled clock, GCC 14.2.0 AVX2 integer scan. Three randomized pairs per task. Summary timings in ns, columns full then gated, task statistics min, median and max. Transition triples are gains, losses and unchanged.

## Reproduction from root

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
g++ -std=c++17 -O3 -mavx2 -mpopcnt -shared -fPIC "$d/r229.cpp" "$d/r228.cpp" -o "$p/search.so"
python "$d/r229.py" "$p/run" "$p/search.so"
python scripts/test_r229.py "$p/run" "$p/search.so"
python scripts/test_r225.py "$p/search.so"
python scripts/r229_analysis.py "$p/run"
```

Independent exhaustive direct transition scoring verified 384 winners and strict replacements. R225 regression checks passed and both analysis outputs reproduced byte for byte.
