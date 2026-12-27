# R180 · Refresh improved coverage but lost the final comparison

**UNCERTAIN** on the two-point H06 improvement over one wide scan. On 384 fresh tasks, refresh (R) retained six more correct candidates than wide search (W) but recovered one fewer language and cost 38.92 ms more per build. Prefer W for the best observed quality or B for cheaper construction here. No H2/H3 claim.

|Block|Base B exact|Wide W exact|Refresh R exact|R minus W pp [95%]|R wins / losses / ties|
|---|---:|---:|---:|---|---|
|18001|119|121|121|0.00 [−2.34,2.34]|1 / 1 / 126|
|18002|123|123|123|0.00 [−2.34,2.34]|1 / 1 / 126|
|18003|122|124|123|−0.78 [−2.34,0.00]|0 / 1 / 127|

Paired task bootstrap, 10000 draws per block. Only five outcomes changed overall. Two upper bounds exceed the two-point threshold and none of the lower bounds reach it. These discrete intervals do not establish equivalence.

|Arm|Included|Exact /384|Exact %|Uniform length-68 %|Excluded / tied loss / strictly worse fit of truth|
|---|---:|---:|---:|---:|---|
|B|367|364|94.79|99.39|17 / 2 / 1|
|W|375|368|95.83|99.64|9 / 2 / 5|
|R|381|367|95.57|99.58|3 / 6 / 8|

Relative to B, R brought back 14 excluded targets and selected five of them. Among already included targets it fixed one failure and broke three successes. Post hoc mismatch checks use each arm's actual transcript. Eight of R's 14 ranking errors cannot be corrected by changing tie order alone. A next test should compare a learned proposal with these classical baselines on identical first observations and account for the training and verification needed to skip a full scan.

Replay verified topology separation, noise, every retained score, B's prefix relationship to W, adaptive queries, winners, serialized tables and product equivalence. Independent full ranking checks cover W and R on the first task of each block. Remaining shortlist boundaries rely on the shared C++ decoder.

## Design and costs

[Plan 13364fa](../../research/R180.md). Seeds 18001–3 with 128 fresh synthetic minimal binary languages each. Exclude all five-state transition topologies from R176, R178 and R179 and repeats within this run. All methods know the state count and use the R152 panel plus 16 shared random probes, then 16 active calls with independent 5% flips shared by call index. Queries separate the current best two while balancing the top 16. Minimum discrepancy decides, with latest shortlist rank breaking ties.

B freezes 256 after 40 responses. W freezes 1024 on the same transcript. R repeats B through call 48, then scans all 3705306 languages again and replaces its list with 256. R can change both membership and tie order. Each arm returns ten uint8 destinations in state-major a/b order and an accepting mask, starting at state zero.

|Arm|Wall s per 384 builds|Mean ms per build|Decoder and parsing s per batch|Median µs per deployed batch [range]|
|---|---:|---:|---|---|
|B|15.457|40.25|12.858|6.79 [6.04,119.37]|
|W|21.775|56.71|15.946|6.75 [5.97,153.49]|
|R|36.722|95.63|14.818 + 16.443|7.11 [6.01,142.76]|

One construction pass per arm in B/W/R order, including cold subprocess catalogue builds, pipes, parsing, active queries with simulated replies and conversion into memory. Shared task generation and first responses took 95 ms total. Excludes archival writes, validation and interpreter startup. R pays two cold starts. Child high-water mark across runs reached 180588 KiB, not whole-process peak. This comparison measures this implementation under uncontrolled scheduling. It does not establish intrinsic speed ratios. Energy, maintenance and monetary costs unmeasured.

Exploratory deployment test uses a standalone C kernel with zero generator calls. It validates each table and ASCII input and returns 64 labels on length-68 strings. Each task uses seed 180000000 plus zero-based index, randomized arm order and 32 repeated calls timed together including Python ctypes overhead. Ranges across tasks show substantial timing noise. All three use identical code. No speed gate. Invalid masks, destinations and symbols were rejected. Python replay checked all 73728 final labels. Language accuracy is evaluated separately.

## Reproduction

Xeon Platinum 8573C, frequency uncontrolled, single thread, GCC 14.2 with POPCNT for search, Python 3.12.14, NumPy 2.3.5, scikit-learn 1.8.0. Integer search and classification, float64 length-68 backward recursion. From repository root with prior results present, use a fresh directory.

```sh
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
g++ -Wall -Wextra -mpopcnt -O3 "$d/r180.cpp" -o "$p/search"
cc -Wall -Wextra -O3 -shared -fPIC "$d/dfa5.c" -o "$p/dfa5.so"
python "$d/r180.py" "$p/run" "$p/search"
python scripts/r180_deploy.py "$p/run" "$p/dfa5.so"
python scripts/check_r180.py "$p/run"
python scripts/r180_failures.py "$p/run"
```

tasks.jsonl records the initial trace, noise and gold. B/W/R.txt follow the R178 search format. R stores the second scan, with first rankings checked identical to B at runtime. Arm JSON files store final query stages and prefix.json holds R's first stage. Binary files concatenate the 384 tables per arm. meta.json holds batch times, deployment.jsonl stores nanoseconds per 32 calls. scores.jsonl gives last scan CPU ms, inclusion, equivalence, length-68 accuracy and adaptive ms. audit.json summarizes by block.
