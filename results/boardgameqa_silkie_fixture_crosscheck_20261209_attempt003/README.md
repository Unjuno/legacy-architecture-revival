# BoardgameQA/Silkie fixture outcome cross-check — attempt 003

Status: **`PASS_FIXTURE_OUTCOME_CROSSCHECK`; F1–F7 OUTCOME SMOKE CHECK ONLY.** This is not a proof that Silkie implements Maher `DL(∂_{||})` or that BoardgameQA's generator uses identical semantics.

## H / T / D / C / U

- **H:** Hand-calculated ground fixtures for definite/default inference, priority, conflict, team defeat, ambiguity handling, and one body-only-variable rule match an independent licensed implementation under the corresponding related-logic settings.
- **T:** Run the eight authored theories F1–F7 (F1 and F4 query both polarities) plus team/individual and ambiguity-propagation/blocking sensitivities, using Silkie pinned at `d74187b5807e9f7a284e7540cff393e7c12e81f9`; no benchmark rows.
- **D:** Pass if all ten setting runs and twelve query decisions match the draft expectations, including F5/F6 setting contrasts and F7 witness/no-witness cases.
- **C:** Silkie implements Billington's defeasible logic, not established as the exact Maher `DL(∂_{||})`. Its output/semantics may differ despite matching these simple examples. The existence of a body-only variable in the engine does not prove equivalence to BoardgameQA's explicit existential antecedent or domain policy.
- **U:** No corpus rows or generator code inspected; the engine was not reviewed by a formal-methods expert; exact DL correspondence, released per-example grounding domain, and larger variable interactions remain unresolved. No timing, H1/H2/H3, or efficiency result.

## Results

All **10 setting runs** and **12 query decisions** matched:

| Fixture | Setting / variation | Expected and observed |
|---|---|---|
| F1 | fact and complement query | PROVED; DISPROVED |
| F2 | ordinary default | PROVED |
| F3 | prioritized exception | DISPROVED |
| F4 | unresolved symmetric conflict, both sides queried | UNKNOWN; UNKNOWN |
| F5 | team defeat | PROVED |
| F5 sensitivity | individual defeat | UNKNOWN |
| F6 | ambiguity propagation | UNKNOWN |
| F6 sensitivity | ambiguity blocking | PROVED |
| F7 | body-only variable with a positive witness | PROVED |
| F7 | same rule, no witness | UNKNOWN |

F7 is a limited mechanics demonstration: Silkie's rule `p(?x,a) => q(c)` fires when `p(x2,a)` is a fact and does not fire with no matching fact. It does not test BoardgameQA's exact finite-domain quantifier semantics, priority interactions, or label generator.

## Provenance and reproduction

- Implementation: [`mpomarlan/silkie`](https://github.com/mpomarlan/silkie), BSD-2-Clause per GitHub metadata.
- Pinned commit: `d74187b5807e9f7a284e7540cff393e7c12e81f9`.
- Source SHA-256: `3aef6e8520bf31860d051ef52827a6b2c0780128ed2a7a9f3dbfa083e4a0db34`.
- License SHA-256: `67eb6ae48d8de929f3ed0c7693dc6460d07fd87b3f880e030342d7a449538951`.
- Python 3.12.14; optional `igraph` was absent and emitted only a visualization warning. No package installation.
- Runner: [check_boardgameqa_silkie_fixtures.py](../../../scripts/check_boardgameqa_silkie_fixtures.py). Raw closure outcomes: [observed.json](observed.json). SHA-256 manifest: [SHA256SUMS](SHA256SUMS).

Reproduce:

```bash
git clone https://github.com/mpomarlan/silkie.git /tmp/legacy_revival_silkie
git -C /tmp/legacy_revival_silkie checkout --detach d74187b5807e9f7a284e7540cff393e7c12e81f9
python scripts/check_boardgameqa_silkie_fixtures.py \
  --silkie-path /tmp/legacy_revival_silkie \
  --output /tmp/boardgameqa_silkie_attempt003.json
```

Attempts 001 and 002 are preserved as earlier artifacts; attempt001 exposed a wrong expected label and incorrect expectations for variant sensitivity, while attempt002 omitted F7. This attempt is an additional narrow check, not a confirmation run.
