# R201 · Learn the identity of the exact language

[Protocol](../../research/R201.md) 67a34c8. The [R200](../r200/README.md) native pipeline supplies the same 48 observations, shortlist, retained bank, direct winner D and probe imitation C. E is a supervised selector over tied minimum-loss tables. It emits one existing 11-byte table and requires no model at runtime. R is expected accuracy under uniform selection within that set. O uses gold to diagnose availability and cannot be deployed.

### Training and limits

Of 2688 historical tasks from R196/197/198/200, 365 had ties and 232 also had an exact winner available. Only those 232 contributed to the conditional log-likelihood. The candidate features and regularization are fixed in the protocol. Training uses canonical minimal tables, so matching the gold bytes identifies the exact language. The evaluator independently checks language equivalence by product traversal. Features at test time use the retained candidates, observed errors, ordering and disagreement with the teacher on compilation probes. No held-out query labels enter selection.

For any candidate with e errors in 48 answers, the independent-flip likelihood is 0.05^e times 0.95^(48−e). The deterministic adaptive policy selects each question using only past observations, so it introduces no candidate-dependent factor given the transcript. If eligible candidates have equal prior probabilities, tied errors give identical posterior odds. Additional functions of the same observations cannot improve expected exact recovery over uniform selection under those assumptions. This statement concerns an expected score, not the observed finite sample. Excluded topologies and the training distribution may alter priors. Probe accuracy has a different objective.

### Replay from root on Linux x86 with POPCNT

```sh
set -e
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
g++ -std=c++17 -O3 -Wall -Wextra -mpopcnt -shared -fPIC "$d/r185.cpp" "$d/r186.cpp" -o "$p/search.so"
cc -DR199 -Wall -Wextra -O3 -shared -fPIC "$d/r188.c" "$d/dfa5.c" -o "$p/bench.so"
cc -DR199 -Wall -Wextra -O3 -DMEASURE "$d/r188.c" "$d/dfa5.c" -o "$p/peak"
python "$d/r188.py" "$p/run" "$p/search.so" --r201
python "$d/r188_deploy.py" "$p/run" "$p/bench.so" "$p/peak"
python "$d/r201.py" "$p/run"
python scripts/check_r188.py "$p/run"
python scripts/r201_analysis.py "$p/run"
```

Xeon Platinum 8573C, uncontrolled clocks, GCC 14.2, Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0. Single thread except independent three-worker replay. Float64 logit fit, uint8 tables, signed int64 teacher votes. Baseline deployment logs retain R200's five rotations of 16 calls and 64-word batches solely to replay controls. No E latency or deployment decision. Construction peak 285636 KiB excludes separate fitting. H1/H2/H3 not tested.

## H06 UNCERTAIN

|Method|Exact /768|Correct words /49152|
|---|---:|---:|
|D direct|640|48094|
|C probe imitation|645|48267|
|E supervised|646|48252|
|R uniform tie expectation|645.92|unmeasured|
|O gold availability|685|diagnostic only|

E changed 78 of 96 ties, repaired 16 exact languages and broke ten. Its +0.781 pp over D was below the one-point target. Uniform selection already expected 645.92, just 0.08 languages below E. There is little evidence for buying the learned selector. In 83 tasks the target was absent from the eligible minimum set. Even a perfect tie rule cannot fix those without changing evidence or eligibility. Among the remaining 685, E missed 39. Sampled word accuracy favors C by 15 words over E.

|Seed|E minus D pp|Paired 95% interval pp|
|---|---:|---:|
|20101|1.172|−1.172 to 3.525|
|20102|−0.391|−2.734 to 1.953|
|20103|1.563|0 to 3.516|

10000 task bootstrap draws per block, conditional on one frozen fit. Each interval contains the target. No statistical superiority comparison to R was registered.

D acquisition took 7.968 s across tasks. E also used bank construction (0.971 s), probe compilation (0.542 s) and selection (0.088 s). These measured stages exclude shared setup (3.446 s), synthetic preparation (0.179 s), serialization and audit. Reused historical construction stages totaled 37.57 s across earlier sessions. Current preparation took 0.775 s and optimization 1.958 s once, or about 3.56 ms/task if spread over these 768 tasks without charging historical acquisition. Training overlapped a separate replay and timings are descriptive. The six float64 coefficients are offline only.

The independent audit verified shortlist digests, acquired traces, teacher banks and probe mismatches. Selector verification reconstructed the first-40 error count by subtraction and checked each tied candidate by product equivalence. Repeating the fit reproduced every coefficient, score and selection. Next distinguish information shortage from model capacity by comparing a known nonuniform structural prior, a learned prior and uniform tie resolution on fresh tasks, including prior shift. Retain the uniform generator as a negative control.
