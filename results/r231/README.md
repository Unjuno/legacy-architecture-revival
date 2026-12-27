# R231 · Tie priority changes questions more often than candidate replacement

[Protocol b7258d4](../../research/R231.md) · [individual records](runs.jsonl) · [summary](summary.json) · [environment](meta.json)

**H06 FAIL** on this finite replay. Replacing the candidate set while retaining the original tie rule recovered one of nine excluded targets, below the required five. It lost no previously correct answers. Keep the original pool for this workload.

Here the first letter specifies membership and the second specifies priority. This differs from R230's question-source and selector labels. O means the 40-answer ranking, N the 48-answer ranking. Each ranking breaks equal losses by catalogue order. At every decision the current error count comes first. Priority applies only to ties. Even candidates admitted at 48 have a defined 40-answer priority. The same pool and priority govern the eight active questions and final winner.

|Route|Changed sequences vs OO|Changed winners|Exact gains / losses|Exact /384|Correct /38,400|
|---|---:|---:|---:|---:|---:|
|OO original|0|0|0 / 0|366|38,223|
|ON priority only|383|15|3 / 1|368|38,215|
|NO membership only|218|4|1 / 0|367|38,219|
|NN both|384|15|2 / 1|367|38,189|

The pools shared a median 428.5 of 1,024 candidates (range 95–835). Under N priority, replacing membership gained one and lost two. Under N membership, changing priority gained one and lost one. Effects depend on the other factor. The original route retained the highest sampled accuracy on length-68 inputs. The small changes in exact recovery do not establish a generally better policy.

H07 remains descriptive. With original priority, membership changed 78, 74 and 66 sequences per 128. Conditional paired 95% intervals for the exact gain in percentage points were [0,0], [0,0] and [0,2.34]. Reused tasks and rare discordances limit inference. No H1–3 decision. Close the unconditional refresh branch. A more informative next comparison is R188's optimized likelihood teacher versus a single table at fewer observations, with the R187 recurrent control. Report whether teacher disagreement justifies transfer before interpreting speed.

## Reproduction from root

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
g++ -std=c++17 -O3 -mavx2 -mpopcnt -shared -fPIC "$d/r230.cpp" "$d/r228.cpp" -o "$p/search.so"
python "$d/r231.py" "$p/run" "$p/search.so"
python scripts/test_r231.py "$p/run" "$p/search.so"
python scripts/r231_analysis.py "$p/run"
```

All R230 diagonal traces and outcomes reproduced. Python replay using direct loss recomputation and explicit tuple sorting verified all 1,536 traces, selected models and exact labels. Reanalysis matched byte for byte. R228 synthetic tasks and flip positions are shared. One shuffled execution per cell, batch one, one CPU thread, uncontrolled clock, GCC 14.2.0 AVX2 integer scan. Diagnostic refresh time median 3.305 ms. Summary gives min, median and max in ns. Shared scan, update, refresh and diagnostic sorting are separate from eight calls plus serialization and 100 predictions. No deployment timing claim.
