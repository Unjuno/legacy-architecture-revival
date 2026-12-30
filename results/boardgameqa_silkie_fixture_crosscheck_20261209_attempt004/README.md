# BoardgameQA/Silkie fixture outcome cross-check — attempt 004

Status: **`FAIL_FIXTURE_OUTCOME_CROSSCHECK`; F8 DEFEATER CASE DIVERGES.** No benchmark data was used. This is an outcome-only related-logic check, not an exact `DL(∂_{||})` conformance test.

## H / T / D / C / U

- **H:** The authored F1–F8 ground fixtures match a pinned Silkie implementation under the mapped team-defeat and ambiguity settings.
- **T:** Run the fixture checker, adding F8 with one ordinary rule `a(x) => q(x)`, one defeater `b(x) ~> ¬q(x)`, and both facts, then compare labels for `q` and `¬q`.
- **D:** Pass only if every expected label matches. Preserve disagreements as failures; do not tune expectations after observing this run.
- **C:** Silkie implements related Billington variants. The observed difference may come from variant semantics, rule representation/configuration, or a Silkie defeater behavior that differs from the Maher fragment; this check alone cannot identify which.
- **U:** Exact source semantics remain unresolved. No benchmark payload, timing, or H1/H2/H3 evaluation was involved.

## Result

Ten prior decisions across F1–F7 and sensitivity settings matched. The new F8 case failed both queries: expected UNKNOWN/UNKNOWN; observed PROVED for `q(x)` and DISPROVED for `-q(x)`. The observed Silkie defeasible closure includes `q(x)` and excludes `-q(x)`. The checker exits nonzero, and the full output is preserved in [observed.json](observed.json).

The result is a useful discrepancy, not a project-oracle failure verdict: Silkie is not established as a conformance oracle for Maher et al.'s `DL(∂_{||})`. Do not call the original F1–F7 smoke check a general validation of defeater handling.

## Provenance and reproduction

- Repo: [`mpomarlan/silkie`](https://github.com/mpomarlan/silkie), pinned commit `d74187b5807e9f7a284e7540cff393e7c12e81f9`.
- Reported source SHA-256: `3aef6e8520bf31860d051ef52827a6b2c0780128ed2a7a9f3dbfa083e4a0db34`.
- Reported license SHA-256: `67eb6ae48d8de929f3ed0c7693dc6460d07fd87b3f880e030342d7a449538951`.
- Python 3.12.14; optional `igraph` absent; no package installation.

```bash
python scripts/check_boardgameqa_silkie_fixtures.py \
  --silkie-path /tmp/legacy_revival_silkie \
  --output /tmp/boardgameqa_silkie_attempt004.json
```

The attempt returned `FAIL_FIXTURE_OUTCOME_CROSSCHECK` and exit status 1. Hashes are in [SHA256SUMS](SHA256SUMS). Earlier attempts remain archived.
