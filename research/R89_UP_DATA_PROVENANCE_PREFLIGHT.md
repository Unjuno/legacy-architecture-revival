# R89 amendment 001: licensed content provenance preflight

Date: 2026-12-07. Status: **preflight only; no training, fitting, test scoring, or use of semantic-role labels.** The candidate repository's dedicated `LICENSE` points to CDLA Sharing 1.0, which permits use/modification and states that publication of results is unrestricted. Tatoeba's official bulk-download page says sentence exports are CC BY 2.0 FR, but its Terms of Use also allow sentence-specific compatible licenses. We therefore inspect only source sentence text/IDs/license/owner metadata before any modeling.

## H, T, D, C, U

**H:** Every project corpus sentence can be mapped to one or more public Tatoeba source IDs with a recoverable CC BY 2.0 FR or CC0 1.0 license and contributor attribution; normalized duplicate strings can be grouped without reading role labels.

**T:** From the repository file pinned by Git commit and blob OID, parse only `# text` comments and ignore all token rows/annotation columns. For each unique NFC/casefold/whitespace-normalized sentence, query official Tatoeba `/unstable/sentences` with the exact phrase and language `vie`; group up to 12 phrases per API query using its Manticore OR operator, and recursively halve saturated batches or HTTP 414s. A two-phrase contract probe returned both source candidates. Compare returned sentence text locally by exact normalized text and by punctuation-insensitive normalized text; retain only public ID, language, license, owner, approval flag, match mode, and a SHA-256 of the dataset sentence text. Never store or print sentence text in the result archive. Do not fetch sentence pages or audio. Do not compute label distributions or model outputs.

**D:** `PASS_PREFLIGHT` only if every corpus sentence has a source match with recoverable author and license, every match is approved and under CC BY 2.0 FR or CC0 1.0, and matching is unique by normalized sentence or every duplicate candidate has identical license and contributor attribution. Otherwise `UNCERTAIN_OR_FAIL` and park before modeling. This decision establishes only content provenance, not annotation quality or split adequacy.

**C:** Text normalization may merge distinct Tatoeba records; identical phrases can have several contributors/IDs; the publicly queryable dataset may have been altered between the UP snapshot and current Tatoeba; the UP file may not preserve source IDs; public terms and current per-sentence metadata may not prove the precise historical license at annotation time.

**U:** The current UP file has 378 `# text` records and no `sent_id`/`source` comment. A prior single-query contract probe and two-query OR-batch probe both returned Tatoeba metadata with one matching ID per queried sentence; punctuation differed while punctuation-stripped text matched. These probes are exploratory and excluded from the preflight summary. The protocol and initial single-query script were written before the bulk run; a checkpointed 25-record attempt was interrupted for efficiency and a batch/resume correction. No official data split exists; splitting and baseline adequacy remain unopened.

## Stop boundary

Do not train or score models during this preflight. If provenance passes, separately preregister a sentence-hash-grouped split and baseline-adequacy development gate before fitting. Keep test labels sealed. If IDs/rights cannot be recovered or the data are too small for a defensible independent evaluation, park the source. H1, H2, and H3 remain `NOT_RUN`.

## Label-blind schema observation (before bulk provenance lookup)

The pinned repository file is 209,134 bytes with Git blob SHA-1 `cec20b3e72b39cc6de186126950a721550cc7ee3` and SHA-256 `7815a23e8a8af14c2e1be873bbeb1c5ed881cd764431e69e4dc56bea25a5c21d`. Its `# global.columns` declaration lists ten columns: `ID`, `FORM`, `LEMMA`, `UPOS`, `XPOS`, `FEATS`, `HEAD`, `DEPREL`, `GOLD:PRED`, `GOLD:ARGHEADS`. There are 378 `# text` records and no `sent_id` or source-ID comment. The broader UP description includes argument spans, but this Vietnamese Gold file does not declare `GOLD:ARGSPANS`; its available semantic target is predicate sense plus argument-head roles. A separate width-only profile found 4,437 ten-field rows and one row with an extra empty trailing field. It did not inspect token values or labels. This format discrepancy is recorded for the later independent parser audit.

The initial per-sentence search attempt 001 is preserved as partial at [its archive](../results/up_gold_sentence_provenance_preflight_20261207_attempt001/README.md). It was stopped after saving 25/378 lookups because one HTTP query per item was inefficient. A two-phrase official Tatoeba API OR probe returned both expected source metadata records, so attempt 002 uses small bounded batches and resumes from the preserved checkpoint. This is a throughput correction; match rules and the provenance decision thresholds remain frozen.
