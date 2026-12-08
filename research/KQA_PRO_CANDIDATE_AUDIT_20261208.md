# KQA Pro Candidate Audit (2026-12-08)

## Decision

**HISTORICAL DECISION: ADVANCE TO PREREGISTRATION. CURRENT GATE: `NOT_RUN_SOURCE_UNAVAILABLE`.** KQA Pro is a source-grounded candidate for a semantic-parsing-to-symbolic-execution study. Its original paper supplies natural-language questions paired with executable KoPL programs and SPARQL, and a first-party baseline repository provides a local rule-based KoPL executor. The first-party README-linked archive now returns an HTML Seafile “Link does not exist” page, and the official homepage returns 404. A first-party issue comment only points to a third-party Hugging Face mirror, excluded by protocol. No dataset archive or question/label/KB payload was downloaded or read. The engine license discrepancy and source identity check are recorded in [R103 Amendment 001](R103_KQA_PRO_FEASIBILITY_AMENDMENT_001_20261208.md). This is a transport/provenance blocker, not a finding that the benchmark or architecture is infeasible.

This is not evidence that KoPL is historically equivalent to FAUSTUS or marker passing. It is a candidate workload for testing whether modern learned representations can feed a lightweight, explicit symbolic execution mechanism on compositional knowledge-base questions.

## Sources and facts

