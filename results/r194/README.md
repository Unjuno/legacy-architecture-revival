# R194 · Weighted probe selection

[Protocol](../../research/R194.md) 076335b. Fresh synthetic five-state targets excluded prior topologies through R193. The first 40 answers and 1024 candidates match across arms. Each subsequent question must distinguish the two leaders. Over the best 16 candidates, choose the first of 511 words minimizing the absolute difference between yes and no vote totals. Uniform gives each candidate one vote. Weighted gives 19^(12−g) votes for integer excess error g from zero to twelve, zero above. The dimensionless odds 19 assume independent 5% flips. Twice the maximum total fits signed int64. Both arms update all losses and break ties by initial rank. Noise is shared by call position, even when questions diverge.

## Replay on Linux from root

```sh
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
g++ -std=c++17 -O3 -Wall -Wextra -mpopcnt -shared -fPIC "$d/r185.cpp" "$d/r186.cpp" -o "$p/search.so"
for a in uniform weighted; do
    python "$d/r194.py" "$p/run" "$p/search.so" "$a" || exit 1
    python scripts/check_r190.py "$p/run/$a" || exit 1
done
python scripts/r194_analysis.py "$p/run"
```

Use separate processes for catalogue initialization. The checker uses exhaustive shortlist reconstruction and maximizes the lighter side of each vote. Original r186.cpp from 076335b reproduced every uniform non-timing run field. Timing uses one sequential measurement per task, GCC 14.2, CPU batch one, single runner thread, uncontrolled clock, int32 uniform and int64 weighted accumulators. See each meta.json for setup, processor, Python, NumPy and peak RSS. Runtime comparisons are descriptive. No generative model, teacher or H2/H3 decision.

## Findings

**H06 UNCERTAIN. Retain uniform voting.** At 48 answers the trace changed on 376/384 tasks and the output DFA changed on 40. Five errors were corrected, five correct answers lost and 30 wrong models replaced with other wrong models. Both policies recovered 323/384. Seven targets were absent from the common shortlist.

|Seed|Uniform|Weighted|Weighted minus uniform, paired 95% interval pp|
|---|---:|---:|---:|
|19401|101|102|−1.56 to 3.13|
|19402|113|113|−3.13 to 3.13|
|19403|109|108|−3.13 to 1.56|

Each 128-task block used 10000 bootstrap draws. All intervals include the one-point threshold. Equality of observed totals does not establish equivalence. After 56 answers the secondary comparison was 365 uniform versus 363 weighted (two fixes, four reversals). Repeated calls within the adaptive sequence rose from 282 to 400 through 48 and from 950 to 1423 through 56. These counts alone cannot identify the effect of repetition.

First eight probes took 119.33 ms total for uniform (median 0.165 ms, range 0.114–5.055) and 150.80 ms weighted (0.207, 0.150–5.004). The identical initial scan took 4.055 versus 3.650 s across runs, dwarfing this contrast. No end-to-end speed inference is justified. Totals exclude setup, initial observation generation, file handling and auditing. Next isolate repeats by preferring unused words among equally balanced probes while preserving both leader disagreement and uniform scoring.
