# Separating runtime effects and auditing collision outcomes

[R725 protocol](../../research/R725.md) · [timing report](report.json) · [R726 protocol](../../research/R726.md) · [graph report](../r726/report.json)

## R725 | Matched replay of R724

All five paths preserved the 30,000 archived integration choices and one firing decision per query from [R723](../r723/README.md). Each cell is mean episode time in µs including setup amortized over 150 episodes.

|Likelihood implementation|Separate calibration and query gathers|Joint gather|
|---|---:|---:|
|Dense counts and arithmetic|300.34|285.53|
|Packed codes and lookup|285.11|273.78|
|Packed codes decoded for arithmetic|Unmeasured|310.38|

**UNCERTAIN** for at least 5% improvement from packed lookup at both gather settings. Lookup/dense ratios were 0.949 (97.5% paired interval 0.934–0.967) and 0.959 (0.948–0.971). Fusion saved 4.93% with dense counts and 3.97% with lookup. Both changes contributed. Packing alters memory traffic and decoding incurs extra work. None of these comparisons isolates the exponential operation or establishes an architectural advantage over a teacher.

## R726 | A correct Boolean can hide the wrong evidence

Use the first query of each of 1500 archived R723 episodes. Hold its rule fixed and send new marker paths to a common concept through the existing [partial recognizer](../../experiments/faustus_minimal/marker_states.py). A marker follows one of five shortest accepted paths with unique intermediate nodes. The first 4, 12 and 32 paths of each draw form nested graphs. Swap only the program, then restore the integration rule. No neural or external calls occur downstream. Programs emit a single generic event label. This is a synthetic collision test, not historical semantic acceptance or a natural-language evaluation.

|Markers|Integration Boolean / exact pairs|Fused ridge|Directional ridge|Random key|Ideal|
|---|---:|---:|---:|---:|---:|
|4|1203 / 1152|1196 / 1147|1191 / 1141|897 / 833|1500 / 1500|
|12|1238 / 724|1226 / 711|1230 / 710|1071 / 159|1500 / 1500|
|32|1494 / 680|1495 / 665|1495 / 665|1494 / 99|1500 / 1500|

Each count is out of 1500. Boolean compares whether any event fired. Exact compares the unordered marker-ID pair set, including empty sets. The runner also checks path provenance, concept, labels and duplicates against direct pairing. The checker reconstructs cardinalities from shape multiplicities. In the report, axes are marker count, method in table order, then Boolean and exact. Flip arrays count gains, losses and unchanged correctness versus integration.

**PASS for the diagnostic.** Of 820 incorrect integration rules, Boolean agreement concealed 51 pair-set failures at four markers and 814 at 32. The paired increase was 93.05 points (95% interval 91.33–94.67). Distinct rules have disjoint evidence pairs here. At low occupancy both sets can be empty. At high occupancy both usually fire yet return different pairs. Even the random control reached 99.6% Boolean agreement at 32 markers while only 6.6% matched the evidence. Use exact provenance as a primary endpoint for subsequent collision studies. Test whether the effect persists when paths spread across multiple concepts. No acquisition retraining, graph timing or general semantic claim.

## Reproduction

R725 generation 4cc2e88b, R726 a4cb1733. Both consume R723 archives. CPython 3.12.14, NumPy 2.3.5, scikit-learn 1.8.0, AMD EPYC 9V74 CPU 2, uncontrolled clock, single thread. R725 uint8 counts, uint16 codes and binary64. Five balanced rotations, median per episode from observed bags to compilation and execution. Excludes simulation, archive loading and verification. R726 uses integer IDs, seeds 72601–5, stored shape streams, selected keys and per-arm outcomes. Its checker resamples whole episodes within the original fit and distribution cells.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
mkdir "$D/725" "$D/726"
taskset -c 2 python scripts/r725.py "$D/725"
python scripts/check_r725.py "$D/725"
taskset -c 2 python scripts/r726.py "$D/726"
python scripts/check_r726.py "$D/726"
python scripts/check_r725.py results/r725
python scripts/check_r726.py results/r726
```
