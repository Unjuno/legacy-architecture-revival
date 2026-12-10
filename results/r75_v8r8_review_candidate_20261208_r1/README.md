# R75 v8 r8 review-candidate preparation

Status: **CURRENT-BINDING REVIEW DRAFT PREPARED; NOT FROZEN; NO DATA GENERATED.** This artifact updates review materials only. It is not an approval, benchmark result, or H1/H2/H3 finding.

## What changed

The v8 r7 registry failed the current freeze validator partly because it did not bind Amendments 007/008 and lacked the required trigger-review and overlap-adjudication fields. v8 r8 carries the same 140 per-form records forward and adds blank reviewer-owned trigger fields, refreshes source bindings, and includes an empty top-level overlap-adjudication list. It preserves `DRAFT_REQUIRES_INDEPENDENT_HUMAN_REVIEW` and `NO_DATA_GENERATED` status. The validator confirms there are no stale `source_hashes`; it still returns `FAIL_DO_NOT_GENERATE`, as required while human review is absent.

The candidate is [`template_registry_candidate_v8_r8.json`](../../experiments/faustus_r75/template_registry_candidate_v8_r8.json), SHA-256 `d6725c732762b77d78f6947af44bc0aae6928c069b74d922d2ec2f9f8b3e0bdc`. All per-form text, roles, truth conditions, non-entailments, trigger inventories, and existing review state are identical to r7; the independent source-equivalence audit reports PASS. The generation status remains closed.

## Review packet

The exact-hash review instructions are in [R75 v8 r8 review packet](../../research/R75_CANDIDATE_V8_R8_REVIEW_PACKET.md). It links the [blank 140-row semantic workbook](../../research/R75_CANDIDATE_V8_R8_REVIEW_WORKBOOK.csv) and [blank trigger/tag workbook](../../research/R75_CANDIDATE_V8_R8_TRIGGER_TAG_WORKSHEET.csv). Neither workbook contains reviewer decisions. A validator pass still requires independent human review of every exact form and trigger, adjudication of 66 exact cross-split trigger overlaps, identity/conflict checks, and all remaining corpus/generator/environment gates.

## H/T/D/C/U

- **H:** A current-binding review packet can be prepared without changing exact candidate content or crossing the data-generation gate.
- **T:** `scripts/prepare_faustus_r75_v8_r8_review_candidate.py`, the two existing blank-workbook exporters, `scripts/verify_faustus_r75_template_registry.py`, and a direct per-form equivalence comparison. See the raw [gate report](registry_gate.json), [source-equivalence report](source_equivalence.json), and [review-materials manifest](review_materials_manifest.json).
- **D:** 140 exact form records match r7 after excluding only the newly added blank `trigger_review` field; both workbooks contain 140 rows with all reviewer-entry cells blank; no stale source-binding errors; current status `FAIL_DO_NOT_GENERATE` with 140 pending semantic reviews, 140 pending trigger reviews, and 66 pending overlap adjudications. No rows generated.
- **C:** Metadata parity does not make the forms true or natural, does not establish independent reviewer availability, and does not guarantee that any reviewer accepts them. The prior r7 candidate remains stale and must not be used as the review target.
- **U:** No independent human decisions or conflict record are present. Registry/generator environment and downstream archive/runner audits still remain after review.

## Reproduction

From repository root:

```sh
python scripts/prepare_faustus_r75_v8_r8_review_candidate.py \
  --output experiments/faustus_r75/template_registry_candidate_v8_r8.json
python scripts/export_faustus_r75_review_workbook.py \
  experiments/faustus_r75/template_registry_candidate_v8_r8.json \
  research/R75_CANDIDATE_V8_R8_REVIEW_WORKBOOK.csv
python scripts/export_faustus_r75_trigger_tag_worksheet.py \
  experiments/faustus_r75/template_registry_candidate_v8_r8.json \
  research/R75_CANDIDATE_V8_R8_TRIGGER_TAG_WORKSHEET.csv
python scripts/verify_faustus_r75_template_registry.py \
  experiments/faustus_r75/template_registry_candidate_v8_r8.json
```

All output paths refuse overwrite. The last command exits nonzero with the expected `FAIL_DO_NOT_GENERATE` until actual independent review and adjudication are returned. No corpus examples, model assets, or confirmation data were accessed.
