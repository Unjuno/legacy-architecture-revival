# R204 · Updating from candidate banks without new structure labels

[Protocol](../../research/R204.md) 34874fe. The [R203](../r203/README.md) synthetic reversal assigns acceptance probabilities 1, 1/3, 1/3 and 1/9 to four cells defined by the parity of self-loops and accepting states. Exclude prior splits including rejected R203 proposals. Each block uses 64 calibration and 256 evaluation structures with no shared transition topology. All 960 tasks receive 40 initial and eight adaptive answers with 5% independent flips. Calibration is separate from evaluation.

### What information is used

D picks the first minimum-loss table, R chooses uniformly among tied minima, F uses the frozen R202 ranking and K knows the reversal. U distributes a calibration task's unit mass among up to 16 candidates proportionally to their likelihood weights, then sums by cell. H assigns all mass to the first candidate. L uses the true calibration cell supplied by the evaluator. Each updated ranking divides add-one smoothed cell counts by add-one historical base counts. O diagnoses whether gold is eligible. Select only minimum-loss candidates. Average equal best choices analytically. The endpoint is expected equivalence on all finite binary strings by product traversal. A selected table occupies 11 bytes.

U and H require historical counts derived from labels and noisy membership answers on new calibration tasks. They require no new exact calibration structures. L needs two correct parity attributes per task and can skip calibration acquisition when those are available directly. Ordinary evaluation acquisition is common to all policies. No external teacher or large model executes at runtime.

### Reproduction on Linux x86 with POPCNT

```sh
set -e
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
g++ -std=c++17 -O3 -Wall -Wextra -mpopcnt -shared -fPIC "$d/r185.cpp" "$d/r186.cpp" -o "$p/search.so"
python "$d/r188.py" "$p/run" "$p/search.so" --r204
python "$d/r204.py" "$p/run"
python scripts/check_r188.py "$p/run"
python scripts/r204_analysis.py "$p/run"
```

Xeon Platinum 8573C, uncontrolled clock, Python 3.12.14, NumPy 2.3.5, GCC 14.2. Single CPU thread, one task per construction, except for three-worker replay. Signed 64-bit bank weights, exact rational soft counts and independent float64 replay. Construction peak 287144 KiB excludes separate selection and audit. Initial data 287 ms and common catalogue setup 3.441 s. No energy or deployment benchmark. The shared runner also builds a probe imitation baseline which does not enter selection or evaluation. H1/H2/H3 not tested.

## H06 UNCERTAIN

|Ranking|Expected exact /768|Rate %|
|---|---:|---:|
|F frozen|651.09|84.78|
|R uniform|658.30|85.72|
|D stable|659|85.81|
|H first counts|667.57|86.92|
|U soft counts|667.57|86.92|
|L labeled|667.57|86.92|
|K known rule|667.57|86.92|
|O eligible|700|91.15|

Of 89 ties, U raised the probability of an exact choice over D on 29 tasks and reduced it on 13 (+1.12 pp overall). H and U selected identical index sets throughout. K differed from U on five sets despite the equal total. L, H and U all ranked cells 00, 10, 01, 11 in that order after normalization. Consequently the fixed-panel U minus L intervals collapse to zero. This does not establish general equivalence under the registered rule.

|Seed|U minus D pp [97.5%]|U minus L joint interval pp|Missing target /64|U / H cell TV|
|---|---|---|---:|---|
|20401|0.83 [−1.31,3.09]|[−0.78,1.42]|1|0.036 / 0.016|
|20402|1.11 [−0.59,2.93]|[−0.78,0.00]|2|0.029 / 0.031|
|20403|1.41 [−0.59,3.65]|[−1.17,0.00]|8|0.065 / 0.063|

Paired task bootstrap, 10000 draws per block. The primary U minus D intervals condition on calibration. Descriptive joint intervals also resample calibration positions with replacement, shared by U and L. The third lower endpoint crosses the −1 pp margin. TV is half the sum of absolute differences between estimated and actual empirical panel cell proportions. Of 192 panel tasks, the first candidate was wrong on 27 and 11 targets were absent from the bank. The block with eight missing targets had the largest TV. Three panels cannot identify a causal relationship.

**Cost.** The unlabeled route substituted 9216 noisy responses for 192 exact calibration labels. Panel acquisition took 2.225 s, plus 0.230 s for bank assembly. Joint H and U estimation took 16.8 ms and U selection on evaluation tasks took 7.2 ms. Evaluation acquisition took 8.973 s plus 0.920 s for banks. The separate unused probe imitation consumed 0.694 s across both splits. Costs exclude real label and query prices. If only first estimates are needed, H can bypass panel bank assembly. When no responses are already available, the extra acquisition cost matters.

Replay verified the full proposal sequence, split, answers, exhaustive shortlist hashes, bank weights, and exact product equivalence. Repeating selection using just keys, banks and error vectors plus archived R202 counts reproduced all choices. Independent floating-point weight reconstruction agreed with rational estimation. No evidence here justifies preferring U over H. Next test H on partially observed calibration tasks and compare the value of spending the same extra queries directly on unresolved evaluation cases. Preserve the distinction between paid observations and already available logs.
