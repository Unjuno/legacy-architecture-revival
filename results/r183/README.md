# R183 · Most prefixes rescued at edge seven were lost later

**UNCERTAIN** for the preregistered five-point H06 gain. Widening only edge seven (S) recovered 312/384 languages against 302/384 for B. There were 13 gains, three reversals and 368 unchanged outcomes. No block established the required gain. Two upper bounds still exceeded five points.

|Block|B exact|S exact|S minus B pp [95%]|Gains / reversals|
|---|---:|---:|---|---|
|18301|101|104|2.34 [−0.78,6.25]|4 / 1|
|18302|101|102|0.78 [−1.56,3.91]|2 / 1|
|18303|100|106|4.69 [0.78,9.38]|7 / 1|

Each block has 128 tasks. Percentile intervals use 10000 paired task draws conditional on seeds, policy and training. Few reversals make them discrete. Other contrasts are descriptive.

|Arm and widened edges|Mean prefix expansions|Target included|Exact /384|Length-68 accuracy %|Median build ms [range]|
|---|---:|---:|---:|---:|---|
|B none|5323|306|302|97.71|45.54 [30.77,202.86]|
|S seven|7075|315|312|98.28|47.81 [31.32,144.99]|
|E eight|7500|312|308|98.03|48.92 [31.44,208.52]|
|J seven and eight|9635|328|325|98.52|50.08 [35.35,192.49]|
|G seven with learned priority|7134|306|301|97.43|46.90 [28.68,222.52]|
|W exhaustive|N/A|376|365|99.54|73.78 batch mean only|

## Tracking the same 52 failures

B discarded the true prefix at edge seven in 52 tasks. S retained 40 of those at seven but lost 26 at eight and two at nine. Only 12 reached exact recovery. J retained the same 40 at seven, lost 13 at eight and seven at nine, recovering 20. The additional width displaced other candidates too. Overall J gained 26 and lost three versus B. Adding the frozen learned priority to S fixed ten cases and broke 21. There is no evidence here to pay for this network on top of S.

Use W when exact recovery is the priority. Even J lost 42 cases to W and gained two. A next test should prune only when the minimum unavoidable mismatch exceeds the current shortlist cutoff. Such pruning cannot discard a better completion. Compare the complete ordered output against W and count expanded nodes to see whether safe pruning saves work.

## How the intervention works

[Protocol d6fcbb6](../../research/R183.md). The sampler uses new reachable minimal binary five-state languages. All 384 transition topologies are distinct and absent from the R176 and R178–180 evaluation sets and R181 training. The 40 initial noisy observations include the 24 R152 panel queries and 16 other words. R178 selects 16 more questions from the final list. Noise flips are shared by index at 5%. Actual adaptive queries can differ. Each machine has ten state-major transitions and an accepting mask. The known state count and synthetic noise limit transfer.

[R182](../r182/README.md) scores each partial transition table using four units per unavoidable error plus one per unresolved path. After each edge the beam keeps up to 256 prefixes unless widened to 768 at the specified edge. G also adds R181 negative log transition penalties. All five beams evaluate 1280 completed topologies with 30 masks each. W scans 3705306 minimal languages using the R180 decoder. All routes pass 1024 candidates to the same active selector. Outputs are executable 11-byte tables requiring no generator at inference. No H2/H3 deployment test.

## Resources and replay

Intel Xeon Platinum 8573C, uncontrolled frequency, one thread per benchmark, GCC 14.2, Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0. Float32 model, integer search, float64 agreement. Shared task and initial response preparation took 91 ms. Beam arms timed once per task in randomized order including priority calculation, search, active queries with simulated replies and packing. G additionally loads one frozen fit per block (1.61–8.22 ms) and inherits [R181 training costs](../r181/README.md). W ran separately in a batch of 384 including decoder startup, pipes, parsing and active calls. Its 28.33 s includes 21.06 s for search and transfer. Peak RSS across beam arms 140372 KiB, W decoder child 156124 KiB. Measurement boundaries differ. Some beam timings overlapped a separate R182 regression check. No speed ranking, power measurement or lifecycle estimate.

The independent audit uses three Linux processes, one per block. It enumerates canonical prefix sets, checks resolution by the largest required edge on each path and scores the full catalogue by summing changes to all-reject loss per accepting state. Ordered shortlist digests, all 16 adaptive decisions and responses, selected tables and product equivalence are checked on each task. The shared replay code reproduced the archived R182 audit and scores byte for byte.

tasks.jsonl holds gold, initial trace and noise. runs.jsonl and wide.json hold the model, digest, query log and timings for each arm. scores.jsonl gives first discarded edge (zero for no prefix loss), inclusion, exact equivalence and mean agreement over all length-68 words. audit.json has paired block comparisons. summary.json gives descriptive transitions and times. Run from repository root with earlier results available.

```sh
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
g++ -Wall -Wextra -O3 -shared -fPIC "$d/r182.cpp" -o "$p/beam.so"
g++ -Wall -Wextra -mpopcnt -O3 "$d/r180.cpp" -o "$p/wide"
python "$d/r183.py" "$p/run" "$p/beam.so"
python "$d/r183_wide.py" "$p/run" "$p/wide"
python scripts/check_r183.py "$p/run" > "$p/run/audit.json"
python scripts/r183_analysis.py "$p/run" > "$p/run/summary.json"
```
