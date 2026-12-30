# WHiC source-schema audit and payload gate amendment

Date: 2026-12-10. Status: **SOURCE AUDIT COMPLETE; DATA PAYLOAD NOT ACCESSED; MODEL FIT NOT RUN.**

## H / T / D / C / U

- **H:** The pinned WHiC author repository and primary paper jointly support a five-field physical TSV row containing two contexts, two target words, and a binary lexical-entailment label, despite the repository README's incorrect statement that the file has four columns.
- **T:** Compare only the pinned repository README and the primary paper, without opening train/dev/test rows. Bind the exact repository revision, README digest, paper citation/section and local paper digest. Freeze a strict parser and target-location policy before payload access.
- **D:** Source gate passes only if the physical field inventory and conceptual task definition can be reconciled without guessing labels or columns. Any TSV row that is not exactly five tab-separated fields with label `0` or `1` will invalidate the proposed loader and stop before fitting; no automatic header inference or repair is allowed.
- **C:** The README's “4 columns” phrase might describe the four input tuple fields and omit the separately listed label, rather than the physical serialized field count. This resolves the apparent discrepancy but does not verify the actual TSV bytes.
- **U:** We have not verified physical files, header presence, escaping, row counts, target occurrence counts, POS distribution, train/dev/test duplicate or reverse-pair leakage, or rights compatibility beyond the README declaration. No historical failure-cause claim follows.

## Primary-source record

The pinned WHiC repository revision is `d3847c4009874017b39680d942755ebfcd0f6965`. Its README is 1,528 bytes, SHA-256 `828b27a339ec77bd8626daaed3cbad09c396e723bc5e70d93b4c50f30956e882`. It says the data use a tab-separated format with “4 columns,” then lists (in physical order) `c_l` left context, `w_l` left word, `c_r` right context, `w_r` right word, and an entailment label (`0` false, `1` true). It also says examples are already tokenized and lowercased, and declares CC BY-SA 4.0.

Vyas & Carpuat (2017), *Detecting Asymmetric Semantic Relations in Context: A Case-Study on Hypernymy Detection*, DOI [10.18653/v1/S17-1004](https://doi.org/10.18653/v1/S17-1004), §2.1 defines each conceptual example as the four-tuple `(w_l,w_r,c_l,c_r)` and separately states the positive-label condition `w_l ⇒ w_r`. §2 distinguishes this contextual word relation from sentence-pair textual entailment. The locally reviewed PDF is 212,141 bytes, SHA-256 `52ae622ffebb9a5612b2c1e7ddfa6a5c3fe5afd6848c7bb2b09dfde4eeff749e`. §2.3 describes WordNet-synset/example-based generation and negative construction. Neither the README's field inventory nor the task definition supplies POS labels.

Therefore the protocol will treat the README's enumerated order as the candidate physical format, while preserving the four-tuple as a conceptual order and the binary label as a separate fifth field. This is a **provisional source-grounded interpretation**, not a claim that the actual files have been checked.

## Frozen rules before any payload access

1. The loader expects exactly five physical TSV fields in this order: `context_left`, `target_left`, `context_right`, `target_right`, `label`. No header is assumed, guessed, skipped, or auto-detected. Every row must contain exactly five fields and label exactly `0` or `1`; a violation stops the run before fitting and is archived as a loader failure. Do not trim, retokenize, lowercase, normalize, or repair source strings.
2. To extract target-in-context features, require exactly one whitespace-token equal to the stored target string in each context. Missing or repeated exact targets are ineligible for feature fitting/scoring. For train/dev, exclude such an example from **all A/B/C arms** and record aggregate counts before fitting. For the held-out WHiC test, freeze an all-row denominator: a feature extraction failure scores incorrect in every arm and is separately reported. No substring match or parser-based target guess is allowed. This follows the source's already-tokenized/lowercased convention while avoiding post-hoc target selection.
3. WHiC provides no POS column. For A's noun-only WordNet route, use the pinned parser's POS tag for each unique target occurrence and permit the WordNet noun provider only when both targets are tagged `NOUN`. For any other POS or parser failure, A returns the same registered abstention/unsupported state and receives an incorrect score; do not infer POS from WordNet coverage or silently map to a noun. B/C may process all uniquely located targets. Report per-arm eligible coverage and common-coverage accuracy separately; the primary all-row score counts unsupported predictions as incorrect.
4. The development protocol may choose only parameters from the predeclared grid and must not alter parsing, eligibility, POS routing, or denominators after row inspection. Before any test rows are opened, hash and freeze code, features, thresholds, seeds, and all test scoring rules.
5. Before even train/dev payload access, commit this amendment, finalize exact split/blob hashes and licenses, and preregister a duplicate/reversed-pair leakage audit. Keep test sealed. This amendment alone does not authorize opening any dataset rows.

## Consequence for the active H1 draft

The draft's phrase “WHiC's four-tuples” refers to the four conceptual input fields, not four physical TSV columns. Its physical loader order and POS assumptions were underspecified. Amend it prospectively before proceeding; do not edit this audit after payload access. The source gate does not cure the draft's other open issues: historical NatLog is not reproduced, WHiC-to-FraCaS transfer is uncertain, the 75 public FraCaS items are exploratory, and the current engine supports only one content-word substitution at selected monotone scopes.

Overall research objective remains **ACTIVE / NOT COMPLETE**.
