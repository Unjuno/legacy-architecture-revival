# R178 · Eight disagreement queries recover 96 more languages

**PASS for H06 on this synthetic acquisition intervention.** Replacing eight uniform questions with eight targeted questions raised exact recovery by 25 percentage points. 97 failures became successes, one success became a failure and 286 outcomes were unchanged. This supports H1 for better acquired tables in the same deterministic executor. No generator was used. H2 and H3 NOT_RUN.

|Block|Target in 64|Base exact|Repeat exact|Uniform exact|Active exact|Active minus uniform pp [95%]|
|---|---:|---:|---:|---:|---:|---|
|17801|121|71|77|80|112|25.00 [17.97,32.81]|
|17802|116|65|69|72|108|28.13 [20.31,35.94]|
|17803|120|80|81|87|115|21.88 [14.84,29.69]|

Each row contains 128 tasks. All paired task bootstrap lower bounds exceeded five points (10000 draws each, conditional on the policy and panel). The separate length-68 metric overstates recovery.

|Policy|Total calls|Exact /384|Exact %|Uniform length-68 %|Median additional ms|
|---|---:|---:|---:|---:|---:|
|Base|48|216|56.25|94.25|0|
|Repeat|56|227|59.11|94.98|0.554|
|Uniform|56|239|62.24|95.97|0.983|
|Active|56|335|87.24|99.00|3.494|

Of 49 active failures, 27 had no correct candidate and 22 failed selection. Even perfect late ranking would stop at 357/384. Next compare earlier disagreement acquisition against wider shortlists at fixed total calls on fresh topologies.

## Resource accounting

Shared task and initial transcript generation took 84.16 ms for the batch. The decoder subprocess including I/O took 17.183 s wall, with 156136 KiB child peak. Setup took 3.709 CPU seconds and per-task search CPU time ranged from 24.65 to 71.58 ms (median 33.21). One randomized-order late measurement per arm per task includes answer simulation and selection. Active precomputes all short-word responses, controls evaluate only requested words. The mean extra wall cost of active versus uniform was 2.31 ms/task. With shared decoding amortized over 384 tasks the measured decoder plus late stages averaged 48.59 ms active and 46.28 ms uniform. These exclude task generation, intermediate file handling outside the subprocess, verification and deployment. Each exported machine requires 11 uint8 values and zero generator calls. No matched-time, whole-process RAM, energy or deployment speed claim.

## Scope and replay

[Plan](../../research/R178.md) at 82068c1. All 384 minimal five-state synthetic targets have distinct transition topologies absent from R176. All methods know the size. Only the first 48 observations go to the C++ shortlist builder. It scans the R177 catalogue and keeps 64 candidates sorted by error, transition tuple and accepting mask. No late answer can bring back an excluded language. The fixed R152 panel was designed for four states. There is no claim it is optimal for five.

The base arm stops immediately. Repeat rechecks the first eight panel words. Uniform samples eight new words without replacement. Active chooses a word separating the current top two while splitting the top 16 as evenly as possible, allowing repeats. The same independent noise bit at each call index couples arms within a task. All use minimum mismatch and the same initial rank tie break. Product traversal tests equivalence on every finite input. Backward averaging on state pairs evaluates uniform length-68 accuracy. Neither metric is available to the query policy.

tasks.jsonl records targets, initial traces, uniform probes and extra response flips. search.txt starts with topology and language counts, setup CPU ticks and ticks per second. Each task has search ticks then 64 records of mismatch, ten destinations and accepting mask. decisions.jsonl contains each eight-call trace, selected zero-based rank and elapsed ns. scores.jsonl lists equivalence, accuracy and late milliseconds per arm. audit.json includes timing ranges and block summaries.

Independent replay checks topology exclusion, minimality, sampled questions, response noise, all retained scores, active choices, tie handling and exact equivalence against canonical equality. Full shortlist reproduction by independent vectorized scoring covers the first task of each block. Other shortlist boundaries depend on the C++ implementation. The shared catalogue and checker refactor also passed R177 compilation and byte-identical R177 audit and task replay from saved search output.

## Reproduce

Xeon Platinum 8573C, uncontrolled clock, one thread, GCC 14.2 with POPCNT, CPython 3.12.14, NumPy 2.3.5 and scikit-learn 1.8.0. Integer search, float64 agreement. Run from repository root with prior results present.

```sh
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
g++ -Wall -Wextra -O3 -mpopcnt "$d/r178.cpp" -o "$p/decode"
python "$d/r178.py" "$p/run" "$p/decode"
python "$d/r178_queries.py" "$p/run"
python scripts/check_r178.py "$p/run"
```
