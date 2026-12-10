# R89 deviation record and issue-example containment

Date: 2026-12-07. **Post-access containment protocol, not a prospective preregistration.** While reviewing official repository metadata for annotation-method documentation, a GitHub API call returned issue bodies with sentence examples and token-level SRL annotations. This was an unplanned access to labeled examples before an R89 split existed. No corpus model or evaluation had been run, but R89 can no longer be described as fully label-blind. The issue examples must not be used for training, tuning, baseline development, or evaluation.

## Observed primary-source metadata

The official `GOLD_Vietnamese-Tatoeba` repository has two open, zero-comment issues created in May 2022: issue #1, “Missing ARGS:SPAN,” and issue #2, “Some errors in Gold_Vietnamese_Tatoeba data.” Issue #2 lists eight reported categories: missing AM-NEG roles, punctuation annotation, dependency errors, SRL text, missing column, incorrect translation, spelling, and missing roles. The exact issue examples and labels are intentionally not reproduced in this document or result archive. These are unadjudicated user reports; the current release must not be declared to contain the cited errors unless an exact artifact match is found.

## H, T, D, C, U

**H:** One or more sentence examples embedded in issue #2 exactly match sentence text in the current pinned 378-record corpus file; therefore those rows and their source-link components require quarantine from every future evaluation.

**T:** Re-fetch only the public issue #2 body and pinned licensed corpus file. Parse Markdown fenced code blocks; obtain example sentences from `# text =` lines, and reconstruct any example block that has only tab-separated token rows by joining its FORM fields. Compare using the already frozen strict and punctuation-insensitive normalizers. Output only issue number, category heading, hashed candidate sentence text, matched corpus text hashes, and match mode/count. Do not print or save raw issue text, sentence examples, tokens, or role annotations. Do not inspect any other corpus labels.

**D:** For every exact or punctuation-normalized match, quarantine that sentence hash and every corpus row in its R89 translation-link component from all fit, development, and confirmation uses. If any issue code example cannot be reconstructed or the source-file fingerprint differs, mark R89 evaluation readiness `UNCERTAIN` and do not create a split until an independent manual audit identifies a safe exclusion set. Zero exact matches would establish only that parsed issue examples are not exact strings in this snapshot; it does not validate the issue claims or clear paraphrase/translation leakage.

**C:** Issue examples may refer to an earlier file revision, illustrative corrections, or paraphrases. Token reconstruction can differ from the source `# text` string. Issue authors' reports have not been independently adjudicated. Excluding matches cannot validate remaining rows or guarantee a test set free from all publicly visible labels.

**U:** The issue API reports both issues open and zero comments as of retrieval. Corpus file at the pinned repository commit is unchanged from the provenance preflight. The exact overlap count has not yet been computed; no corpus split, model fitting, or performance evaluation exists.

## After the containment audit

Update the candidate audit and current status with exact limitations. If overlaps are found, preserve immutable exclusion hashes and keep their whole translation components out of held-out evaluation. Then separately preregister any source-group split and train-only baseline adequacy. If issue examples or annotation quality make a defensible holdout implausible, park R89. H1/H2/H3 remain `NOT_RUN`.
