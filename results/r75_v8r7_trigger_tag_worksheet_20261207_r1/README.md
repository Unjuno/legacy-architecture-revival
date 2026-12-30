# R75 v8 r7 additive trigger/tag worksheet — attempt 001

Status: **BLANK REVIEW AID / NO DECISIONS / GENERATION GATE CLOSED** (2026-12-07).

## Purpose and scope

The current semantic review workbook has fields for edge entailment, direction, extra edges, naturalness, notes, and revisions, but it does not provide dedicated cells for per-form primary trigger phrases or the four linguistic-tag fields required by the registry audit specification. This additive sheet makes those fields explicit without modifying the candidate registry or existing workbook.

It contains 140 rows, matching the r7 candidate's 12/8/8 lineages and five labels per lineage. The exact candidate template is included. Review-answer cells are all blank. Two reference-only columns with the registry's declared label-level trigger list and a conservative surface-token match appear after all answer fields; reviewers should read the exact form first and independently enter the primary phrase(s), tags, rationale, role, and date. The reference inventory is descriptive and may be broad or misleading for a particular sentence.

This is a blank aid, not an independent review, semantic ruling, approval, or authorization to generate data. A qualified reviewer must remain independent of the candidate author. The existing 140-item gate remains closed until the required semantic decisions are complete and the registry passes its freeze audit.

## Reproduction

```bash
python scripts/export_faustus_r75_trigger_tag_worksheet.py \
  experiments/faustus_r75/template_registry_candidate_v8_r7.json \
  results/r75_v8r7_trigger_tag_worksheet_20261207_r1/blank_worksheet.csv \
  > results/r75_v8r7_trigger_tag_worksheet_20261207_r1/export_manifest.json
```

The manifest binds the registry, exporter, and CSV hashes and confirms the answer cells are blank. Python standard library only. The original r7 registry and semantic workbook remain unchanged. See the [metadata completeness audit](../r75_v8r7_registry_completeness_20261207_r1/README.md), [trigger metadata audit](../r75_v8r7_trigger_metadata_audit_20261206_r1/README.md), [review packet](../../research/R75_CANDIDATE_V8_R7_REVIEW_PACKET.md), and [registry audit specification](../../research/R75_TEMPLATE_REGISTRY_AUDIT_SPEC.md).
