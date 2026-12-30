# R203 · Recalibration under reversed structural prevalence

[Protocol](../../research/R203.md) 8229001. This time draw a new biased population directly instead of weighting the [R202](../r202/README.md) evaluation set. Each proposed canonical five-state topology is consumed at most once. The four cells (self-loop parity, accepting-state parity) receive acceptance probabilities 1, 1/3, 1/3 and 1/9 in binary order. Proposal counts were 748, 703 and 698. The first 64 accepted structures in each block supply calibration labels. The next 256 supply independent evaluation queries on disjoint topologies. Sampling without replacement induces dependence within this synthetic population.

D takes the first minimum-error table. R chooses uniformly within the retained minimum set. F uses frozen R202 ratios. L uses add-one smoothed calibration cell frequency divided by add-one historical base frequency. L8 and L16 use prefixes of the L64 panel. K knows the reversed acceptance rule. O knows the target identity and measures eligibility. All rankings other than D and O average uniform tie choices analytically. The updated policies need the two parity attributes of each calibration label. The simulation supplies whole correct structures. This additional information is charged in label counts. The other controls need no new labels.

## Reproduction on Linux x86 with POPCNT

```sh
set -e
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
g++ -std=c++17 -O3 -Wall -Wextra -mpopcnt -shared -fPIC "$d/r185.cpp" "$d/r186.cpp" -o "$p/search.so"
cc -DR199 -Wall -Wextra -O3 -shared -fPIC "$d/r188.c" "$d/dfa5.c" -o "$p/bench.so"
cc -DR199 -Wall -Wextra -O3 -DMEASURE "$d/r188.c" "$d/dfa5.c" -o "$p/peak"
python "$d/r188.py" "$p/run" "$p/search.so" --r203
python "$d/r188_deploy.py" "$p/run" "$p/bench.so" "$p/peak"
python "$d/r203.py" "$p/run"
python scripts/check_r188.py "$p/run"
python scripts/r203_analysis.py "$p/run"
```

Xeon Platinum 8573C, uncontrolled clock, GCC 14.2, Python 3.12.14, NumPy 2.3.5. Single thread except three-worker audit. Float64 ratios, uint8 tables, int64 control votes. Control replay uses five rotated groups of 16 calls, 64 ASCII words per batch. No deployed latency claim for calibration. Construction peak 286056 KiB excludes separate selector and audit. H1/H2/H3 not evaluated.

The three calibration panels had counts (32,13,14,5), (31,18,12,3), (36,11,13,4). Generating the panels took 19.25 ms including proposal logging within 238 ms total synthetic preparation. Fitting three 64-label ratios took 0.190 ms in total from loaded panels. Catalogue setup took 3.221 s. Acquisition across evaluation tasks took 7.974 s, bank construction 0.985 s and optional probe imitation 0.549 s. These are descriptive CPU-host wall times. Historical base estimation, real annotation prices and maintenance are not included.

## H06 UNCERTAIN

|Policy|New labels per block|Expected exact /768|Rate %|
|---|---:|---:|---:|
|F frozen|0|641.72|83.56|
|R uniform|0|650.66|84.72|
|D first|0|652|84.90|
|L8|8|662.73|86.29|
|L16|16|662.73|86.29|
|L64 primary|64|661.73|86.16|
|K known shift|0|662.23|86.23|
|O diagnostic|gold at evaluation|692|90.10|

Only 94 tasks had ties. L64 gained 2.61 pp over F and 1.44 pp over R, improving expected correctness on 34 tasks and worsening it on eight versus F. The frozen rule underperformed even uniform choice. K needs the shifted rule supplied but no panel. Its result was within half an expected recovery of L64. The smaller panels are descriptive and highly correlated. These three points do not establish that eight examples suffice.

|Block|L64 minus F pp [97.5%]|L64 minus R pp [97.5%]|
|---|---|---|
|20301|3.07 [0.62,5.83]|1.91 [0.42,3.65]|
|20302|2.16 [−0.45,5.14]|0.91 [−0.52,2.53]|
|20303|2.59 [0.18,5.25]|1.51 [0.20,3.03]|

Paired bootstrap, 10000 draws per block. No lower bound cleared one point over F. Block two also failed to establish a positive benefit over R. Independently resampling the calibration panel with block seed plus 900000000 leaves the same gate pattern (joint in audit.json). These intervals condition on the base counts and artificial reversal. L64 selection took 1.90 ms across 768 loaded banks. The 192 new labels bought about 20 additional expected recoveries over F here. Label cost can dominate even if computation is cheap. Without an established shift rule or cheap labels, retain D as a low-cost option.

Replay verified proposal order and rejection decisions, disjoint panels, shortlists, control outputs, rational ratio ordering and product equivalence. Running selection with only panel files and acquired banks in the evaluation folder reproduced every index set. The next test should estimate prevalence using unlabeled candidate sets and compare to both L64 and D under matched queries. Measure the effect of missing targets and correlated candidate errors before claiming that labels can be removed.
