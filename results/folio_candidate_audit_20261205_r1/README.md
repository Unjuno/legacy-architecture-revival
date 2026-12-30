# R38 FOLIO candidate audit — parked

## Decision

**PARKED_SOURCE_SCHEMA_AND_SYNTAX_GAP.** The official pinned train release contains first-order-logic premises paired with natural-language conclusions and labels, but no `conclusion-FOL` field. The source paper describes FOL annotations for both premises and conclusions; this particular JSONL release does not expose the conclusion formulas. Without them, a formal target for marker passing or a gold-formula oracle cannot be constructed from the downloaded file. The independent syntax screen also failed to parse every premise formula, so the Horn premise subset is descriptive only. No model was fitted, and validation/test files were not requested or accessed.

This is a candidate feasibility result. It neither measures model quality nor supports a historical failure-cause claim. The candidate did not reach its frozen advance gate.

## H/T/D/C/U

- **H:** The train release has enough complete, formula-annotated Horn examples for an FOL-aware marker/agenda executor.
- **T:** Fetch only the pinned official train JSONL, verify checksum, inventory schema/labels/story groups, and run two independent strict parsers on premise FOL; profile the narrowly registered Horn premise form. The first post-freeze run discovered the schema-key mismatch before formula parsing. The schema was corrected after examining a single row's keys/types, and parser grammar was then expanded adaptively while inspecting training formulas. Therefore the 97.88% parse coverage and 68-row Horn count below are exploratory descriptive results, not a frozen confirmatory gate.
- **D:** Advance only with at least 150 candidate examples, 50 stories, at least 30 examples per label, zero parse disagreements across every premise formula, and a formula-annotated conclusion target for each row.
- **C:** The v0.0 release may omit fields present in the paper's full annotation process; its formula syntax may include constructions outside the conservative independent parser; CC BY-SA obligations require attribution and share-alike treatment of redistributed adapted material.
- **U:** Because conclusion FOL is absent and formula parsing is incomplete, no model result, H1/H2/H3 result, speed/quality comparison, or historical-cause inference is available.

## Source and measured metadata

- Repository: https://github.com/Yale-LILY/FOLIO
- Pinned commit: `5d7bb84c7edab3fb358e057d2807f19cf5cf5e2d`
- Path: `data/v0.0/folio-train.jsonl`
- SHA-256: `008d34b750d31fa7f014e953228adf4db81ec34bbda9e7f67c96c60438d1e6b2`
- License: CC BY-SA 4.0; see [source attribution](source/ATTRIBUTION.md).
- This train file has 1,004 rows and 340 story IDs. Labels are True: 388, False: 286, Unknown: 330.
- `conclusion` is natural-language text; `conclusion-FOL` is absent. We did not use conclusion text as a formal expression.
- The current parser recognizes a bounded FOL subset and records parse failures. See `profile.json`; errors are keyed by row/field/index and do not quote source formulas. Counts for the Horn premise subset include only completely parsed rows and do not imply a valid conclusion target.
- The adaptive bounded parser parsed 5,128 of 5,239 premise formulas (97.88%); it recorded 111 failures across syntax/parenthesis forms. Only 68 rows have all premises inside the restricted Horn form (False 11, True 32, Unknown 25). These exploratory counts do not pass the advance gate and do not establish the intended task's support set.
- Source is train-only. No validation/test payload or examples were accessed.

## Reproduction

From the repository root:

```bash
python3 scripts/audit_r38_folio_train.py --download
(cd results/folio_candidate_audit_20261205_r1 && sha256sum -c SHA256SUMS)
```

The script writes its profile and checksum manifest to this archive. It exits nonzero when the parser cannot fully validate the train premise formulas. To reproduce from the already archived source, omit `--download`.

## Primary paper notes

Han et al. (2024), Appendix E, pp. 22029–22030 lists `¬`, `∧`, `∨`, `→`, `∀`, `∃`, and equality, and notes n-place predicates, with one- and two-place predicates sufficient for most formulas. Appendix G says the authors wrote a conversion parser for the inference engine. These are source claims; this audit's parser is an independently implemented conservative screen, not the authors' converter.

## Record status

The initial code expected a `conclusion-FOL` field, contrary to the retrieved schema. That failed run is preserved in git history; the corrected audit no longer labels the NL `conclusion` as FOL. Parser revisions and current partial coverage are preserved in the script and `profile.json`; the final parser/coverage summary is post-access and exploratory. No validation data or validation-driven tuning occurred.
