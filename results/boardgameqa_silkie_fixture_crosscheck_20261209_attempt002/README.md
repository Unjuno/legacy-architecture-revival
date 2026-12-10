# BoardgameQA/Silkie fixture outcome cross-check — attempt 002

Status: **`PASS_FIXTURE_OUTCOME_CROSSCHECK`; RELATED-FORMALISM SMOKE CHECK ONLY.** This is a data-free mechanics result, not an independent validation of Maher `DL(∂_{||})`, BoardgameQA's generator, or an H1/H2/H3 experiment.

## H / T / D / C / U

- **H:** The hand-calculated simple ground fixtures and the team/ambiguity variant contrasts agree with a separate licensed defeasible-logic implementation when run with matching settings.
- **T:** Run the authored F1–F6 ground fixtures against Silkie's pinned Python implementation (`teamDefeat=True`, `ambiguityPropagation=True`, `wellFoundedness=True`), plus F5 with individual defeat and F6 with ambiguity blocking. Do not access BoardgameQA rows.
- **D:** Pass if all baseline and contrast labels equal the draft expectations and both sensitivity switches produce their registered contrasting outcomes.
- **C:** Silkie is documented as Billington's defeasible logic with configurable team/individual defeat and ambiguity propagation/blocking; it is not established as Maher et al.'s exact `DL(∂_{||})`. Matching final labels on simple fixtures can conceal different intermediate semantics or errors shared in interpretation.
- **U:** No BoardgameQA data or solver was inspected. Silkie's source itself is not independently verified here, no exact formal translation is established, and the existential fixture F7 was not run. No timing or resource advantage was measured.

## Result

All **8** setting runs and **10** query decisions match the fixture expectations:

| Case | Silkie setting | Query | Expected / observed |
|---|---|---|---|
| F1 fact | team + ambiguity propagation | `bird(t)` | PROVED / PROVED |
| F1 fact complement | team + ambiguity propagation | `¬bird(t)` | DISPROVED / DISPROVED |
| F2 default | team + ambiguity propagation | `flies(t)` | PROVED / PROVED |
| F3 priority exception | team + ambiguity propagation | `flies(t)` | DISPROVED / DISPROVED |
| F4 symmetric conflict | team + ambiguity propagation | `q(x)`, `¬q(x)` | UNKNOWN / UNKNOWN for both |
| F5 team defeat | team + ambiguity propagation | `q(x)` | PROVED / PROVED |
| F5 contrast | individual defeat | `q(x)` | UNKNOWN / UNKNOWN |
| F6 Nixon ambiguity | ambiguity propagation | `continues_war(nixon)` | UNKNOWN / UNKNOWN |
| F6 contrast | ambiguity blocking | `continues_war(nixon)` | PROVED / PROVED |

The baseline includes six fixture theories; F1 and F4 each check both polarities, and two settings sensitivity checks bring the total to eight setting runs and ten query decisions. The toggles change outcomes in F5 and F6 as intended. The engine's output also records defeasibly provable/supportable/unsupportable literals in [observed.json](observed.json).

## Implementation provenance and execution

- Source: [`mpomarlan/silkie`](https://github.com/mpomarlan/silkie), commit `d74187b5807e9f7a284e7540cff393e7c12e81f9`.
- GitHub API reports `BSD-2-Clause`; LICENSE SHA-256 `67eb6ae48d8de929f3ed0c7693dc6460d07fd87b3f880e030342d7a449538951`.
- Pinned source file SHA-256: `3aef6e8520bf31860d051ef52827a6b2c0780128ed2a7a9f3dbfa083e4a0db34`.
- Environment: Python 3.12.14. Optional `igraph` visualization dependency was absent; the inference path completed without it. No package installation occurred.
- The script creates temporary authored DFL files, uses Silkie's `loadDFLRules`, `loadDFLFacts`, `buildTheory`, and `dflInference`, and records outcomes. It reads no corpus, model, or network data.

Reproduce after cloning the exact commit:

```bash
git clone https://github.com/mpomarlan/silkie.git /tmp/legacy_revival_silkie
git -C /tmp/legacy_revival_silkie checkout --detach d74187b5807e9f7a284e7540cff393e7c12e81f9
python results/boardgameqa_silkie_fixture_crosscheck_20261209_attempt002/check_boardgameqa_silkie_fixtures.py \
  --silkie-path /tmp/legacy_revival_silkie \
  --output /tmp/boardgameqa_silkie_fixture_observed.json
```

The initial attempt 001 is preserved separately with a failed outcome caused by an incorrect expected label for `¬bird(t)` and by applying baseline expectations to variant toggles. Attempt002 corrects both; no result artifact was overwritten. The draft fixture specification itself was corrected additively. See [attempt 001](../boardgameqa_silkie_fixture_crosscheck_20261209_attempt001/README.md).


### Addendum: runner snapshot and checksum follow-up (2026-12-09)

The shared script path named in the original `SHA256SUMS` was later extended with F7 for attempt003, so the script line in that original manifest no longer verifies; the original observed JSON hash still verifies. The original manifest is preserved unchanged. An F1–F6 runner snapshot has now been archived locally and replayed successfully, producing [reproduced.json](reproduced.json) (`PASS_FIXTURE_OUTCOME_CROSSCHECK`, 8 runs, 10 decisions). Its additive [SHA256SUMS.reconstructed](SHA256SUMS.reconstructed) verifies the snapshot and replay. The reconstructed file is not claimed to be byte-identical to the original unarchived pre-F7 script; this addendum makes the artifact history explicit.
