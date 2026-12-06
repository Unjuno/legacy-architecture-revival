# R75 v8 r7 primary-trigger metadata audit — attempt 001

Status: **METADATA/SPLIT-OVERLAP DIAGNOSTIC ONLY / NO CORPUS ROWS / REVIEW GATE CLOSED** (2026-12-06).

## H / T / D / C / U

- **H:** The r7 registry's `primary_triggers` metadata may encode a label-level cue inventory repeated across templates, rather than primary trigger(s) specific to each form, and therefore may not satisfy the preregistered requirement to report cross-split trigger reuse.
- **T:** Read the candidate registry JSON only. For each template, collect the declared trigger list and compare the sets by label across train, validation, and confirmation. Also compare each declared trigger to the exact surface tokens and a conservative direct suffix expansion (`s`, `ed`, `ing`). Generate no data examples.
- **D:** Report per-label set equality, pairwise cross-split intersections/Jaccard, and per-form surface-match counts. No automatic leakage cutoff or candidate decision is applied.
- **C:** The list may have been intended as a broad label cue vocabulary, not a lexical assertion that each listed term appears in every form. Necessary relation vocabulary may legitimately repeat across splits. Token/suffix matching cannot judge semantic triggers.
- **U:** This is a metadata consistency and design-risk audit. It does not establish that repeated words invalidate H1, that any form entails its edge, that a model can exploit the cues, or that the human semantic review is complete.

## Findings

The registry has 140 forms across 12/8/8 lineages and binds SHA-256 `3e9e1ddca1e0c41dbea473c2459bd5e96409d539ebe9f81420d7e041ca78dd50`.

For every relation label, there is exactly **one distinct declared trigger set** across all its 28 forms. Same-label trigger inventory overlap is **100% Jaccard** for train–validation, train–confirmation, and validation–confirmation. The intersection sizes are I 4/4, D 4/4, S 4/4, C 5/5, F 5/5. Consequently, the listed triggers cannot serve as per-form primary-trigger annotations; they are currently replicated label-level inventories.

Across the 140 forms, 130 have at least one exact declared trigger token in the surface text. With the simple suffix expansion, 131 have at least one match; **9 forms have no match under this conservative rule**. No form includes every declared item under that rule. This does not prove an incorrect semantic annotation: an unlisted synonym may express the relation. It does show that the current `primary_triggers` field does not distinguish the per-form surface cues needed by the registry audit specification.

This is a potential shortcut concern, not a frozen rejection threshold. Because the forms and the candidate trigger inventories are reused in every split by label, a system can encounter the same declared relation vocabulary in train and evaluation templates. The exact task impact is unknown until the candidate receives independent semantic review and the registered held-out evaluation is admissible. Do not change H1 thresholds from this diagnostic.

## Data-free reviewer aid

`trigger_surface_audit.csv` has one row per template with its split, label, exact text, declared inventory, observed exact tokens, simple-inflection matches, and declared terms not matched by that rule. It is a reviewer aid only; it contains no review decisions. The original r7 registry, workbook, and archived packet are unchanged. An additive review addendum is at [`research/R75_CANDIDATE_V8_R7_TRIGGER_AUDIT_ADDENDUM.md`](../../research/R75_CANDIDATE_V8_R7_TRIGGER_AUDIT_ADDENDUM.md).

## Reproduction

```bash
python scripts/audit_faustus_r75_primary_trigger_overlap.py experiments/faustus_r75/template_registry_candidate_v8_r7.json > results/r75_v8r7_trigger_metadata_audit_20261206_r1/trigger_audit.json
```

The script reads only the registry JSON. Python standard library only. Script SHA-256: recorded in `trigger_audit.json`. The JSON, reviewer CSV, report, and checksums are preserved here. No corpus generation, fitting, validation scoring, or confirmation access occurred. All 140 independent semantic reviews remain pending; the registry remains `FAIL_DO_NOT_GENERATE`.
