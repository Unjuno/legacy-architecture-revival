# R75 v8 r7 metadata completeness audit — attempt 001

Status: **DATA-FREE METADATA DIAGNOSTIC / REVIEW GATE CLOSED** (2026-12-07).

## H / T / D / C / U

- **H:** Although r7 contains the metadata fields required by the registry specification, several values may still be unresolved placeholders rather than completed annotations.
- **T:** Read only the candidate registry JSON; count required field presence and exact values for linguistic tags and reviewer fields, by form. Generate no examples and load no models.
- **D:** Report the 140-row split/label counts, missing required fields, and the observed value distribution. The audit has no automatic freeze or semantic-approval rule.
- **C:** `PENDING_REVIEW` may be an intentional marker for a later qualified reviewer; `negation: none` can be a meaningful tag. A field's presence does not show its annotation is correct.
- **U:** This profiles readiness metadata only. It does not judge sentence entailment, naturalness, primary triggers, leakage, or model performance and cannot replace independent review.

## Findings

The registry JSON hash is `3e9e1ddca1e0c41dbea473c2459bd5e96409d539ebe9f81420d7e041ca78dd50`. The audit finds 140 forms across 12/8/8 lineages, with 28 examples of each label. Every field required by this check is present.

Three of the four `linguistic_tags` categories remain pending on all forms: `voice`, `construction`, and `modifiers` each have 140/140 `PENDING_REVIEW` values. `negation` is `none` on all 140. Review metadata is unresolved for all 140: decision `PENDING`, reviewer role `PENDING_INDEPENDENT_HUMAN_REVIEW`, and null review date. Each row has the same explicit rationale that no entailment or naturalness review is claimed; revisions lists are empty.

This quantifies the existing independent-human-review gate; it is not a separate finding that invalidates the wording. The trigger metadata issue is separately documented in the [primary-trigger audit](../r75_v8r7_trigger_metadata_audit_20261206_r1/README.md). The candidate, workbook, and thresholds remain unchanged. No corpus data or benchmark outputs were generated.

## Reproduction

```bash
python scripts/audit_faustus_r75_registry_completeness.py \
  experiments/faustus_r75/template_registry_candidate_v8_r7.json \
  --csv results/r75_v8r7_registry_completeness_20261207_r1/metadata_rows.csv \
  > results/r75_v8r7_registry_completeness_20261207_r1/metadata_audit.json
```

Python standard library only. The JSON contains the script hash; CSV lists the reviewed fields per form without review decisions. `SHA256SUMS` binds both outputs and this report.
