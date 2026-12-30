# R692–693 | When a supplemental collision table helps

[R692 protocol](../../research/R692.md) · [batches](run.json) · [calibration audit](report.json) · [R693 protocol](../../research/R693.md) · [exact expectations](../r693/report.json)

The R691 shared omission cannot be repaired from repeated identical teacher responses. Here we use PAIR_CLASSES from scripts/verify_faustus_marker_graph_parity.py. This separate transcription and the teacher share the same historical source, described in [R595](../r595/README.md). No independent semantic authority was obtained. These are synthetic FAUSTUS marker proposals, not verified semantic conclusions.

## Labeled calibration

One omitted pair and one false supplemental pair carrying the same labels give 50 interventions per seed. Preserve the four other rules. The stock executor supplies clean labels on calibration graphs only to the screening method. Evaluation uses separate graphs. Require positive evidence and matching labels. Compiled one-label programs measure multiplicity per pair. Different shape pairs have disjoint proposal keys, so summing accepted contributions with their label counts gives exact proposal totals without materializing all combinations. Clean replay also checks ordering. Counts below include repeated proposals across fault scenarios.

|Calibration|Restored / 2,372,480|Seeds meeting threshold /16|
|---|---:|---:|
|Dense, one batch|2,372,480|16|
|Copies, one batch|1,203,540|2|
|Copies, four batches|2,219,570|12|
|Copies, sixteen batches|2,372,480|16|

R692 primary PASS. All screened conditions made zero false additions. Unconditional union restored everything but added 2,363,076 false proposals. No repair restores zero. Critically, the observed labels alone identify exactly the same additions as screened supplementation in this experiment. Full calibration makes the extra table redundant. Per-fixture nanoseconds include synthetic generation and stock collection followed by diagnostic replay. No comparative serving benchmark.

## One binary check

R693 PASS under the stipulated complete shortlist. This is a separate simulated verifier. We supply the missing label bundle even to the control. The response reveals only whether the first proposed pair is correct. Eleven absent keys remain after four retained keys are removed from fifteen possibilities. Under uniform search, checking the first key and falling back to the second succeeds with probability 2/11. Shuffling the source gives the same result. A guaranteed complete two-key shortlist succeeds with probability one. Its gain of 9/11 comes from the coverage guarantee. If both candidates are wrong the same fallback always fails. Abstaining on rejection eliminates false additions but halves recovery for a complete shortlist. The independent variable is access to privileged candidate information. No generation model produced these lists.

With full labels use direct extraction. With only binary verification, avoid unchecked fallback unless completeness is justified. A next test should estimate coverage of genuinely generated proposals on disjoint task families. The result here does not estimate that coverage.

## Reproduction

Use the R595 environment for collection (Python 3.12, NumPy, SciPy, CPU 3). Standard library checks use committed data. Seeds 69201–16, j=0 calibration and j=1 evaluation. R693 integrates over all ordered candidate pairs without sampling.

```bash
D=$(mktemp -d)
taskset -c 3 python scripts/r692.py "$D/run.json"
python -S scripts/check_r692.py "$D"
python -S scripts/check_r692.py results/r692
python -S scripts/r693.py results/r693/report.json
```
