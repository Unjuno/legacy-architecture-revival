# BoardgameQA candidate audit — 2026-12-09

Status: **PRIMARY-SOURCE SCREEN ONLY; NO DATA PAYLOAD ACCESSED; NOT PREREGISTERED.** Candidate for a future natural-language-to-defeasible-theory study. It is not experimental evidence for this project.

## H / T / D / C / U

- **H:** BoardgameQA may provide an executable, natural-language rule-reasoning task for separating structure acquisition from a fixed classical defeasible reasoner. The task appears better aligned with priority-bearing rules than ordinary marker-passing benchmarks, but is not itself a FAUSTUS benchmark.
- **T:** Audit the primary NeurIPS Datasets & Benchmarks paper and its stated public release. Establish task semantics, split protocol, label generation, vocabulary separation, licensing, and what a future full-path comparison would actually test. Do not inspect or download dataset members in this screen.
- **D:** Advance to **data-free protocol design only**. A data-backed study is eligible only after selecting one exact release/subset and split, verifying the formal solver semantics against Maher et al. (2020), defining an independent executable oracle, and freezing label-quality, leakage, and full-cost controls. H1 (text→theory) and H3 (defeasible executor) must be separate; H2 requires a distinct compact transfer route. No decision threshold or data access is registered here.
- **C:** The generated English may be template-bound; a learned system may memorize surface cues; the held-out entity/predicate vocabulary may not imply compositional or natural language generalization. The task's priority semantics may differ from classical marker passing, and publicly released test sets can be contaminated by model pretraining. A solver used during generation does not alone prove that its implementation or exact semantics are independently reproducible.
- **U:** The archive itself, file schema, row identities, exact release version, source code availability, source/test overlap, pretraining exposure, and computational adequacy have not been checked. No payload or sample was opened; no rows, labels, metrics, or models were inspected.

## Primary-source findings

