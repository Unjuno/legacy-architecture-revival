# R80 fit target audit addendum 001 (2026-12-08)

This addendum extends the base [fit target AST audit](R80_FIT_TARGET_AST_AUDIT_20261208.md) and preserves it as originally archived. The current expanded counts are in [attempt007](../results/r80_fit_target_ast_audit_20261208_attempt007/README.md); earlier attempt results remain immutable and explicitly superseded.

## New findings

The source probabilities use one to six decimal places; 44 probability literals have six places. In the 291 fit AD groups, 286 have zero residual mass, two have `0.000003` residual, two have `0.009899`, and one group has a negative residual of `-0.45` because its four weights sum to 1.45.

The exceptional group is ALARM/alarm0 premise 17. Its natural-language text says the pressure will be HIGH in 45 out of 100 cases, LOW or NORMAL in 25 cases, and ZERO in 5 cases. Its official target uses probabilities `0.45`, `0.25`, `0.25`, and `0.5` respectively. The phrase “LOW or NORMAL in 25 cases” is ambiguous about whether 25 applies to each state or jointly; the direct ZERO frequency still conflicts with the target's 50% value. Both official source files were fetched from commit `2d5197b867452da937ab9cd44091ec962da8a0b4` and match archived source-manifest SHA-256 values (`alarm0.json`: `4c6948b938328f85c91b965b4b30e2599f3be3fdb7e054364ff69787cb3c0211`; `premises/alarm0.pl`: `3a38fb1f0115e7af577922b5e088796c2c6c180ea989236d20c853263a4bc4f4`). This supports a high-confidence source pair inconsistency, not a conclusion about why it entered the dataset.

The source/target discrepancy is preserved and not silently repaired. It is evidence of possible supervision noise in one fit item. It does not explain the all-route syntax failure and does not invalidate all R80 data. The previous R80 outcome is unchanged.

## H/T/D/C/U

* **H:** Can the typed schema and fit corpus be treated as lossless, coherent program supervision without additional integrity rules?
* **T:** Parse all authorized fit targets, inventory numeric precision and AD mass, then hash-verify and compare the single over-mass source pair against upstream JSON and ProbLog files.
* **D:** AST parse succeeds on 583/583. One of 291 AD groups sums to 1.45, and the official text/target pair has a clear ZERO-frequency mismatch. The current typed prototype is not a lossless converter for all observed forms or numeric precision.
* **C:** The prose phrase for the two middle outcomes is ambiguous; source and target could have an upstream annotation defect; the parser exposes AD syntax but does not independently adjudicate the author's intended semantics.
* **U:** This is not a corpus-wide semantic review, a causal diagnosis of R80's model failure, or H1/H2/H3 evidence. No independent human adjudication has been recorded.

## Next step

Before any fresh study uses this task family, add a frozen, auditable source/target integrity rule; preserve flagged rows and disclose any separate corrected/excluded analysis. Define a collision-free typed encoding for 0-, 1-, and 2-arity predicates, punctuation/numeric arguments, and up to six decimal places. Then perform a fit-only original-vs-compiled semantic replay with an independent audit. Do not silently normalize probabilities, change source labels, or access the fresh dev/confirmation payload before full preregistration. The typed protocol remains **DRAFT_NOT_REGISTERED**; H1/H2/H3 and efficiency remain **NOT_TESTED** by these audits.
