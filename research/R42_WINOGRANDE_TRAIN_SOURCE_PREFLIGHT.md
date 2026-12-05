# R42 WinoGrande v1.1 train-only source/schema preflight

Status: **PREREGISTERED BEFORE FETCHING TRAIN MEMBER PAYLOADS.** This is a non-model, train-only release audit. No dev/test file bytes, rows, or labels may be requested, cached, decoded, or inspected. Candidate source: official AI2/AllenAI archive `https://storage.googleapis.com/ai2-mosaic/public/winogrande/winogrande_1.1.zip`, expected size 3,395,492 bytes, ETag `0b094021c14b2141eacfdc8e7bf96f03`, package version 1.1. The packaged README states dataset license CC BY 2.0. Official source README lists debiased train and labels, dev and labels, and test without labels.

## Provenance note about prior metadata requests

During R41's first ZIP-directory inspection, a 120,000-byte suffix range was broader than necessary. Using the subsequently retrieved central directory, it overlaps 111,994 compressed bytes at the end of `train_debiased.jsonl`, 862 bytes of `eval.py`, and 4,733 bytes of `train_xl-labels.lst`. Those partial compressed/training/code bytes were not decompressed, decoded, or parsed. The range does **not** overlap the `dev.jsonl`, `dev-labels.lst`, or `test.jsonl` compressed members. This accidental overfetch is preserved; R42 uses exact EOCD/central-directory ranges and requests only the two named debiased training members. No validation or test content has been accessed.

## H/T/D/C/U

- **H:** The official v1.1 `train_debiased.jsonl` and `train_debiased-labels.lst` form a valid, alignable, non-empty train source with consistent IDs, supported schema, binary labels, and no malformed/duplicate-key rows. This checks release/data usability only; it says nothing about model quality or a FAUSTUS graph mapping.
- **T:** Retrieve the 22-byte EOCD at the known official archive offset and the exact central-directory range; identify only `winogrande_1.1/train_debiased.jsonl` and `winogrande_1.1/train_debiased-labels.lst`; issue exact HTTP Range requests for those members only; validate response ranges, ETag, declared sizes, compression, and ZIP CRCs; compute SHA-256 over the uncompressed train members; parse JSONL/labels in memory and output aggregate schema/quality statistics only. Do not save source rows. Do not request dev/test member payloads.
- **D:** PASS source usability if both exact requested members match their official central-directory sizes/CRCs, the JSON and label counts match the paper's 9,248 examples, all rows are valid and consistently keyed, all labels are exactly `{1,2}`, and any inline answer field exactly agrees with the separate label list. Otherwise mark FAIL/UNCERTAIN and preserve the profile/traceback. Candidate adoption remains a separate decision requiring a defensible graph-schema and baseline plan.
- **C:** The official archive can be changed while retaining a URL; ETag/size checks may not prove author identity. JSON schema may be incomplete for graph construction. Apparent duplicates and labels may be version-specific. Since no dev/test is read, this preflight cannot establish generalization or leaderboard comparability.
- **U:** Dataset construction/licensing provenance beyond the v1.1 README; whether answer labels are repeated inline; entity/coreference/semantic-role structure recoverable from released fields; test benchmark contamination in a future teacher; and source/graph coverage.

## Exact network boundary

The script is `scripts/audit_winogrande_train_source.py`. It records every HTTP byte range in output. Allowed ranges are (a) EOCD bytes 3,395,470–3,395,491, (b) central directory bytes 3,393,309–3,395,469, (c) 30-byte local headers for the two target training files only, and (d) their exact compressed member payload intervals. It must assert that all payload requests are for the two named train members and that returned `Content-Range` and ETag match. The script must not fetch the archive as a whole or extract the archive through a generic ZIP library.

Before running, commit this plan and the script, then record the source URLs, commands, environment, script digest, exact requested ranges, response headers, train-member SHA-256, row counts, schema, duplicate/label summaries, and a checksum manifest. Do not tune any model or access a benchmark evaluation split in this preflight.

## Attempt 001 correction amendment

The first frozen invocation fetched only the two approved train members and failed in duplicate normalization after parsing the rows in memory (`AttributeError` because a tuple was case-folded). It produced no output profile and wrote no source rows. The exact command/error and original script SHA-256 `bc75f53d02cca72163222cd76ee23cc1aa261a37dad7a0e3fbb33c9360dd1528` are preserved in `results/winogrande_train_source_preflight_20261205_r1/attempt_001/README.md`. A one-line aggregation correction joins the three text strings before case-folding; the corrected runner is committed separately before rerun. The failure did not read any dev/test bytes, and the corrected run remains train-only.
