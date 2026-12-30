# R681–684 | A 17-question policy for a persistent wrong answer

For the fixed five-of-sixteen majority grammar, **17 binary queries are necessary and sufficient in the worst case** when a deterministic policy asks distinct questions modulo complementation and at most one complementary pair always returns inverted answers. The policy outputs a five-slot mask, executed by AND, population count and comparison. All results here concern synthetic active acquisition. There is no evidence here for natural-language extraction, unknown arity or an arbitrary source of systematic errors.

## From repeated questions to persistent faults

[R681 design](../../research/R681.md) · [fault IDs and outputs](run.json) · [independent replay](report.json)

The [R680](../r677/README.md) control tolerates one incorrect call. When the same input always lies, both repetitions agree on the wrong answer. Strict majority of five has opposite labels on complementary inputs. Asking both exposes a single faulty input by an equal reply. Replaying both possible orientations and testing a distinguishing triple resolves the ambiguity.

|Policy and error model|Faults encountered|Wrong masks when encountered|Max calls|
|---|---:|---:|---:|
|Repeat, one bad input|54,826|54,826|28|
|Complement replay, one bad input|109,652|0|29|
|Complement replay, one bad pair|54,826|54,826|28|

R681 PASS for the single-input hypothesis. Exposure counts depend on the policy. A fixed bad location off the clean path never affects execution. With uniformly random locations, the repeat control fails on only 0.0192% of all rule/input combinations, despite failing whenever exposed. The paired stress case motivates tracking both clean and possibly misled hypotheses.

## Compiling an adaptive tree

[R682 design](../../research/R682.md) · [32-call budget](../r682/report.json) · [R683 bound](../../research/R683.md) · [128 questions](../r683/128/report.json) · [512 questions](../r683/512/report.json)

The offline compiler tracks rules consistent with all answers and rules contradicted once. At each node it balances the remaining answer sequences across the two branches. All questions have eight active positions and omit the highest bit, so no complement can also appear. A question is removed along its branch. These restrictions enable exhaustive fault testing. For each of the 4,368 masks, first run clean. Then invert each clean-path question in turn and follow the resulting adaptive branches. Every other pair leaves the trace unchanged. Checks also enforce tree structure, reachability, terminal mask validity, pool membership, no repeats and independent five-slot labels.

- R682 PASS. With 32 calls budgeted and 128 available questions, all three trees needed at most 18.
- R683 PASS. With 17 budgeted, all six trees reached 17 worst case and recovered every mask. Clean paths used 14–15 queries for the 128-question bank. Its three trees saw 65,154, 65,151 and 65,163 actual fault paths. The larger bank provided no worst-case improvement.

The split score depends on remaining horizon, so lowering the budget recompiles the policy. For the lower bound, pad any shorter successful policy to 16 distinct questions, keeping its decision unchanged. For each mask, the clean transcript and one deviation at each of 16 positions give 17 distinct transcripts. Different masks must have disjoint transcripts. This requires 74,256 possibilities, exceeding 65,536 binary strings. The successful trees are constructive upper bounds. This proof is specific to the stated information channel.

## R684 — Amortized execution

[Protocol](../../research/R684.md) · [artifacts and traces](../r684/) · [audit](../r684/report.json)

The binary heap stores the question or terminal mask at each address. A response selects one of two child addresses. No generator or model runs during acquisition. All 13,104 timed acquisitions produced identical queries and outputs to the online bitset policy. Half used a fault on the first pair. The interpreter includes the local scalar oracle and final mask validation.

|Seed|Heap median µs|Online median µs|Ratio|Estimated first cheaper acquisition|
|---|---:|---:|---:|---:|
|68201|3.512|914.570|260.4×|1,086|
|68202|3.471|1,001.683|288.6×|1,057|
|68203|3.443|1,035.725|300.8×|1,015|

R684 PASS for median speed only. The heap costs 524,288 bytes versus 860–866 bytes of serialized questions for the online control, which constructs its bitsets at load. Peak RSS was higher too, 13,400–13,448 versus 11,008 KiB. Both include the common task list. These ratios compare dictionary-free heap traversal to repeated Python split optimization. They cannot establish a neural teacher speedup. Individual latencies have large outliers. Estimated crossover divides the excess of original R683 compilation, conversion and heap setup over online setup by median time saved per task, then takes the first strictly cheaper integer count. Compiler measurements exclude writing artifacts and offline verification. Revisions invalidate the estimate if they require rebuilding. Slow external answers would substantially dilute relative gains.

Use compiled acquisition for repeated tasks sharing this exact grammar, if the memory trade is acceptable. The next test should vary grammar width and measure the stored tree against the number of possible rules. The exact policy may scale poorly even as query counts stay low.

## Reproduction

Use the Python 3.12.14 standard library on Linux from the repository root. Intel Xeon Platinum 8573C, CPU 2, uncontrolled frequency, one thread, batch one, arbitrary precision bitsets. No downloads, private weights or services. Each timing arm uses a fresh process per seed. R684 reads the published R683/128 trees and their original compile times. Use separate paths when regenerating measurements.

```bash
D=$(mktemp -d)
mkdir "$D/682"
taskset -c 2 python -S scripts/r681.py "$D/run.json"
python -S scripts/check_r681.py "$D"
for s in 68201 68202 68203; do
  taskset -c 2 python -S scripts/r682.py "$s" "$D/682"
done
python -S scripts/check_r682.py "$D/682"
bash scripts/run_r683.sh "$D/683"
bash scripts/run_r684.sh "$D/684"
python -S scripts/check_r684.py "$D/684"
# Published archive checks
python -S scripts/check_r681.py results/r681
python -S scripts/check_r682.py results/r682
for w in 128 512; do python -S scripts/check_r682.py results/r683/$w "$w" 17; done
python -S scripts/check_r684.py results/r684
```
