# R80 official fit metric replay — attempt 001

Date: 2026-12-08. Status: **OFFICIAL_METRIC_REPLAY_COMPLETE; FIT-ONLY ORACLE AUDIT**.

This re-scores the saved adapted ProbLog outputs from AST attempt003 against pinned official fit JSON answers using the exact comparison semantics in the upstream QUITE `NumericEvaluator`. It did not run ProbLog again or train a model. Only R80 fit groups were accessed.

## Upstream source audit

Repository commit: [`2d5197b867452da937ab9cd44091ec962da8a0b4`](https://github.com/boschresearch/quite-emnlp24/tree/2d5197b867452da937ab9cd44091ec962da8a0b4).

- `README.md` lines 100–110 define evidence-query fields and describe `answer` as the numeric probability for the QE pair.
- `data/quite.py` lines 329–342 reads the aligned `.pl` QE target and copies the existing JSON `answer` into the HF example. It does not calculate the answer or normalize entity names.
- `src/experiments/src/numeric_evaluator.py` lines 43–55 implements `math.isclose(pred, target, rel_tol=1e-4)`; Python's default `abs_tol` is 0.0. Lines 129–155 classify valid but not-close numbers as `wrong`, and out-of-range/negative predictions as `error`.
- `src/experiments/src/neuro_symbolic_generator.py` lines 268–285 executes generated ProbLog and maps caught exceptions to `INVALID_INDICATION_FLAG=-1`. The official evaluator's six negative fit sentinels correspond to six invalid cases here; all six are detected.
- The paper (Schrader et al., 2024, DOI [10.18653/v1/2024.emnlp-main.153](https://doi.org/10.18653/v1/2024.emnlp-main.153)) gives the high-level answer method: sample evidence/query pairs, calculate ground truth from the underlying subnetwork probabilistic model (§3.3.2, pp. 5–6), and manually check/correct QE pairs (§3.4, p. 6). Appendix D uses standard `query/1` and `evidence/2`. The pinned code repository does not provide the original label-calculation implementation or an entity-normalization procedure, so exact floating-point provenance and the CHILD `person`/`child` mapping remain unresolved.

SHA-256 values for the inspected files and the saved output are in `source_code_audit.json` and `official_metric.json`.

## Official metric result

There are 147 numeric-answer QEs and 6 negative invalid-answer sentinels.

- Numeric accuracy under upstream `math.isclose(rel_tol=1e-4, abs_tol=0)`: 126/147 = 0.8571428571.
- Numeric wrong: 5/147.
- Numeric error (solver returned inconsistent evidence): 16/147.
- Invalid-answer sentinel detected: 6/6.

The 16 errors are CHILD/child2 QEs with official numeric labels but `person` in every QE target while all 44 premise targets use `child`. A post-hoc substitution probe showed all 17 CHILD/child2 labels match after replacing the entity token, but this does not establish that this is the authoritative intended normalization.

The five numeric wrong cases are ALARM/alarm0 QE 2 and INSURANCE/insurance1 QE 2 plus INSURANCE/insurance2 QEs 15, 18, and 22. QE 18 had absolute difference just under 1e-6 but failed the official relative tolerance because the gold answer is exactly 0 and official `abs_tol` is 0. Changing the known ALARM premise17 value did not alter QE 2, so that known narrative/target anomaly does not explain this difference in this route.

The earlier 1e-6 absolute audit called four numerical values mismatches and treated QE 18 as matching; it was only an exploratory diagnostic. The upstream metric supplies the correct scoring tolerance, but not how the source labels were generated. The other five wrong/error clusters still need their source convention and target alignment resolved.

## Reproduction

```sh
python experiments/r80_typed_records/audit_official_fit_metric.py --output results/r80_fit_metric_audit_20261208_attempt001/official_metric.json
```

The script reads saved attempt003 outputs and fetches only fit JSON files, validating each hash against the R80 source manifest. No dev/confirmation/test split, model, or efficiency measure was used.
