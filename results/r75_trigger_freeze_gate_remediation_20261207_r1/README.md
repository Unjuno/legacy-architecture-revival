# R75 trigger freeze-gate remediation — attempt 001

Status: **STATIC IMPLEMENTATION COMPLETE / RUNTIME VERIFICATION NOT RUN / NO DATA GENERATED** (2026-12-07).

## H / T / D / C / U

- **H:** Requiring per-form human-reviewed trigger phrases and explicit cross-split phrase-overlap decisions in the registry freeze validator closes the source-level gap found in [audit attempt 001](../r75_trigger_freeze_gate_audit_20261207_r1/README.md).
- **T:** Added preregistered [plan 001](../../../research/R75_TRIGGER_FREEZE_GATE_REMEDIATION_PLAN_001.md) before implementation, then added [Amendment 007](../../../research/R75_PREREGISTRATION_AMENDMENT_007.md) and strengthened the existing registry verifier. Static source inspection and Python syntax compilation were performed; no tests, registry evaluation, corpus generation, model loading, or benchmark execution was run.
- **D:** Source now requires the new amendment hash; each template's `trigger_review.phrases` to normalize identically to `primary_triggers`; independent-human role, valid ISO date, and rationale; and exactly one accepted adjudication for every exact normalized phrase shared between each same-label split pair. Missing, mismatched, duplicate, unexpected, invalid-date, malformed-split, or non-accepted entries add freeze errors. The verifier report includes per-split trigger inventories and overlap-adjudication statuses. Static decision: **STATIC_GATE_HARDENED**. Runtime test status: **NOT_RUN**.
- **C:** Static inspection and compilation do not prove runtime behavior for malformed registries or interaction with runner/generator entry points. Human annotations can still be wrong or falsely attributed. Exact-phrase matching does not detect all paraphrase or lexical shortcut risk.
- **U:** No independent human review has been returned. The r7 candidate lacks Amendment 007 binding and the new fields, and must not be frozen. A new additive candidate is still required after reviewed worksheets arrive; all task-data gates remain closed.

## Implementation scope

The change touches only `scripts/verify_faustus_r75_template_registry.py` and adds Amendment 007. The existing r7 registry, worksheets, and archived diagnostics were not edited. The verifier is imported by the R75 runner, corpus verifier, and data generator, so the stricter gate applies wherever they validate the registry. The caller flow itself was not executed in this attempt.

## Reproduction and reviewed hashes

Syntax check: `python -m py_compile scripts/verify_faustus_r75_template_registry.py`

Whitespace check: `git diff --check`

Both passed. No behavioral test was run. Exact SHA-256 values for the plan, amendment, and verifier are in [`SOURCE_SHA256SUMS`](SOURCE_SHA256SUMS). The remediation's static implementation does not upgrade the frozen candidate or authorize generation.
