# R187 · A five-state table beat the fitted recurrence, transfer failed

[Preregistration 084c214](../../research/R187.md). **H3 PASS against this lightweight recurrent control. H2 FAIL because the reference was too weak.** H1 NOT_RUN. On 384 fresh synthetic tasks, classical search D had higher sampled accuracy than S on 233 tasks, lower on six and tied on 145. The ratio of overall mean times was 3.54× in D's favor. D uses the known five-state grammar and receives no weights from S. This result cannot establish transfer from a strong teacher.

|Arm|Accuracy on 24576 words|All-input exact /384|Mean µs per 64|Million words/s|Bytes/model|Median peak KiB per 128 models|
|---|---:|---:|---:|---:|---:|---:|
|A first fit|81.86%|unassessed|45.75|1.40|220|644|
|S best of four fits|88.33%|unassessed|46.00|1.39|220|644|
|H compile S|86.18%|153|13.25|4.83|11|616|
|D classical search|99.58%|370|12.99|4.93|11|616|

D was perfect on the 64 test words for 372 tasks, two more than product equivalence certified. H was perfect on 171 but equivalent on 153. Exact equivalence refers to all finite binary words. Sample accuracy uses fresh length-69 strings. No equivalence conclusion for continuous recurrences.

## Separate decisions

|Seed|D % [98.33%]|D minus S pp [98.33%]|D/S time [98.33%]|
|---|---|---|---|
|18701|99.55 [98.93,99.98]|9.86 [7.27,12.51]|0.279 [0.216,0.358]|
|18702|99.67 [99.01,100]|12.68 [9.55,15.94]|0.287 [0.226,0.357]|
|18703|99.52 [98.90,99.96]|11.21 [8.09,14.61]|0.281 [0.220,0.358]|

All D accuracy lower bounds exceed 95%, all D minus S lower bounds exceed −1 pp and all time ratio uppers are below 0.5. Payload and process peak gates held in every block. S is a learned probabilistic finite-state recurrence with two row-stochastic matrices and a sigmoid readout. It is one small neural control, not a general benchmark of sequence models.

|Seed|S % [98.33%]|H minus S pp [98.33%]|H/S time [98.33%]|
|---|---|---|---|
|18701|89.69 [87.13,92.19]|−2.33 [−3.81,−0.93]|0.261 [0.209,0.324]|
|18702|86.99 [83.78,90.14]|−1.62 [−3.03,−0.20]|0.237 [0.191,0.292]|
|18703|88.32 [84.95,91.36]|−2.50 [−4.10,−1.06]|0.368 [0.282,0.468]|

No S upper bound reached 95%. H lost 2.15 points overall. Only block three rules out the one-point tolerance by itself. H2 fails the teacher quality gate regardless. Intervals use 10000 paired task resamples per 128-task block, central 98⅓% intervals for three statistical gates per hypothesis. The intervals condition on policy, seeds, fixed hardware session and grammar. Medians of three process peaks are descriptive. There is no simultaneous guarantee across hypotheses.

## Scope and costs

All target topologies exclude R176, R178–180, R183 and the R181 training set, with no repeats. R186 Z/L construction obtains 40 initial and 16 adaptive labels for words of length at most eight with independent 5% flips. All fits receive the same transcript. D already exists after acquisition, giving classical search a substantial advantage in this setting. The search is also the source of questions for the recurrent models. This design controls information but does not measure independent acquisition strategies.

Task generation including initial labels took 86 ms for all tasks. Shared catalogue, grouping and panel setup took 3.714 s with a combined training-run peak of 281824 KiB. Mean acquisition after the first 40 labels was 9.43 ms/task including D construction. Four restarts of 240 Adam updates each plus MSE selection cost 12.65, 13.40 and 13.21 s per 128-task block, batched float64, seeds equal to block plus 1000 times restart index starting at zero. H row argmax and bit threshold conversion took 56–88 µs per task across block means. These costs matter when tasks change frequently. Deployment needs no catalogue, model calls or attention beyond the selected local executor.

Intel Xeon Platinum 8573C, uncontrolled clock, one benchmark thread, GCC 14.2, CPython 3.12.14, NumPy 2.3.5, scikit-learn 1.8.0 for repository imports. C kernels validate ASCII and produce 64 labels, including table validation for H/D. A/S use float32 four-lane vector operations plus one scalar, H/D use uint8 indexing. Four rotated orders per task, 16 calls per timed group including ctypes. Mean time ratios include raw input processing through labels with resident models. No disk load, training or logging inside timing. A fresh Linux executable loaded 128 models at a time and streamed the same input, three launches per arm per block. Peak VmHWM includes runtime overhead. No energy measurement. Different batch sizes, vectorization, real data and unknown grammars remain untested.

## Independent verification and replay

The audit reconstructed the entire R183-style exhaustive ranking for every task and checked ordered digests, queries, noise and labels. It checked finite-difference gradients (maximum absolute error below 7e-12 in four and five states), recovered observation MSE from saved float32 weights to 1e-6, checked selection and compilation and reproduced all 98304 predictions. A separate export replay matched all labels from 12 binary banks. The generalized R173 fitter also reproduced original default weights and loss on a five-row 240-update smoke test.

tasks.jsonl and acquired.jsonl hold the initial and adaptive observations. NPZs contain four weight sets, MSE, selected indices and fit times. Numbered JSONL files contain hard tables, outputs and group times in ns. Peak files use KiB. scores.jsonl pairs task accuracy with ns per batch. audit.json gate columns are absolute quality, relative quality, time, peak and payload, encoded 1 pass, 0 uncertain, −1 fail. models/ stores each block in task order. D/H use ten state-major destinations then a mask, all bytes. A/S use 50 little-endian float32 entries in symbol, source, destination order followed by five readout values.

Run on Linux x86 with POPCNT from repository root and prior results. Audit uses three forked processes after benchmarking.

```sh
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
g++ -std=c++17 -O3 -Wall -Wextra -mpopcnt -shared -fPIC "$d/r185.cpp" "$d/r186.cpp" -o "$p/search.so"
cc -Wall -Wextra -O3 -ffp-contract=off -shared -fPIC "$d/r187.c" "$d/dfa5.c" -o "$p/bench.so"
cc -Wall -Wextra -O3 -ffp-contract=off -DMEASURE "$d/r187.c" "$d/dfa5.c" -o "$p/peak"
python "$d/r187_fit.py" "$p/run" "$p/search.so"
python "$d/r187_deploy.py" "$p/run" "$p/bench.so" "$p/peak"
python scripts/check_r187.py "$p/run" > "$p/run/replay.json"
python scripts/r187_analysis.py "$p/run" > "$p/run/audit.json"
python scripts/r187_export.py "$p/run" "$p/peak" "$p/run/models"
```

Next test a stronger teacher that aggregates candidate predictions using the observed noise likelihood. Compare its compiled table against D and a single-candidate control. Require a quality advantage from aggregation before attributing value to the teacher.
