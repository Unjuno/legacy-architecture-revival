# R220 · A 256-byte table speeds up selection, not the full planner

[Registration 17fb146](../../research/R220.md). **H09 FAIL** for a twofold improvement over the specialized rule. **H08 FAIL** for the 99% held-out optimal capacity requirement. Both conclusions concern question planning only. No deployed teacher comparison.

|Timing seed|Mask lookup / rule (ns)|Tables lookup / rule (µs)|Tables exhaustive / linear (µs)|Rule time divided by lookup, tables, 95% interval|
|---|---:|---:|---:|---:|
|22001|0.85 / 4.05|5.30 / 4.99|6.38 / 5.36|0.871–1.020|
|22002|0.86 / 3.88|4.96 / 5.07|5.94 / 5.32|0.939–1.050|
|22003|0.85 / 3.87|4.87 / 4.82|6.06 / 5.35|0.937–1.061|

Entries are medians of round-average time per plan in hot loops. The mask path uses all 96 separating systems. The table path starts at four candidate DFAs and emits three concrete word IDs, including reversal of child order when the root column was complemented. It replays 58 historical R219 inputs. These are different workloads, so subtracting timings does not measure encoding directly. All four methods share the same encoder. Only the mask benchmark showed a clear lookup advantage over the specialized rule. Prefer the rule when starting from tables. Next test early termination once a balanced cut and both child separators have been found, avoiding enumeration of all words where possible.

## Capacity and cost

Each of the seven nonconstant cuts has a three-bit ID. A seven-bit mask indexes 128 unsigned 16-bit entries, each holding root and two child IDs. Python enumeration took 9.22 ms. The compiled and online exhaustive plans matched on all 96 separating masks. The rule attained the same noiseless capacity throughout. The other masks are outside the task domain.

The ridge proposer learned three sets of seven slot scores from mask bits and a bias. Its allowed-output mask guarantees available questions. Holding out each of 16 permutation orbits in turn, 66/96 plans matched the chosen canonical optimum and 72/96 attained optimal capacity. The fitted coefficients occupy 1344 bytes. Fitting all masks took 21.6 µs after constructing labels and features, excluding the enumeration cost. That fit was used only for timing. The lookup has exhaustive knowledge of this finite space. Its success is not evidence of generalization. See [individual plans](outputs.json) and [R219](../r219/README.md) for the exact combinatorial limit.

## Reproduction

Single CPU thread, Xeon Platinum 8573C, uncontrolled clock, GCC 14.2 C++17, byte tables, integer cut codes, float64 ridge coefficients, Python 3.12.14 and NumPy 2.3.5. One warmup then 21 paired randomized rounds per seed, 128 passes over each batch of 96 or 58. Native timing includes output stores but excludes Python dispatch, prior shortlist construction, label collection and DFA inference. Intervals resample rounds, not new hardware or tasks. See [ranges](summary.json), [raw rounds](times.jsonl) and [shared peak](meta.json).

Independent replay checked source digests, permutation grouping, legality, capacity, concrete word mapping and branch polarity. From root with prior results:

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
python scripts/r220_inputs.py "$p/run"
g++ -std=c++17 -O3 -Wall -Wextra -mpopcnt -shared -fPIC "$d/r220.cpp" -o "$p/planner.so"
python "$d/r220.py" "$p/run" "$p/planner.so"
python scripts/check_r220.py "$p/run"
```
