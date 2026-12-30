# R75 review-intake verifier mechanics — attempt 001

Status: **BLANK REVIEW BLOCKED / SYNTHETIC MECHANICS PASS / NO HUMAN REVIEW** (2026-12-07).

## H / T / D / C / U

- **H:** A fail-closed intake checker can detect missing or misaligned R75 review rows while distinguishing structural completeness from semantic approval.
- **T:** Bind the original semantic workbook and additive trigger/tag worksheet to the frozen r7 registry; check their exact headers, row IDs, text, roles and registered truth-condition text. Require all review response fields; require proposed revisions for `REVISE` or `REJECTED`. The verifier never writes a registry.
- **D:** The current blank worksheets must be rejected as incomplete. A temporary synthetic completed-looking fixture checks the positive structural path, which must still return “requires independence and semantic audit.”
- **C:** A structurally complete file can still contain false or low-quality judgments, and a self-reported reviewer role/date cannot prove independence.
- **U:** This verifies intake mechanics only. It does not make or assess semantic decisions, verify conflicts of interest, alter the review status, or authorize generation.

## Findings

The current r7 registry remains hash-bound at `3e9e1ddca1e0c41dbea473c2459bd5e96409d539ebe9f81420d7e041ca78dd50`. Both blank workbooks have 140 correctly aligned rows, with no duplicate or mismatched item IDs/text. The actual empty-review invocation exits **2** with `NOT_READY_REVIEW_INCOMPLETE_OR_MISALIGNED`: all 140 semantic decisions, direction/extra-edge checks, naturalness ratings, and notes are blank; all 140 per-form trigger/tag/reviewer/date/rationale fields are blank. See `blank_probe.json` for the complete field counts.

A separate mechanics smoke populated temporary copies with explicitly synthetic placeholders. All 140 rows passed the structural checks and returned `STRUCTURALLY_COMPLETE_REQUIRES_INDEPENDENCE_AND_SEMANTIC_AUDIT`. The fixture was created under a temporary directory, is not a reviewer submission, and is not saved as review data. This confirms the tool can distinguish a complete input shape from the current blank worksheets while retaining the semantic-review gate.

The checker compares registry identity fields, including roles, truth conditions and non-entailments, against the semantic workbook. It does not compare or rewrite trigger labels as semantic facts; the metadata worksheet's reference cue columns remain advisory. A complete review still needs a separate candidate update and the registered fail-closed registry audit. No R75 candidate or data file was changed.

## Reproduction

```bash
# Expected nonzero exit (2): current worksheets are blank.
python scripts/verify_faustus_r75_review_intake.py \
  --semantic research/R75_CANDIDATE_V8_R7_REVIEW_WORKBOOK.csv \
  --metadata results/r75_v8r7_trigger_tag_worksheet_20261207_r1/blank_worksheet.csv \
  --registry experiments/faustus_r75/template_registry_candidate_v8_r7.json

# Temporary synthetic mechanics fixture; does not edit repository review files.
python scripts/smoke_faustus_r75_review_intake.py
```

Both scripts use only Python standard library. The blank result and mechanics-smoke output are retained here; hashes are in `SHA256SUMS`.
