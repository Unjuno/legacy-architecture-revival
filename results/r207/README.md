# R207 · Full candidate coverage still leaves 23 errors

[Protocol be3611e](../../research/R207.md). H06 **UNCERTAIN**. Fresh synthetic standard five-state tasks with 5% independent answer noise. The 13 missing targets here are distinct from the 13 in shifted R206. All returned after full refresh. Two won (20701101 and 20703028). The other eleven contributed zero correct outputs.

|Seed (128 each)|Frozen stable|Frozen catalogue|Fresh catalogue|Stable with strict updates|Fresh minus frozen catalogue, paired 95% pp|
|---|---:|---:|---:|---:|---|
|20701|121|120|121|122|0 to 2.34|
|20702|120|119|119|120|0 to 0|
|20703|120|120|121|121|0 to 2.34|

The controlled comparison gained 2/384 (0.52 pp). Switching from stable to catalogue ties on the frozen list lost two correct decisions, cancelling the gain in a naive comparison. With zero or one switch per block, the bootstrap has poor resolution and the middle interval is degenerate.

Post hoc [miss audit](misses.jsonl) independently evaluates each word by dropping the leading one of the binary word index plus one. Eight targets tied the fresh minimum. Eleven incurred one more mismatch and four incurred two more. Among the eleven unsuccessful readmissions these counts were one, seven and three. At fixed observations and minimum mismatch, even ideal tie breaking must miss at least 15/384 here. This empirical ceiling does not bind a different objective or probe policy.

## Cost and verification

An omitted candidate's final mismatch count cannot fall below the 40-answer shortlist cutoff because each new observation adds zero or one. When the frozen winner is at or below that cutoff, strict updates can skip refresh. This certified 372/384 skips and retained both improvements. It does not preserve catalogue tie changes. Prefer stable selection and test allocating probes against newly admitted challengers before paying for unconditional rescans.

Single sequential construction pass, batch one, byte tables, 64-bit bitsets, GCC 14.2 on Xeon Platinum 8573C, uncontrolled clock. Frozen construction summed to 3.586 s. Full refresh added 6.098 s. Summing only the twelve necessary scans projects 0.183 s extra before gate overhead. The latter is a replay estimate. See [stage times](summary.json) for medians and ranges, [metadata](meta.json) for preparation and shared peak. No deployment speed, generator or H1–3 test here.

Independent three-process NumPy enumeration verified both shortlist digests, probe choices, winners, cutoff implication and language equivalence. Summary replay matched byte for byte. Run from repository root with historical results, Python 3.12.14 and NumPy 2.3.5:

```sh
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
g++ -std=c++17 -O3 -Wall -Wextra -mpopcnt -shared -fPIC "$d/r207.cpp" "$d/r186.cpp" -o "$p/search.so"
python "$d/r207.py" "$p/run" "$p/search.so"
python scripts/check_r190.py "$p/run"
python scripts/r207_analysis.py "$p/run"
```