Kazemi et al., “BoardgameQA: A Dataset for Natural Language Reasoning with Contradictory Information,” NeurIPS 2023 Datasets and Benchmarks track: [official proceedings paper](https://proceedings.neurips.cc/paper_files/paper/2023/file/7adce80e86aa841490e6307109094de5-Paper-Datasets_and_Benchmarks.pdf), [official proceedings abstract](https://proceedings.neurips.cc/paper_files/paper/2023/hash/7adce80e86aa841490e6307109094de5-Abstract.html), [arXiv HTML](https://arxiv.org/html/2306.07934), arXiv:2306.07934. It defines each problem as a defeasible theory consisting of facts, rules, and pairwise rule preferences, plus a query; the target is proved, disproved, or unknown. Rules can be defeated by conflicting conclusions according to priorities, and initial facts take precedence over derived facts. The paper's unknown-case generation perturbs theories and invokes a solver based on Maher et al.'s “Rethinking defeasible reasoning: A scalable approach,” *Theory and Practice of Logic Programming* 20(4), 552–586 (2020), cited as the scalable solver. Exact implementation equivalence and formal proof obligations still need review.

The paper describes six rule templates, including universal/existential forms, conjunctions, negation, and missing-information cases. It says held-out test data use different entities and predicates from training. Dataset variations are described as 1,000 train, 500 validation, and 1,000 test items each, balanced across three answer labels. The listed distribution location is `https://storage.googleapis.com/gresearch/BoardgameQA/BoardgameQA.zip`; the paper states that all variations at that location are CC BY 4.0. This is a paper-level rights statement; file-level checks and source lineage have not been performed.

These properties create a useful candidate for testing raw text parsing into explicit typed facts/rules/preferences, followed by a frozen defeasible solver, against direct-answer and lightweight neural baselines. They do **not** show FAUSTUS marker passing is suitable: preference resolution and defeating arguments require semantics beyond ordinary path propagation. A classical defeasible-logic engine could be a separate architecture candidate, subject to careful lineage and implementation review. Since the corpus is synthetic and public, success would not establish that historical systems failed only because of representation quality, nor support a broad claim about natural text.

## Candidate experiment sketch (not registration)

- **H1:** On a preregistered, source-disjoint subset, a modern teacher or learned parser's structured theory output improves exact three-way answer accuracy under one fixed, independently checked defeasible executor compared with an agreed classical/template baseline; report parse validity and end-to-end costs separately.
- **H2:** A teacher-derived typed representation can be compiled into a compact runtime form while preserving answer quality within a preregistered tolerance and reducing full-path serving cost. This requires charging the parser/encoder and compiler.
- **H3:** A recovered classical defeasible-logic mechanism outperforms a parameter-matched or latency-matched lightweight neural reasoner on conflict, preference, and depth strata. BoardgameQA alone cannot establish advantage over all modern architectures.
- **Minimal test:** Before opening rows, pin one exact release and task variation; implement an independent small reference oracle for the published formalism, then verify authored fixtures for each rule/conflict form. A fit-only label-blind audit would first test release schema, disjointness and oracle replay. Only then preregister a separate development split with fixed seeds, matched text-to-theory routes, light neural baselines, full path timing and memory. Confirmation remains unopened until the adequacy gate is frozen and passed.

No experiment is currently authorized by this candidate screen. No dataset bytes were fetched or read. This screen produces no PASS/FAIL for H1/H2/H3, no efficiency claim, and no historical-cause claim.

## Source and access log

- Primary paper and official proceedings abstract were reviewed via source search. The paper gives the release URL and CC BY 4.0 statement; the archive was not requested.
- Exact official artifact URL named in the paper: `https://storage.googleapis.com/gresearch/BoardgameQA/BoardgameQA.zip` (not fetched).
- Solver reference: Maher et al. 2020, cited in the paper as the scalable defeasible solver. The exact formalism-to-code match remains a gate.
- Search also surfaced a third-party Hugging Face repackaging and a newer BoardgameQA-Hard consolidation; neither was accessed or treated as an authoritative artifact. The latter combines train/validation/test from other subsets into training, so it is not suitable as an independent split for this project without a separate leakage audit.

## Decision

**`ADVANCE_TO_DATA_FREE_PROTOCOL_DESIGN_ONLY`.** BoardgameQA is a credible but synthetic, public, source-grounded lead for defeasible reasoning and text-to-theory H1. It does not replace the independent semantic review gate on FAUSTUS R75 and is not evidence that FAUSTUS is revived. Next: retrieve and compare the Maher formal semantics and scalable algorithm to a small independently coded oracle without accessing benchmark rows; then decide whether a compact pilot is scientifically and computationally adequate. Overall goal remains **ACTIVE / NOT COMPLETE**.

### Semantics follow-up (2026-12-09)

The primary citation audit narrows the executor candidate: BoardgameQA says its unknown-case generator uses a solver *based on* Maher et al.'s scalable solver, not necessarily an exact general-purpose implementation of the paper's full logic. Maher et al. define `DL(∂_{||})` with strict (`Δ`), support (`λ`) and defeasible (`∂_{||}`) closures and team defeat. They state linear inference for propositional theories but EXPTIME-completeness for theories with variables, and say the released Spark implementation is FDA-specific while a generic parallel reasoner is future work. Thus the complexity bound is conditional on the propositional/grounded representation; no speed advantage or exact BoardgameQA solver correspondence is established. See [semantics audit](BOARDGAMEQA_DEFEASIBLE_SEMANTICS_AUDIT_20261209.md). Next: inspect source/code structure and design authored fixtures without opening data.

### Public implementation check (2026-12-09)

The paper's cited [`dReasoning` repository](https://github.com/longcheng11/dReasoning) has no declared license in GitHub metadata. Its README describes a Spark/Hadoop cluster with 160 GB executor memory, while inspected sources perform FDA-specific extraction/reporting. The binary was not fetched or executed. This code is not an authorized drop-in benchmark engine; a local paper-derived oracle would need independent fixtures and complexity/resource accounting. See [semantics audit](BOARDGAMEQA_DEFEASIBLE_SEMANTICS_AUDIT_20261209.md).
