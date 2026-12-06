# WinoGrande v1.1 debiased train-source preflight

**PASS, train-source usability only.** This is a source/schema audit; no model was trained, no dev/test bytes were requested, and no H1/H2/H3 or performance claim is made. R41's candidate remains conditional on a defensible semantic-graph schema and an adequate-lightweight-baseline plan.

## Source and rights

Official AI2 archive: `https://storage.googleapis.com/ai2-mosaic/public/winogrande/winogrande_1.1.zip`; size 3,395,492 bytes; ETag `"0b094021c14b2141eacfdc8e7bf96f03"`. The archive's versioned README identifies WinoGrande 1.1 dated 2020-09-16 and dataset license **CC BY 2.0**. The official repository describes code as Apache-2.0 and dataset as CC-BY; the packaged v1.1 README resolves the dataset license version. Train member SHA-256 values below are hashes of uncompressed payload bytes.

The range script validated response status, exact `Content-Range`, ETag, central-directory metadata, uncompressed sizes, and ZIP CRC32. It fetched only the EOCD/central directory and the exact `train_debiased.jsonl` and `train_debiased-labels.lst` member ranges. `profile.json` logs every byte range. Dev and test file payloads were never requested, decoded, or evaluated. R41's earlier broad directory-inspection range had unintentionally included a partial compressed suffix of the train JSONL, plus code/training-label bytes; those bytes were not decompressed or parsed. The earlier range did not overlap dev or test payloads; see the R42 plan's provenance note.

## Train-only results

- 9,248 JSONL questions and 9,248 separate labels, matching the paper's debiased train count.
- Schema is consistently `{answer, option1, option2, qID, sentence}`; 9,248 unique IDs; each sentence has exactly one blank.
- Inline `answer` matches the separate labels on every row. Labels are balanced: `1` = 4,654; `2` = 4,594. No required fields are empty.
- Two duplicate normalized sentence/options groups (two excess rows, each group of size two). No duplicate group has a different correct option text; no group is caused by option order reversal. These rows are retained; no silent deduplication was performed.
- Uncompressed train SHA-256: `train_debiased.jsonl` `c6d40c05ee57ee9ca6c101afd6429b134b779e10bfaf2c3b89109d5f8ea75b89`; `train_debiased-labels.lst` `7c0c139a0c9b738b0057f0430af285cced0ddeb38bd604261fd98bdee40da99f`.

The initial preregistered invocation failed during duplicate-signature normalization after reading the approved train members into memory; it wrote no examples or profile. The error and original script digest are preserved in [`attempt_001`](attempt_001/README.md). The corrected run and an additive aggregate-only duplicate diagnostic are separately recorded in [`profile.json`](profile.json) and [`duplicate_audit.json`](duplicate_audit.json).

## Reproduction

From repository root, Python 3 standard library is sufficient; network access is required:

```bash
python scripts/audit_winogrande_train_source.py --output results/winogrande_train_source_preflight_20261205_r1/profile.json
python scripts/audit_winogrande_train_duplicates.py --output results/winogrande_train_source_preflight_20261205_r1/duplicate_audit.json
(cd results/winogrande_train_source_preflight_20261205_r1 && sha256sum -c SHA256SUMS)
```

Both commands contact only the pinned official archive and enforce the R42 member/range boundary. The frozen preflight protocol is [`R42_WINOGRANDE_TRAIN_SOURCE_PREFLIGHT.md`](../../research/R42_WINOGRANDE_TRAIN_SOURCE_PREFLIGHT.md); the primary-literature candidate audit is [`R41_WINOGRANDE_MARKER_PASSING_CANDIDATE_AUDIT.md`](../../research/R41_WINOGRANDE_MARKER_PASSING_CANDIDATE_AUDIT.md).

## Decision and next step

The official source is licensed and structurally usable as a binary pronoun-resolution train set. It does not provide gold semantic graphs or inference paths. Before dev access, the next work is a train-only graph-schema feasibility design: specify which released fields map to FAUSTUS/KODIAK concepts, syntactic edges, semantic-role edges and commonsense edges; identify whether any gold signal exists; and establish parser/knowledge-source licenses and complete serving-cost boundaries. If this mapping requires inventing labels or an unbounded external KB, park the FAUSTUS pairing or relabel it as a new generic marker-passing study. The test set remains untouched and the overall research objective remains active.
