# R1 HotpotQA supporting-document retrieval pilot

Status: **protocol frozen before data retrieval/evaluation; NOT_RUN** (2026-12-03). This is an exploratory public-benchmark pilot, not a blind confirmation. Dataset provenance and scope are recorded in [the candidate audit](R1_HOTPOTQA_DATASET_AUDIT.md).

## H/T/D/C/U

- **H (narrow H3):** On HotpotQA distractor-setting bridge questions with exactly two distinct gold supporting document titles, a query-seeded title-link marker ranker identifies the two support documents more accurately than BM25 over the same ten supplied paragraphs, without increasing end-to-end batch-1 CPU latency. This tests one evidence-routing slice only.
- **T (minimum test):** Use the official labeled `hotpot_dev_distractor_v1.json`. Filter to `type == "bridge"` and exactly two distinct titles in `supporting_facts`. Inputs are only each question and its ten provided `(title, sentences)` contexts. Build the graph anew per question. No labels, answer strings, or supporting-fact fields enter either method. No training or model fitting occurs.
- **A:** BM25 ranks the ten context documents by the question text. Tokenization is lowercase Unicode word tokens; `k1=1.2`, `b=0.75`; ties use original context order. Return the top two titles.
- **B:** Normalize titles and question text with Unicode NFKC, case-fold, and whitespace normalization. Match context titles as contiguous token sequences in the question to seed page nodes. For each context paragraph, add a directed edge to another context title when that title's normalized token sequence occurs in any of its sentences. Propagate each seed marker over outgoing edges to depth 2; a candidate page's score is the number of distinct seeds reaching it, then the sum of shortest distances, then original context order. Return the top two titles. If no title is seeded, return the first two contexts and record the seed miss.
- **O:** Gold support titles, diagnostic oracle only; never presented as deployable performance.
- **D:** **PASS** only if B's paired exact two-title accuracy exceeds A by at least 2 percentage points and the paired example-bootstrap 95% interval excludes zero, while B's median end-to-end batch-1 latency is no greater than A's. **FAIL** if the interval's upper bound is below +2 pp or B is slower with no qualifying accuracy gain; otherwise **UNCERTAIN**. If fewer than 500 eligible bridge examples are present or required labels are missing, mark **NOT_RUN** and document why. H1/H2 are explicitly **NOT_TESTED**.
- **C:** Exact title matching may miss aliases or ambiguously match titles; BM25 may exploit lexical overlap better; the public development split and its labels have been viewed in prior research; ten-paragraph contexts constrain the candidate set; marker depth and title matching may be aligned to this benchmark. Different operation counts are not comparable units.
- **U:** This measures document-title retrieval, not answer generation, sentence-level proof quality, relation extraction, full-wiki search, learned representation improvement, deployment cost against a large teacher, or historical causation. One public split and deterministic methods do not provide seed variation; uncertainty is conditional on example resampling. The pilot cannot establish broad H3.

## Measurement and archive rules

Use one CPU process, Python standard library implementations, fixed thread count 1, batch size 1, and the same input objects for both methods. Include question tokenization/title matching, per-query graph or BM25 construction, ranking, and output formatting in online latency. Report CPU model, core exposure, OS, Python version, warm-up and repeat procedure, p50/p95 latency, throughput, peak RSS, persistent index bytes, and method-specific operation counts. Do not equate phrase checks, BM25 token operations, and marker expansions.

The registered bootstrap uses 10,000 paired resamples of eligible questions, seed `314159`. Run each method in an interleaved order for at least five timing passes; report per-query paired latency ratios with a bootstrap interval. These timing observations are environment-specific and require matched code/runtime/hardware. No energy claim is planned.

Download only the official labeled development file after this plan is committed. Keep the licensed source payload outside the repository. Save source URL, retrieval timestamp, SHA-256, license/attribution, eligibility counts, raw per-question numeric predictions keyed by source ID and context index (no copied question/context text), summary, environment manifest, and checksums. Label derived prediction artifacts CC BY-SA 4.0 with attribution to Yang et al. and the HotpotQA homepage. Preserve all run directories; never overwrite a prior run.

## Source amendment (2026-12-03, before payload access)

The official CMU-hosted JSON URL in the HotpotQA repository returned HTTP 403 through this environment's proxy on a metadata-only HEAD request. To keep the protocol executable without changing its task or methods, use the dataset creator's Hugging Face repository [`hotpotqa/hotpot_qa`](https://huggingface.co/datasets/hotpotqa/hotpot_qa), pinned to repository revision `1908d6afbbead072334abe2965f91bd2709910ab`, file `distractor/validation-00000-of-00001.parquet`. The Hub metadata identifies the author as `hotpotqa`, the license as CC BY-SA 4.0, and the file as the distractor validation split. The public repository card was checked before accessing any rows. Record the retrieved artifact SHA-256; do not use an unpinned `main` revision. This is a source/mirror amendment only; all hypotheses, filters, methods, thresholds, and metrics above remain frozen.

## Resume procedure

1. Fetch only the pinned distractor validation Parquet file above and record its exact hash; do not fetch the processed full-Wikipedia corpus.
2. Validate JSON schema, unique IDs, ten contexts per record, support-title membership, and the eligible-sample threshold before scoring. Report counts without looking at model outputs.
3. Implement the two deterministic methods in a standalone script, freeze source hash and command, then run exactly once to a new output directory.
4. Independently recompute predictions and metrics from raw numeric outputs with a verifier; classify outcome PASS/FAIL/UNCERTAIN/NOT_RUN.
5. If results justify continuation, register a separate H1 study with an explicitly licensed offline learned entity/relation extractor and a held-out split before fitting. If no fitting local model is available under the compute budget, leave H1 NOT_RUN; do not substitute an unregistered teacher or paid API.
