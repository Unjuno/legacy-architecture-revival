# R189 · A tie flag recovered 25 languages but missed 17 recoverable errors

**UNCERTAIN** for the registered three-point gain in each block. At 48 observations, targeting ties recovered 350/384 versus 329.64 expected from the same random allocation. The aggregate difference was 5.30 percentage points. Only one block established the practical threshold by lower bound.

|Block|Ties /128|G exact|R expected|G minus R pp [95%]|
|---|---:|---:|---:|---|
|18901|12|114|108.31|4.44 [1.46,7.82]|
|18902|12|119|113.22|4.52 [1.44,7.84]|
|18903|18|117|108.11|6.95 [3.25,10.71]|

|Starting calls|Stop D|Compile C|Random R expected|Target ties G|Extend all A|Extra calls G / A|
|---|---:|---:|---:|---:|---:|---:|
|48|325|327|329.64|350|367|336 / 3072|
|56|367|368|367.46|374|376|104 / 3072|

Each row uses the same 384 tasks. The second starts after **all** tasks reach 56. It is not a continuation of the selective 48-call policy. No extra labels were given to C. R and G use equal calls. A uses a larger budget.

At 48, G corrected 25 failures and introduced none. Of 24 wrong unique leaders, only two lacked the target in the list. Eight more calls would have corrected 17 of those 24. At 56, G corrected seven and introduced none, leaving two recoverable unique-leader errors. Seven targets were absent from the fixed list across the study, making 377 the maximum reachable count. The later comparison is descriptive and one block had a degenerate interval.

Mean initial ranking time was 8.91 ms. At 48 the tie check took 0.062 ms per task. Additional simulated calls averaged 0.035 ms per task when targeted and 0.221 ms when universal. Compilation on ties added 0.650 ms averaged over all tasks. These marginal costs exclude the common first 48 observations. Real labels may have different costs. Prefer extending every task to 56 if those calls are affordable. With limited calls, next test a rule that also considers small positive error gaps against a budget-matched tie policy.

## Design and controls

[Registration bf6ec3f](../../research/R189.md). Three blocks of 128 new minimal binary five-state languages, with distinct transition topologies excluding R176, R178–180, R183, R187, R188 and R181 training. R185 Z fixes a ranked list of 1024 after the first 40 observations. Each eight-call extension restarts the R186 voter cache, preserving accumulated losses and original tie order. Each answer flips independently with probability 0.05. Every task was extended to 64 in the experiment to observe all potential outcomes. Decisions use only the current prefix. Simulation work is therefore greater than the cost of running one policy.

At either checkpoint D stops. A asks eight more active questions on every task. G does so only for a tied lead. C uses R188 likelihood compilation on ties with 256 unlabeled length-71 probes and no extra labels. With a unique lead the first candidate has more weight than all others combined, so C returns D. The output remains a single 11-byte table. Only exact language equivalence is scored here.

R allocates the same number of eight-question bundles as G uniformly without replacement within a block. Each task has selection probability equal to the tied fraction. By linearity its expected correct count is D plus that fraction times the A minus D count difference. This expectation uses no target information in allocation. Fractional results are expectations. Paired percentile intervals resample tasks 10000 times per block and recompute that fraction in every draw. They compare expected performance and omit the variance of actually drawing the random allocation. Only the 48 checkpoint gates H06. H2/H3 NOT_RUN.

## Audit and reproduction

The [invalid first attempt](../r189_invalid/README.md) at 7f19dc8 retained only 56 noise bits. ctypes ignored callback exceptions at calls 57–64. All its rows were excluded. The corrected runner generates 64 bits, checks length and propagates callback errors via an invalid-response sentinel. The first audit treated an excluded query's negative score as unsigned. Signed vote counts fixed the checker without changing any corrected run data. The independent checker regenerates all full rankings, verifies every adaptive question and answer, checks tie counts and independently replays compilation and equivalence. The R186 selector regression suite passed on 12 synthetic pools in both modes.

Intel Xeon Platinum 8573C, uncontrolled frequency, one benchmark thread, GCC 14.2 with POPCNT, CPython 3.12.14, NumPy 2.3.5 and scikit-learn 1.8.0. Integer scoring, batch one, one stage measurement per task. Shared synthetic preparation 91 ms, catalogue and indexes 3.122 s. Process peak 281760 KiB. Energy, deployment timing and individual route peaks unmeasured. Three Linux workers for independent audit only.

tasks.jsonl contains initial observations, targets and noise. runs.jsonl records shortlist digests, each extension, rank, model, tie count, timing in ns and optional compiled rank and probe mismatches. scores.jsonl records equivalence and inclusion. audit.json groups paired statistics and marginal times by checkpoint and seed. From repository root with previous results available.

```sh
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
g++ -std=c++17 -O3 -Wall -Wextra -mpopcnt -shared -fPIC "$d/r185.cpp" "$d/r186.cpp" -o "$p/search.so"
python "$d/r189.py" "$p/run" "$p/search.so"
python scripts/check_r189.py "$p/run"
python scripts/r189_analysis.py "$p/run" > "$p/run/audit.json"
python scripts/r186_edges.py "$p/search.so"
```
