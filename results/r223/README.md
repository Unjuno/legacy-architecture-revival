# R223 · Streaming removes the conversion peak

[Protocol 71858cc](../../research/R223.md). **H02 UNCERTAIN** for the joint cold-speed and memory target. Direct construction used less peak RSS in all nine comparisons with R185. Every block interval crossed 2×. This is a controlled replay of [R222](../r222/README.md), with no fresh accuracy, teacher or deployment claim.

|Method|Setup s|128 scans s|Cold job s [range]|Peak KiB [range]|
|---|---:|---:|---:|---:|
|B R185 catalogue|1.163|1.263|2.362 [2.216, 2.929]|176748 [176412, 176752]|
|T R222 conversion|1.809|0.554|2.331 [1.716, 2.991]|207644 [207460, 207700]|
|S stream original masks|1.178|0.602|1.786 [1.569, 1.980]|104944 [104772, 104956]|
|D stream parallel masks|0.569|0.583|1.150 [1.114, 1.479]|104948 [104756, 104952]|

Medians over nine isolated jobs per method. Cold is the median of job sums. Each job includes native construction, output allocation, native lookup, Python dispatch and serialization. Excludes process launch, imports, historical trace loading, digest verification and later inference. The D peak fell 40.6% versus B and 49.5% versus T. S reached almost the same memory level. Streaming accounts for the memory gain, while parallel mask construction primarily reduced setup. The AVX2 scan is shared by T, S and D.

|Replay block|B median / D median|Paired task bootstrap 95%|
|---|---:|---:|
|22201|2.121|1.986–2.244|
|22202|1.955|1.882–2.027|
|22203|2.037|1.950–2.128|

Intervals resample the same 128 task indices across all arms and repetitions 10000 times, conditional on the three observed setups per block. Setup and clock variability can be larger than these intervals imply. Prefer D for this fixed catalogue when AVX2 is available. Next compare direct construction with loading a reusable serialized index, charging validation and first-touch time.

## Mechanism and audit

Preallocate the final 84723248-byte layout for 160675 canonical topologies. Emit one topology at a time into R222's blocked columns. For each state pair, a 32-bit word marks the acceptance masks under which the two states differ. Initialize with the XOR of the states' membership bitsets. Each refinement ORs the previous word with the corresponding words for both successor pairs. Starting from two nonempty acceptance classes, at most three strict refinements reach five classes. A stable partition never splits later. Intersect all pair words and discard the two constant masks. This computes all minimality decisions together.

A separate [audit](audit.json) compared every transition, all 511 endpoints per topology and all valid masks for S and D against the original generator. All 4608 task builds matched independently verified ordered R222 digests. Six repeated-word comparisons and four invalid inputs passed the shared decoder regression. Reanalysis reproduced the summary byte for byte.

## Reproduction

Xeon Platinum 8573C, uncontrolled clock, GCC 14.2, Python 3.12.14, NumPy 2.3.5. Batch one, single thread, byte endpoints, signed byte AVX2 counts. [Execution order](sequence.jsonl), individual job files named by seed, repetition and arm (scan times in task order), and [summary](summary.json). Run from root with R222 results and a new output directory:

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
g++ -std=c++17 -O3 -Wall -Wextra -mavx2 -mpopcnt -shared -fPIC "$d/r223.cpp" -o "$p/search.so"
python "$d/r223.py" "$p/run" "$p/search.so"
python scripts/check_r223.py "$p/run" "$p/search.so"
python scripts/r223_analysis.py "$p/run"
python scripts/test_r222.py "$p/search.so"
```
