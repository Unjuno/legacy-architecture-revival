# R59 FLDx2 train-only structure preflight

Status: **PREREGISTERED BEFORE LOCAL SPLIT-FILE ACCESS** (2026-12-05). This is a source/schema/coverage feasibility screen, not a predictive experiment. No validation or test data may be requested in this cycle.

## Question and scope

Can a bounded, independently implemented reader recover the released formal inputs, labels and proof traces from the official FLDx2 training file, with enough verified structural coverage to justify a later, separately preregistered proof-engine comparison?

The task is the synthetic formal deduction described by Morishita et al. (2024), not open-domain language understanding. The R58 source and rights decision is in [the candidate audit](R58_FLDX2_CANDIDATE_AUDIT.md).

## H/T/D/C/U

- **H:** The pinned official train split has a stable schema and a sufficiently large, internally aligned subset of formula/proof records for implementing a bounded classical inference comparison.
- **T:** Fetch only `data/train-00000-of-00001.parquet` from Hub revision `4ed4bc0dac57ebe4b34020070f29f8105d672e57`. The metadata-only Hub tree reports a 146,752,870-byte train shard with LFS SHA-256 `fd6c71ab50e05c0cc633cb8d7df3b03b9697d3e5afd0651b5460332e7fd2d429`; verify both before reading. Record source revision/path, retrieval timestamp, tool/runtime versions and CPU/RAM/disk context. Read all 100,000 training records for aggregate profiling only. Do not fetch validation or test. Do not train a model, evaluate a prediction, or select a benchmark threshold in this cycle.
- **Exposure exclusion:** The Hub viewer showed two abbreviated rows during R58, without split attribution: `("That blaring keenness happens.", "{B}")` and `("This bubbling Cheever does not occurs.", "¬{A}")`, in `(hypothesis, hypothesis_formula)` order. Exclude all matching rows from every use, report the count, and hash the normalized exclusion keys in the archive. Do not retain the displayed snippets as dataset content.
- **Profile fields:** row count; null/empty and duplicate counts; label counts; proof/non-proof counts; delimiter integrity for formulas/proof serializations; formula operator/quantifier counts; atom counts; proof-depth/step counts; consistency of `facts`/`facts_formula` IDs with translation-distractor counts; list-length alignment for proof fields; and the fraction within a predeclared bounded propositional fragment suitable for exact independent checking. Save aggregates only, no source sentences, formulas, IDs or predictions.
- **D:** `PREFLIGHT_PASS` only if 100,000 rows are read exactly once; required non-null core fields are ≥99.9%; delimiter integrity and proof-field list alignment are each ≥99.0%; fact-ID alignment against the declared translation-distractor count is ≥99.0%; the preview exclusion is applied; and at least 10,000 rows fall in the same bounded formal fragment while each answer label has at least 1,000 such rows. Otherwise record `PREFLIGHT_FAIL` or `UNCERTAIN`, preserve counts and hashes only, and do not access validation/test.
- **C:** The source paper's generator and released corpus share logic templates; train-only coverage does not establish held-out generalization or correctness of a new reasoner. The author syntax is a project-specific representation and may not map directly to a source-faithful FAUSTUS network.
- **U:** No modern representation, trained model, query answer, full classical proof search, H1/H2/H3, runtime efficiency, test-set result or historical-cause claim is measured.

## Data and rights

- Dataset: authors' `hitachi-nlp/FLDx2`, immutable revision `4ed4bc0dac57ebe4b34020070f29f8105d672e57`.
- File: train shard only, expected 100,000 rows; the metadata API reports 403,134,914 uncompressed bytes for train and 161,305,190 download bytes for all three splits. Record the actual shard size and hash; do not interpret aggregate dataset bytes as train-file size.
- Corpus terms: CC BY 4.0, as declared by the authors' linked `hitachi-nlp/FLD-corpus` repository, pinned in R58. Generator code is Apache-2.0 and is not the corpus license.
- No personal, secret, or non-redistributable content is expected because the task is synthetically generated; do not publish raw records in the preflight archive.

## Reproducibility and next decision

Commit the preflight runner and independent verifier before downloading the train shard. Save a manifest with source revision, exact file hash/size, row-count checks, aggregate JSON, environment and checksums. The verifier must reread the pinned train shard, independently recompute all aggregates without importing the profiler, and confirm that the two preview-key exclusions are applied. Any source mismatch, row mismatch, profile bug or verifier mismatch is **INVALID/NOT_RUN**, not a negative scientific result; preserve the attempt and correct only in a new archive.

After R59, if and only if its fixed gate passes, preregister H3 adequacy and the formal-input classical/neural comparison before opening official validation. Register H1/H2 separately; no validation/test access for them is implied by this preflight.

## Primary source

Morishita, T., Morio, G., Yamaguchi, A., & Sogawa, Y. (2024). “Enhancing Reasoning Capabilities of LLMs via Principled Synthetic Logic Corpus.” NeurIPS 2024, §3 and Appendix D.1–D.4. [Proceedings PDF](https://proceedings.neurips.cc/paper_files/paper/2024/file/8678da90126aa58326b2fc0254b33a8c-Paper-Conference.pdf); [arXiv:2411.12498](https://arxiv.org/abs/2411.12498).

## Execution record (2026-12-05)

The runner and independent verifier were committed as `89e28b0` before the train shard was fetched. The downloaded shard matches the frozen 146,752,870-byte size and SHA-256. The profile read all 100,000 rows exactly once, excluded two preview-matching rows, and independently audited with zero mismatches. Core-field non-null rates, delimiter integrity, proof-list alignment and fact-ID alignment were all 100%. The bounded propositional subset contains 5,776 rows, below the preregistered 10,000-row minimum; each of its three labels exceeds 1,000. Final decision: **PREFLIGHT_FAIL**, for the fixed bounded-subset size criterion only. Full aggregate report and verifier output: [R59 archive](../results/fldx2_train_preflight_20261205_r1/README.md). Validation/test remain unopened; H1/H2/H3 remain NOT_RUN.
