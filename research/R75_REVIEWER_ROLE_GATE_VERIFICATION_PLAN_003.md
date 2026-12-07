# R75 reviewer-role gate verification plan 003

Status: **PLAN FROZEN / NOT RUN**. Registered before the isolated negative-role probe.

## H / T / D / C / U

- **H:** The registry verifier rejects an `APPROVED` semantic review whose self-declared role says `human author` but omits `independent`.
- **T:** In a temporary copy of the existing r7 metadata JSON, set only `L001/I` review to APPROVED with reviewer role `human author`, a syntactically valid date, and a rationale; update the temporary source hashes to the current bound documents; call the read-only `validate` function; preserve its output. Never write the altered candidate into the repository or invoke data-generation code.
- **D:** `PASS_ROLE_REJECTION` if the report includes `L001/I: reviewer_role must identify an independent human reviewer` and status is not `PASS_FREEZE_GATE`. Any missing role error or positive gate is `FAIL_VERIFICATION`.
- **C:** Other incomplete fields in the fixture will also keep it from passing. This is a targeted negative branch probe; it does not establish semantic reviewer independence or validate the positive role path.
- **U:** One temporary synthetic mutation, no valid registry test, and no verification that an identity/conflict statement is genuine. No task rows, labels, models, predictions, or evaluations are allowed.
