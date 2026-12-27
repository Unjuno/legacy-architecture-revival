# R162 · Common questions — UNCERTAIN on H10

[Plan](../../research/R162.md), frozen 64eef30. Synthetic development, three disjoint blocks of 256 unseen minimal four-state binary languages, shared 4096 training languages. Every route receives the same 24 R152 questions with 5% independent flips. Only the 24 ordered bits vary. A uses R147 bit-sliced minimum mismatch. B and D directly emit eight transitions and four acceptance bits after one or eight training corruptions per language. C and E respectively use B and D to break minimum-mismatch ties by slot distance. A/C/E search a grammar containing the target. This is a strong prior. No task-specific fitting or repair for B/D. Execution uses only the fixed DFA interpreter.

|Seed|A|B|C|D|E|D minus B pp [paired 95%]|
|---|---|---|---|---|---|---|
|16201|126|1|124|4|119|1.17 [−2.12,4.34]|
|16202|120|0|116|2|111|0.78 [−1.63,3.14]|
|16203|107|1|103|2|107|0.39 [−2.40,3.13]|

All intervals span the registered two-point margin. D improves length-64 agreement from B's 66.05–67.18% to 67.38–68.73%. Canonical reachable minimal outputs rise from 564 to 597. Equivalence uses all strings. Invalid grammar outputs count in the denominator and were timed as executable total tables, with no fallback. These results cannot isolate the effect of question choice versus R147.

**Transfer.** The target was among minimum-loss candidates on 575 draws. Only 318 draws had a unique minimizer. Replacing A's ordering by E rescued 39, broke 55 and left 674 unchanged. Each block interval includes zero. Keep A. Oracle tie selection would still miss 193 targets. A candidate distribution over coherent tables is worth testing against this control before adding more independent output slots.

**Post hoc structural diagnostic.** [Distance histograms](distance.json) count minimum transition edits after all six start-preserving state permutations, ignoring mask costs. Because targets are minimal with four states, any equivalent four-state machine must be isomorphic. Exhausting all 16 masks independently confirmed zero distance iff mask repair can succeed. Only 9 of D's 768 tables qualify, versus 8 exact. Even with free mask choice and oracle repair of two transitions, at most 201 qualify (B 174, training slot mode 34). These limits concern these outputs and operations only. The model learned some topology information but local correction cannot close the gap to A.

## Time and replication

Median µs including simulated acquisition, encoding where applicable, selection, validation and execution of 64 strings of length 64 ranged across blocks as follows.

|A|B|C|D|E|
|---|---|---|---|---|
|420–425|339–342|569–581|313–321|557–580|

Direct generation misses quality parity, so these timings do not establish payback. Shared setup through R128 exclusions 3.566 s and archived R152 panel selection 0.301 s. Training data 0.153 s first corruption, 1.137 s all eight, labels 0.020 s. Fits 2.107–2.250 s each, 2560 Adam updates, batch 128. Whole runner peak RSS 165572 KiB includes both models. No arm-specific RAM or energy measurement. Xeon Platinum 8573C uncontrolled clock, single CPU thread, float32 MLP, integer DFA, batch one, one rotated measurement per task and route. Python 3.12.14, NumPy 2.3.5, sklearn 1.8.0, SciPy 1.17.0.

Dense audit passed 3840 routes with manual weight replay, independent tie checks, bounded exhaustive equivalence and backward agreement. Audit us rows are minimum, median and maximum over acquisition, decoding, execution and total columns. Contrasts list gains, losses, difference and limits. Historical inputs through R161 required.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
tmp=$(mktemp -d)
python experiments/faustus_minimal/dfa_reconstruction/r162.py "$tmp/run"
python scripts/check_r162.py "$tmp/run" > "$tmp/audit.json"
python scripts/r162_distance.py "$tmp/run" | diff results/r162/distance.json -
```