1. Cao et al., “KQA Pro: A Dataset with Explicit Compositional Programs for Complex Question Answering over Knowledge Base,” ACL 2022, pp. 6101–6119. DOI: [10.18653/v1/2022.acl-long.422](https://doi.org/10.18653/v1/2022.acl-long.422); paper: <https://aclanthology.org/2022.acl-long.422/>; arXiv: <https://arxiv.org/abs/2007.03875>.
   - The paper defines KoPL as compositional functions over a KB and reports 27 functions for item manipulation, logical operations, and query types (§3.2).
   - It reports 117,970 questions with paired KoPL programs and SPARQL (§1, §4).
   - The paper's benchmark split is a random 8:1:1 split (94,376/11,797/11,797; §5.1), so its standard test is not a fresh template- or program-disjoint confirmation set for this project.
   - The paper notes that models struggle with comparison and unseen test answers (§1/§5); this cautions against treating aggregate answer accuracy as a sufficient compositionality measure.
2. First-party baseline repository: <https://github.com/shijx12/KQAPro_Baselines> at default branch `master` (repository license metadata: MIT; source code `LICENSE`). Its README says the KQA Pro dataset is CC BY-SA 4.0 and links the original dataset archive. This is an explicit author-repository grant statement, not an independent legal opinion; record exact archive provenance and retain attribution/share-alike terms for any reusable derived artifact.
3. The baseline repository has two distinct program-parser routes. `Program/parser.py` is a two-layer GRU parser with dot-product attention over question states; `Program/executor_rule.py` is a local symbolic KoPL executor that derives dependencies from the function sequence. `Program/readme.md` requires GloVe 840B 300d vectors; the official Stanford GloVe page states pre-trained vectors are PDDL 1.0 (public-domain dedication and license). `Bart_Program/` uses BART-base and `kopl==0.0.5`'s `KoPLEngine` for execution. `Bart_Program/README.md` lists PyTorch 1.12.0 and Transformers 4.16.2; the current environment has CPU PyTorch 2.6.0 and Transformers 4.46.3, so exact reproduction is not turnkey. Its training script defaults to 25 epochs and hard-codes `seed_everything(666)` despite exposing a seed argument. Any new run must use a corrected, auditable launcher and cannot be described as an exact reproduction of the published baseline. The author-provided fine-tuned checkpoint is excluded because it was trained on the original random split. The first-party THU-KEG/KoPL repo reports MIT; Hugging Face's `facebook/bart-base` revision `aadd2ab0ae0c8268c7c9693540e9904811f36177` declares Apache-2.0 and is a possible clean pretrained initialization.

## Fit to the research questions

- **H1 candidate:** hold the local KoPL executor fixed and compare A (legacy lexical/handwritten program construction), B (modern learned text-to-program representation), and C (distilled or structurally transformed representation). Gold KoPL programs are an oracle diagnostic O, not a practical result.
- **H2 candidate:** compare the same learned readout with a full neural QA/program baseline, counting input encoder, program decoder, validation, executor, and answer formatting. A symbolic executor alone is not end-to-end.
- **H3 candidate:** compare local KoPL execution with a deliberately simple, adequately trained lightweight neural program-to-answer model on identical parsed programs/KB state. Since the executor consumes symbolic programs and a KB, the comparator must receive a matched encoding of both; otherwise the architecture comparison is invalid.
- **Not established:** historical failure of FAUSTUS, historical cause, general language understanding, out-of-domain real-world QA, or an overall efficiency win.

## Necessary design gates before payload access

1. Freeze one deterministic grouped split using only training-side metadata. Do not report the paper's random test as independent confirmation. A possible split key is a canonical KoPL program-shape fingerprint with entity/value names replaced by type placeholders, grouping near-identical shapes together; verify that the disjoint subset retains enough examples and covers the registered function/depth strata before fitting. Freeze a separate, never-tuned confirmation group set.
2. Prevent leakage from question paraphrases, template/shape siblings, entities, and answer strings. Record overlap diagnostics before evaluation and preserve a sealed confirmation split.
3. Specify a train-only direct feature baseline and a small neural parser/reader baseline, with adequacy gates. Do not count teacher-provided gold programs as achieved natural-language performance.
4. Benchmark whole execution paths on one pinned host and backend: text tokenization/encoder, program decoding or parsing, validity checks, KB loading/indexing (report both amortized and per-query costs), symbolic execution, answer formatting; report CPU time, wall latency, throughput, peak RSS, stored model/index bytes, and answer accuracy. Record offline compilation/distillation separately.
5. Use at least three seeds for learned routes and cluster-bootstrap uncertainty over the frozen confirmation groups. Report program exact match, answer accuracy, per-function/depth accuracy, and invalid-program rate. Mark stages `NOT_RUN` until performed.
6. The original baseline repository's CC BY-SA data statement and MIT code license were observed in first-party source. Before retaining derived question text or labels in this repository, minimize stored data to non-reconstructive aggregates/predictions and preserve the dataset attribution; verify the downloadable archive's own license/README and provenance before use. Do not upload source payloads.

## Falsifiable next-cycle sketch (superseded by R103 preregistration 001)

- **H1:** On a frozen program-shape-disjoint development set, a trained text-to-KoPL representation executed by the fixed rule engine improves answer accuracy over a lexical/handbuilt route, while O verifies the executor ceiling.
- **H2:** On untouched grouped confirmation, a compact attention-free parser plus KoPL execution stays within the predeclared answer-accuracy margin of the matched neural QA teacher and reduces complete-path CPU cost by at least 2x.
- **H3:** On the same program/KB inputs, rule execution beats an adequate compact neural program executor on full-path latency or memory without losing correctness. A failure of the neural adequacy gate is `NOT_RUN`, not a pass for KoPL.
- **Minimum test:** verify executor parity on source-described fixtures, compute only training-side split/shape counts and label coverage, then run the frozen development adequacy gate. Do not open confirmation labels until code, split, seeds, and decision thresholds are locked.
- **Alternative explanations:** leakage through entity names, program-shape frequency, answer vocabulary, or question templates; imbalance in operation/depth; the KB index dominating runtime; artifact-specific executor optimizations; neural comparator underfitting; differences in preprocessing/backend.
- **Uncertainty:** dataset license/archive terms, achievable train/dev/test coverage after grouped split, availability of pretrained weights, local runtime reproducibility, and whether question-generation artifacts expose shortcuts remain unresolved.

## Next action

The next data and compute feasibility stage is **not currently executable**. R103 preregistration 001 remains frozen; the later observed official-source outage and KoPL provenance discrepancy are recorded in [Amendment 001](R103_KQA_PRO_FEASIBILITY_AMENDMENT_001_20261208.md) and the [attempt archive](../results/kqa_pro_r103_gate_20261208_r1/README.md). Resume its source/rights gate only after an author-controlled data route is restored and the chosen executor's exact source and license can be verified. Do not open any mirror or infer dataset feasibility from paper-reported results.
