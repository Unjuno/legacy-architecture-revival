# Silkie F8 defeater settings diagnosis — attempt 001

Status: **`DIAGNOSTIC_COMPLETE`; DISAGREEMENT INVARIANT ACROSS THE TESTED 2×2 SETTINGS.** Exploratory, single-fixture result; no benchmark data.

## H / T / D / C / U

- **H:** Silkie's F8 behavior may depend on its team-defeat or ambiguity-propagation option.
- **T:** At pinned commit `d74187b5807e9f7a284e7540cff393e7c12e81f9`, execute the same authored `a(x) => q(x)`, `b(x) ~> ¬q(x)` theory with both facts under all four combinations of those two flags.
- **D:** Descriptive diagnosis only. A change in either query outcome would implicate a settings-dependent path; no outcome is selected post hoc as a passing oracle result.
- **C:** The divergence may be invariant across these options and may instead reflect the implementation's rule/operator semantics, another source-level condition, or a fixture/source interpretation difference.
- **U:** One ground theory and one related Billington implementation; no exact Maher conformance or dataset mapping established.

## Result

All four settings produced the same result: `q(x)` PROVED and `¬q(x)` DISPROVED, versus the paper-derived fixture expectation UNKNOWN/UNKNOWN. Thus these two flags do not explain the previously observed F8 discrepancy. This does not establish why Silkie behaves this way.

## Provenance and reproduction

```bash
python scripts/diagnose_silkie_defeater_settings.py \
  --silkie-path /tmp/legacy_revival_silkie \
  --output /tmp/silkie_f8_settings.json
```

Python 3.12.14; pinned source SHA-256 is recorded in [observed.json](observed.json); optional `igraph` absent; no package installation. Verify the archived raw report with [SHA256SUMS](SHA256SUMS). The source and outcome baseline are documented in [cross-check attempt004](../boardgameqa_silkie_fixture_crosscheck_20261209_attempt004/README.md).
