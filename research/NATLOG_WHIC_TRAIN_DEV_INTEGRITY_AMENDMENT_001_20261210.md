# WHiC train/dev integrity gate amendment 001

Date: 2026-12-10. Status before run: **PREREGISTERED TRAIN/DEV-ONLY FORMAT AND LEAKAGE AUDIT; TEST UNTOUCHED; NO MODEL FIT.**

## Frozen source binding

Use only the pinned author repository `yogarshi/WHiC` at commit `d3847c4009874017b39680d942755ebfcd0f6965`. The tree metadata previously recorded the following exact Git blob object IDs and byte lengths:

| file | bytes | Git blob object ID |
|---|---:|---|
| `data/train.tsv` | 1,521,231 | `a504076cb1a35cebac32ea11bf6bd2984c58bb91` |
| `data/dev.tsv` | 162,799 | `218291676128b058fb5553a89cb4e78d9274d597` |
| `data/test.tsv` | 538,693 | `a9dd732235283264736cb91349d76cdfab85a4b6` |

The repository declares CC BY-SA 4.0. This amendment permits retrieval and reading of **train.tsv and dev.tsv only** to verify these hashes, validate the frozen schema, count target eligibility, and audit pair-group overlap between the two partitions. Do not request, download, open, hash, parse, or otherwise access `test.tsv` in this run. Keep raw source files outside Git and report only aggregate counts/hashes. Preserve attribution and license notices in research reports.

## H / T / D / C / U

- **H:** The pinned train/dev files conform to the source-grounded five-field schema and contain no malformed labels/rows; common exact-target eligibility and unordered lexical-pair grouping can be computed without evaluating any model.
- **T:** Download only the two bound files; verify byte size, Git blob SHA-1, and SHA-256. Strictly parse every row as exactly five TSV fields in order `context_left,target_left,context_right,target_right,label`; labels must be literal `0` or `1`; no header inference, repair, trimming or retokenization. Compute all-row label counts, exact-unique whitespace-token target counts, and unordered pair-group overlap across train/dev. Define pair key as the lexicographically sorted pair of case-folded stored target strings (do not lemmatize). If any key appears in both partitions, exclude every row with that key from both partitions before feature eligibility. Then require exactly one target-token occurrence in each context; exclude ineligible rows from all A/B/C before fitting. Save only counts and hashes; source rows remain in `/tmp`.
- **D:** `PASS_TRAIN_DEV_INTEGRITY_ONLY` requires exact expected blob IDs/sizes, exact five-field parsing of all lines, binary labels only, no parser exceptions, and complete aggregate exclusion accounting. A malformed row or source mismatch fails closed; stop before fitting. This audit does not validate actual model quality, POS coverage, test leakage, or route coverage.
- **C:** The primary paper reports pair-disjoint partitions, but author wording and our unordered key may differ. This audit removes train/dev overlap only; test is deliberately unopened and cannot be declared leakage-free. Pair-string normalization does not merge morphological variants.
- **U:** No test rows, training, development tuning, model output, H1/H2/H3 accuracy, FraCaS run, efficiency result or historical-cause evidence.

This is the first train/dev payload authorization in the current cycle; test remains sealed. Keep exact raw files outside the repository and delete neither failed audit artifacts nor registered results. Overall objective remains **ACTIVE / NOT COMPLETE**.
