# R72 LogicBench candidate and provenance audit

Reviewed 2026-12-06. Status: **CONDITIONAL ADVANCE TO TRAIN-ONLY SCHEMA PREFLIGHT; NO DATA PAYLOAD READ.** The overall research goal remains active. This is metadata/provenance review only, not an H1/H2/H3 result.

## Primary source and task fit

Parmar et al. (2024), “LogicBench: Towards Systematic Evaluation of Logical Reasoning Ability of Large Language Models,” *Proceedings of ACL 2024*, pp. 13679–13707, DOI [10.18653/v1/2024.acl-long.739](https://doi.org/10.18653/v1/2024.acl-long.739), [ACL Anthology](https://aclanthology.org/2024.acl-long.739/), [arXiv:2404.15522](https://arxiv.org/abs/2404.15522). The paper defines a natural-language QA benchmark around 25 named inference patterns over propositional, first-order, and non-monotonic logics. Its abstract and task section describe the benchmark as a systematic LLM evaluation set and report that the evaluated LLMs struggle particularly with complex reasoning and negation. This source establishes task intent and reported observations; it does not establish that any classical architecture failed historically because it lacked representations.

The authors' repository README distinguishes `LogicBench(Aug)`, described as synthetically augmented training data, from `LogicBench(Eval)`, described as high-quality human-verified evaluation data. The documented BQA structure contains a rule/type label, axiom, contexts, questions, and answers; MCQA also has choices. The release is organized by reasoning-pattern names. The candidate is useful for assessing rule application, negation, and compact inference over controlled natural-language contexts. Because the benchmark often isolates a single inference pattern per context, it may not test long chains or broad open-domain semantics; that limitation must stay explicit.

## Provenance and rights

- Author repository: [`Mihir3009/LogicBench`](https://github.com/Mihir3009/LogicBench), default branch `main`, HEAD at review `c014153303c98de4d5f09d41c3a235cd869be5c8` (2024-05-02). The GitHub API tree has 170 entries, with augmentation and evaluation JSON paths under `data/`; no payload file was opened.
- The author README explicitly states **“Licence: MIT License”** for the LogicBench dataset release. The root `LICENSE` is MIT (copyright notice names Mihir, 2024) and accompanies the repository. This is materially clearer than the separate RuleTaker/ProofWriter ZIPs previously reviewed, which lack an explicit data grant. Preserve attribution and the MIT notice in derived artifacts.
- The ACL record gives the canonical paper DOI and publication metadata. The paper PDF's separate license is not treated as the dataset license.
- A Hugging Face mirror `cogint/LogicBench-v1.0`, revision `39b417f30d04870f87bde3c756000b813c27e872`, also marks the dataset MIT. Its card contains a split mapping error: both `test_bqa` and `test_mcqa` point at the MCQA directory. Do not rely on this mirror's split mapping. Use the author repository at the fixed commit for source inventory and future payload retrieval.
- Metadata endpoints read only: GitHub repository/commit/tree/license/README; Hugging Face repository API/card metadata; ACL Anthology page metadata. No examples, labels, answers, test bytes, or split payloads were accessed.

## Scientific fit and boundaries

| Question | Candidate fit / limitation |
|---|---|
| H1: representation with fixed mechanism | Compare a deterministic, source-grounded NL-to-structure baseline and a modern offline-derived representation while keeping one rule executor fixed. This is meaningful only where the underlying semantics and answer policy can be independently formalized. |
| H2: transfer to lightweight runtime | Train or distill a compact extractor on `Aug`, compile each new context/question into a small structure, and run an attention-free executor. The extractor, tokenization, context construction, rule selection, executor, and decoder for each new case belong in the serving path. |
| H3: classical vs lightweight modern baseline | Compare a complete, fixed classical executor with an adequate small MLP/linear model using identical NL inputs, labels, and split access. A neural comparator that misses frozen adequacy cannot create an H3 win. |
| Historical fit | The benchmark formalizes inference patterns suitable for rule engines, but it is not an evaluation of FAUSTUS, SHRUTI, or a historical implementation. Results would be contemporary, benchmark-specific evidence only. |
| Generalization | `Aug` is synthetic, while `Eval` is human-verified per the authors. Their pattern-wise or lexical overlap, group independence, sample size, and representativeness still require a train-only source audit. The benchmark's single-pattern design may simplify inference. |

## Candidate decision and next action

**Advance only to a train-only schema/provenance preflight.** Pin the author repository commit and enumerate files/sizes/hashes without touching evaluation payloads. Then read only `LogicBench(Aug)` files to establish actual train-schema integrity, pattern-specific counts, target/answer encoding, duplicate groups, rule-family and surface-template overlap, and whether a predeclared bounded logic fragment supports independently verified execution. Do not read `LogicBench(Eval)` at this stage; it is the only author-described human-verified evaluation set and must remain closed until the extractor, executors, lightweight comparator, H/T/D/C/U, cost boundary, and adequacy criteria are frozen.

If train-only audit establishes usable held-out training folds and independent classical semantics, design a one-time evaluation protocol. Preserve all 25 pattern families in the source audit, but select any confirmatory subset before evaluation and justify its historical-mechanism fit. H1, H2, and H3 remain separate; an ideal/formal representation is diagnostic only. If family/template leakage, underspecified answers, or unsuitable semantics prevent a clean mapping, park LogicBench before evaluation and record why.

## Frozen metadata identities

The metadata API responses were archived in the research notes during review and had these observed hashes:

- GitHub repo API JSON: SHA-256 `eaac0a91b10ad081286e169cb65c5c4bba2a3febff5f9982bd534b2dfb55319e`.
- GitHub commit API JSON: SHA-256 `6adbca57ffa8733e793a69e3364b5557f85a8daac3cf08f556cdd552f8727405`.
- GitHub recursive tree API JSON: SHA-256 `481677df153b75f521d99ecc746fe0c485269e42764b94d631179bf1c6cd1eef`.
- Author README bytes: SHA-256 `82a384a496a8c63eab94413b5483da2c0ee65ff779c87df21a3aba32a73a1a51`.
- Author `LICENSE` bytes: SHA-256 `ced23c914856647130c3c3ba99ac0577e2c27b0a6b2adbe055661a31153dc902`.
- Hugging Face API JSON: SHA-256 `a9f26c3f5bb037ded1dfd35c29a2e820ec3f83386ddc6a56325d9e748b2deae8`; card bytes: SHA-256 `e2dc260c905420387d3b8aafff7a2de5c725a15b2bcaec8bc472c92de7fd90f7`.
- ACL Anthology page bytes: SHA-256 `fab00001e39ed0fcf1a9b5117e95a79daa9cb26131835de85308cdf0dc0aefec`.

## References

1. Parmar et al. (2024), *LogicBench: Towards Systematic Evaluation of Logical Reasoning Ability of Large Language Models*, ACL 2024, DOI `10.18653/v1/2024.acl-long.739`, pp. 13679–13707.
2. Author data/code release: [`Mihir3009/LogicBench`](https://github.com/Mihir3009/LogicBench), fixed source commit `c014153303c98de4d5f09d41c3a235cd869be5c8`, README, LICENSE, and metadata-only recursive tree.
3. Mirror metadata checked only to discover and record the split-path inconsistency: [`cogint/LogicBench-v1.0`](https://huggingface.co/datasets/cogint/LogicBench-v1.0), revision `39b417f30d04870f87bde3c756000b813c27e872`.
