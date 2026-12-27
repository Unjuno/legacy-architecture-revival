# R188 · A high-scoring teacher usually reduces to one table

**H2 UNCERTAIN** under [registration 39bbd29](../../research/R188.md). The teacher cleared the absolute accuracy gate in every block. Its incremental benefit over the best single candidate was concentrated in two tasks. No block established a positive lower bound on that benefit or a twofold speedup over the optimized teacher. The registered FAIL criterion also requires the same gate to miss even at its favorable endpoint in every block. H1 and H3 NOT_RUN.

|Arm|Accuracy on 24576 words|Mean µs / 64|Bytes per model|Median peak KiB per 128 models|
|---|---:|---:|---:|---:|
|D first minimum mismatch|99.858%|12.09|11|616|
|T likelihood vote with majority shortcut|99.923%|16.02|306|656|
|U same vote without shortcut|99.923%|173.81|306|656|
|C single table matching T|99.927%|12.84|11|616|

C was 1.25× as fast as T in the ratio of overall means. Quoting 13.53× against U would reward redundant evaluation. D was the cheapest to build. It recovered 373/384 languages exactly versus 374 for C. Exact product equivalence was not evaluated for the ensemble. The teacher here is classical, with no pretrained neural knowledge.

|Seed|T % [98.75%]|T minus D pp [98.75%]|C minus T pp [98.75%]|C/T time [98.75%]|
|---|---|---|---|---|
|18801|99.939 [99.780,100]|0.122 [0,0.488]|0.012 [0,0.049]|0.821 [0.546,1.199]|
|18802|99.988 [99.951,100]|0.073 [0,0.293]|0 [0,0]|0.904 [0.626,1.307]|
|18803|99.841 [99.524,100]|0 [0,0]|0 [0,0]|0.687 [0.449,1.062]|

Paired task bootstrap within three 128-task blocks, 10000 draws seeded by block. Four statistical gates per block. Degenerate intervals reflect sparse changes and cannot establish a pass. The sample does not identify the effect precisely on ambiguous tasks.

## Why the vote rarely changes the decision

Use the [R187](../r187/README.md) acquisition on 384 fresh synthetic minimal five-state languages, excluding R187 and its prior exclusions. Rank the retained 1024 by mismatches on 56 observations, keeping initial rank on ties. Keep at most 16 and remove those more than 12 mismatches behind first place. For independent 5% label flips the likelihood ratio for one fewer error is 0.95 / 0.05 = 19. Each candidate receives the integer weight 19 raised to its error advantage over the worst retained candidate. This is a truncated likelihood rule, with equal prior weight inside the list. Tie votes follow D.

For a unique winner of weight w, the other 15 candidates together have weight at most 15w/19, strictly below w. T therefore equals D **on every input** for those tasks. No teacher probes are needed to establish that fact. This occurred in 377 tasks. The seven remaining tasks had 2, 2, 2, 2, 6, 7 or 16 tied leaders. T and D disagreed on only 18 test words, all from two tasks. C chooses the earliest candidate with the fewest disagreements with T on 256 unlabeled probes. Both probes and tests use independent length-70 draws, with no overlap within tasks.

|Task|D errors /64|T errors|C errors|C equivalent to truth|
|---|---:|---:|---:|---|
|18801119|11|1|0|yes|
|18802067|6|0|0|no|

These are the only tasks where C changed D. The second illustrates the gap between sample accuracy and language equivalence. For this grammar and noise level, use D directly on a unique lead. Test a tie-only policy against extra discriminating observations on new ambiguous cases before adopting the ensemble. Estimate the frequency of ties on an unfiltered sample separately.

## Costs, failure record and verification

Synthetic preparation including initial responses took 82 ms. Shared catalogue, grouping and panel setup took 3.319 s. Mean per-task acquisition through D took 11.46 ms. Teacher ranking and packing added 2.26 ms. C added 5.85 ms including probe generation, unconditional vectorized candidate evaluation and selection even for dominant cases. The latter is avoidable offline work. No quality-qualified break-even. The combined construction process peaked at 281852 KiB. The fixed teacher bank includes padding even when dispatch only uses D. Compacting such banks could reduce the memory advantage.

The [invalid first run](../r188_invalid/README.md) at a8390d7 wrapped negative unsigned votes during offline compilation. It was excluded before scoring. The correction uses signed int64 and checks the majority invariant. Seeds, initial tasks, ordered shortlist digests, adaptive traces, winners and packed teacher banks matched the first run. The audit separately rescored all candidates, reconstructed weights, compared positive weight to half the total, verified probe/test separation and reproduced all 98304 native labels. The largest possible sum, 16 times 19 to the power 12, fits signed 64-bit arithmetic.

Xeon Platinum 8573C, uncontrolled clock, single-thread benchmark, GCC 14.2, CPython 3.12.14, NumPy 2.3.5 and scikit-learn 1.8.0. Four rotations of 16 native calls per arm per task, ASCII input through 64 labels including ctypes, resident models. Three fresh Linux processes per block and arm with 128 models loaded, streaming the same inputs, median VmHWM. All process outputs matched. No energy measurement. No deployment speed claim beyond these implementations.

tasks.jsonl and acquired.jsonl include gold, noise, queries, ranking, packed bank hex, disagreements, tables and stage times. Bank format is count and majority flag followed by sixteen 19-byte slots (11-byte table and little-endian signed 64-bit weight), zero padded. Inputs are validated offline. Numbered JSONL and peak files contain predictions, group times in ns and process KiB. scores.jsonl gives task accuracy and ns per batch. audit.json checks are teacher accuracy, gain, transfer, time, peak and payload, with 1 pass, 0 uncertain and −1 fail.

## Reproduce from repository root

Use prior results and Linux x86 with POPCNT. Only the independent checker forks three workers.

```sh
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
g++ -std=c++17 -O3 -Wall -Wextra -mpopcnt -shared -fPIC "$d/r185.cpp" "$d/r186.cpp" -o "$p/search.so"
cc -Wall -Wextra -O3 -shared -fPIC "$d/r188.c" "$d/dfa5.c" -o "$p/bench.so"
cc -Wall -Wextra -O3 -DMEASURE "$d/r188.c" "$d/dfa5.c" -o "$p/peak"
python "$d/r188.py" "$p/run" "$p/search.so"
python "$d/r188_deploy.py" "$p/run" "$p/bench.so" "$p/peak"
python scripts/check_r188.py "$p/run"
python scripts/r188_analysis.py "$p/run" > "$p/run/audit.json"
```
