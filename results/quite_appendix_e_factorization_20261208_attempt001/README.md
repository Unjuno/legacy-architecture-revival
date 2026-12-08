# QUITE Appendix E formula counterexample — attempt 001

**Status:** `PASS_COUNTEREXAMPLE_TO_LITERAL_GENERAL_IDENTITY`; exploratory paper-math audit only.

## Scope

The primary paper's Appendix E (printed p. 2650, PDF p. 17; SHA-256 `e7b7d986982ae02b8bc8f7c87d7944fe26ea699aac89119abfb5829d0dff93f1`) prints a factorization using `P(C|A)·P(C|B)` for Figure 5's node C, which has both A and B as parents. This attempt checks whether that expression is valid in general. No QUITE corpus records, original BN assets, or evaluation data were read.

## Result

The exact output is in `arithmetic_result.json`. With independent fair A/B and deterministic `C=A XOR B`, standard marginalization gives C masses `{0: 0.5, 1: 0.5}`. The literal product of the ordinary conditionals in the printed formula gives `{0: 0.25, 1: 0.25}`, total mass `0.5`. The standard local BN factorization is `P(C|A,B)P(A)P(B)`.

This falsifies the printed expression as a general identity. It does not show that the equation was used by the authors' construction code or that any released target/label is affected. It is not evidence about historical AI performance or H1/H2/H3.

## H / T / D / C / U

- **H:** The Appendix E expression, interpreted literally with ordinary conditionals, is not a generally valid marginalization for the depicted two-parent DAG.
- **T:** Compare that expression with standard BN marginalization on a valid two-parent binary BN.
- **D:** Pass if a counterexample yields a different marginal or non-unit total mass; fail if the specified counterexample agrees.
- **C:** The displayed expression could be a typesetting error, or rely on an unstated representation; actual construction may use a correct method.
- **U:** The released data-generation implementation and exact source subnetworks have not been recovered.

## Reproduction

From repository root, run:

```bash
python experiments/r80_typed_records/check_quite_appendix_e_factorization.py
```
