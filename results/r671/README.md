# R671–676 | Size-conditioned graphs and executable rule construction

## R671 — WebNLG development replay

[Design](../../research/R671.md) · [logits](run.json) · [audit](report.json) · [source, attribution and environment](../r660/README.md)

|Graph routing|Positive logits|Force predicted size|Force gold size|
|---|---:|---:|---:|
|Pooled|310|321|373|
|Predicted size|314|322|375|
|Posterior average|314|322|376|
|True size (diagnostic)|312|321|374|
|Shuffled strata, three seeds|307–311|321|373–374|

Each entry counts complete sets out of 535. The R667 pooled decisions and R660 multinomial counts replayed exactly. Predicted routing repaired eight and broke four vs pooled, +0.75 points [−0.53,+2.02], UNCERTAIN for a one-point gain. Nested count fitting and scoring took 0.46 s total, pooled feature construction 0.19 s and the additional graph strata 0.18 s excluding prior score acquisition. Correct routing alone gave little help. Forcing an ideal output size had a much larger effect. Neither operational graph exceeded the R660 prefix count of 322. Same development records and shared vocabulary, no independent confirmation.

## R672 — Known size still allows ambiguity

[Proof and design](../../research/R672.md) · [enumeration](../r672/report.json)

PASS for the constructed family. Equal-sized sets can have matching inclusion statistics through any fixed order yet disjoint supports. The proof uses a choice from each pair and a hidden parity bit. With a uniform query over legal choices, support classification is limited to 50% from these summaries alone versus 100% with the bit. Enumeration checked orders one through nine. This is an information restriction, not evidence of the same mechanism in WebNLG.

## R673–674 — Generate a voting mask or search for one?

[R673 protocol](../../research/R673.md) · [raw tasks](../r673/) · [audit](../r673/report.json) · [R674 protocol](../../research/R674.md) · [timing control](../r674/report.json)

A different synthetic family with informative singleton statistics tests a small learned discrete decoder. Each example chooses one member of each of ten pairs. A rule selects five relevant positions and accepts a strict majority. The task supplies the arity and 32 distinct labeled examples. A single learned logistic scorer shared across positions generates the top five slots. Assisted search additionally tests 15 swaps. Only a ten-bit mask goes to the fixed majority interpreter. The independent standard-library verifier executes all masks as integer truth tables with zero generator calls and no model imports. All 252 legal masks have distinct functions. Validation checked all selected masks. The training and evaluation arities differ. The 252 masks per seed are permutations within one family, not independent domains.

|Method|Correct rule in pool /1260|Selected correct /1260|Unseen accuracy|Build µs|
|---|---:|---:|---:|---:|
|Agreement alone|548|548|88.73%|25|
|Learned direct|554|554|88.84%|376|
|Random 16|76|76|78.04%|107|
|Agreement 16|1189|1170|98.51%|78|
|Learned 16|1191|1173|98.55%|443|
|Enumerate 252|1260|1235|99.62%|124|

Unseen accuracy covers the other 992 inputs of every task. Times are medians of five seed medians, excluding common sampling, offline training and verification. Generating training data took 12.6–34.8 ms per seed and fitting 4.1–6.7 ms. H08 FAIL at 80% direct recovery. H09 FAIL on quality and speed. Of 87 learned shortlist errors, 69 omitted the truth and 18 selected a different consistent solution. Even exhaustive selection can lose a tie with only 32 observations. A [smoke failure](../r673/smoke.txt) before evaluation exposed a ten-rule singleton bank. Its sample was capped before any five-slot evaluation.

R674 FAIL on both endpoints. Affine compilation with a conservative tie guard reproduced every learned shortlist but fell back on 968 of 1260 tasks. This implementation does not isolate the speed of an unguarded dot product. All 26 one-swap neighbors including the starting rule recovered 1173 sets versus 1235 exhaustive. No claim that every learned generator would lose.

## R675–676 — Amortize an exact classical index

[R675 protocol](../../research/R675.md) · [loop compiler](../r675/report.json) · [R676 protocol](../../research/R676.md) · [packed compiler](../r676/report.json)

For every possible input store the 252-bit set of accepting rules. Intersect it or its complement for each labeled observation, then select the first surviving rule. Noiseless observations guarantee the true rule survives. All survivors tie for maximum agreement. Ascending rule order therefore reproduces exhaustive selection including its errors. Both compilers return identical tables and every timed decision matched the reference. Contradictory observations are rejected. The index is estimated at 76,352 bytes by summing Python object sizes, excluding temporary arrays, interpreter and shared inputs. This is not peak RSS.

|Compiler|First cheaper task count|Speed ratio at 100 tasks|At 10,000|Registered result|
|---|---:|---:|---:|---|
|Python loop|195–234|0.46–0.54×|7.47–7.82×|FAIL|
|Packed NumPy|12–45|1.96–4.56×|8.08–8.38×|UNCERTAIN|

Ratios divide median enumeration time by median index lookup plus one build time divided by the number of tasks sharing the grammar. Crossover is the first integer reuse count where that denominator is smaller than enumeration. These are projections from measured intervals, not 10,000-task runs. Each seed times compilation once, so variation matters. R676 missed the twofold gate on one seed. The same index and mechanism had different amortization solely from implementation and host variation. The comparison concerns rule construction, not inference against a neural teacher. No peak memory, energy or maintenance estimates here.

For isolated small tasks prefer enumeration. For repeated noiseless tasks with a stable small grammar use the packed index. It scales exponentially with input width. Next vary width while measuring peak memory and cold compilation against a scan with the same precomputed truth table. A noisy task may have no surviving rules and needs a different objective.

## Reproduction

Single CPU 2, uncontrolled clock, batch one task, integer mask operations, NumPy and scikit-learn float64 learned scores. R674–676 time each task three times with randomized method order. Verification is outside the timed path. Environment and data acquisition as [R660](../r660/README.md), including the private cross-fit file. Use the pair cache from [R668](../r668/README.md). R672 onward needs no corpus or pretrained weights. Later replays read the archived R673 tasks. Keep fresh timing outputs separate.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir "$D/671"
taskset -c 2 python scripts/r671.py "$D/668/pairs.npz" "$D/private.npz" "$D/671/run.json"
python scripts/check_r671.py "$D/671"
python -S scripts/r672.py "$D/672.json"
for j in 673 674 675 676; do
  mkdir "$D/$j"
  taskset -c 2 python scripts/r$j.py "$D/$j"
  check=$j
  if [ "$j" = 676 ]; then check=675; fi
  python scripts/check_r$check.py "$D/$j"
done
# Compare archived measurements and decisions
python scripts/check_r671.py results/r671
python -S scripts/r672.py results/r672/report.json
python -S scripts/check_r673.py results/r673
python -S scripts/check_r674.py results/r674
python scripts/check_r675.py results/r675
python scripts/check_r675.py results/r676
```
