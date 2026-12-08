# RAMS 1.0c metadata-only preflight — 2026-12-08

Status: **PASS registered split/key/source-URL gates; H1/H2/H3 NOT_RUN.** No annotation fields, gold argument links, event type labels, ontology rows or sample examples were inspected. The `sentences` field was accessed only to count tokenized words and maximum record length; no tokens, URLs or row IDs were emitted or retained. Test labels remain unopened.

## H / T / D / C / U

- **H:** The official 1.0c split has unique record keys, valid source URLs, internal split consistency and source-document URL groups disjoint across train/dev/test, sufficient for the preregistered source-cluster analysis.
- **T:** Stream the official tar members without extracting JSONL files. A committed scanner reads only `doc_key`, `split`, `source_url`, and token-list lengths; all other JSON subtrees, including all labels, are structurally skipped. Retain aggregate counts only.
- **D:** Pass if document keys are unique; required source URLs exist; the embedded split matches its file; no exact source URL appears across official splits; and source group counts align with the paper. Also identify any input-length condition that triggers a preregistered amendment.
- **C:** Exact URL equality does not detect source-article near-duplicates, syndicated article revisions, or semantic leakage. Whitespace token count is not WordPiece count and does not establish tokenizer coverage.
- **U:** No role/argument annotations, candidate-link coverage, WordPiece counts, model, or predictions were accessed. URL groups may contain multiple event records from the same source article, which is why row-independent resampling is not used.

## Results

| Split | Event records | Unique source URL groups | Tokenized sentences | Whitespace tokens |
|---|---:|---:|---:|---:|
| Train | 7,329 | 3,194 | 35,535 | 983,340 |
| Dev | 924 | 399 | 4,456 | 119,601 |
| Test | 871 | 400 | 4,245 | 115,681 |
| Total | 9,124 | 3,993 | 44,236 | 1,218,622 |

Additional gates: duplicate `doc_key` rows 0; missing/blank `source_url` 0; embedded split mismatch 0; exact source URL groups spanning multiple splits 0. There are 1,999 repeated source URL groups within splits, comprising 5,131 additional event rows after each group's first row. These are clustered together for uncertainty calculations. The split group counts reproduce the paper's 3,194/399/400 document allocation; event row counts differ because a source document contributes multiple annotated event records.

Three records exceed 512 whitespace tokens; the longest has 543. This triggers the preregistered no-truncation stop condition, so [Amendment 002](../../research/RAMS_H1_PREREGISTRATION_AMENDMENT_002_20261208.md) was committed before any fit. The amended MiniLM path encodes the entire context through overlapping 510-WordPiece windows with aligned state aggregation. Exact WordPiece lengths and candidate/link coverage remain pre-fit gates.

**Decision:** metadata/source-group gates `PASS`. No label-based modeling or H1 evidence exists. It is safe to proceed only to tokenizer-length preflight and the registered train-only gold-span candidate-coverage audit; dev remains closed for candidate changes and test annotations remain unopened until the registered final evaluation.

## Reproduction and provenance

- Source: official [RAMS project/data page](https://nlp.jhu.edu/rams/), package `RAMS_1.0c.tar.gz`.
- Archive SHA-256: `cbcbec6759d520afe565d065c8086925120a42609bd0ad8ed7f49f0ccd68b54`.
- Metadata scanner: [`scripts/audit_rams_archive_metadata.py`](../../scripts/audit_rams_archive_metadata.py). It has a synthetic self-test ensuring unrelated annotation subtrees are skipped.
- Command: `python scripts/audit_rams_archive_metadata.py /path/to/RAMS_1.0c.tar.gz`.
- Scanner self-test command: `python scripts/audit_rams_archive_metadata.py --self-test` → `PASS: metadata scanner reads allowed keys and skips annotation subtrees`.
- Environment: Python 3.12.14, 5 visible AMD EPYC 9V74 vCPUs, 17 GiB RAM, no GPU. Full scan completed in under one second.
- Data files were read only as a gzip stream from `/tmp/RAMS_1.0c.tar.gz`; no raw JSONL file was extracted into the repository. This report contains aggregate metadata only.
