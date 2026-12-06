# R76 NARS-Reasoning candidate audit

Reviewed 2026-12-06. Status: **PARK AS A CONFIRMATORY BENCHMARK; retain as a runtime/compiler feasibility lead.** Metadata and paper text were inspected; dataset payloads and examples were not read. No model was trained, no result was scored, and this is not H1/H2/H3 evidence.

## Candidate and primary sources

Gabriel & Wang, “From Natural Language to Executable Narsese: A Neuro-Symbolic Benchmark and Pipeline for Reasoning with NARS,” arXiv:2604.18873v1, submitted 2026-04-20: [arXiv record](https://arxiv.org/abs/2604.18873), [HTML full text](https://arxiv.org/html/2604.18873v1). The paper introduces `NARS-Reasoning-v0.1`, a 1,000-instance subset derived from ProverQA. Each record is described as containing natural-language context/query, True/False/Uncertain label, FOL, and executable Narsese; the paper reports 800/200 train/test and 400/300/300 easy/medium/hard (§4.1–4.2).

The historical runtime source is Hammer & Lofthouse (2020), “OpenNARS for Applications: Architecture and Control,” *AGI 2020*, pp. 193–204. ONA source repository: [opennars/opennars-for-applications](https://github.com/opennars/opennars-for-applications). Its README describes a C implementation drawing on OpenNARS, ANSNA, 20NAR1 and ALANN, and explicitly notes pragmatic implementation differences from research OpenNARS. Therefore an ONA result must be called an ONA-family result, not a faithful measurement of every NARS implementation.

Upstream source: Qi et al. (2025), “Large Language Models Meet Symbolic Provers for Logical Reasoning Evaluation,” ICLR 2025, [arXiv:2502.06563](https://arxiv.org/abs/2502.06563), [author repository](https://github.com/opendatalab/ProverGen), [ProverQA Hub](https://huggingface.co/datasets/opendatalab/ProverQA). The paper §3.3 describes 1,500 evaluation/dev examples and a separately generated 5,000-example training set. The generator README documents LLM translation of symbolic skeletons and Prover9 validation. The paper ethics section identifies MIT-licensed name sources and WordNet keywords, but neither paper nor current Hub card gives an explicit license grant for the ProverQA dataset itself; the GitHub repository has no root `LICENSE` at the observed default branch. The derived NARS Hub card declares CC-BY-SA-4.0 but does not establish the upstream rightsholder's authority to sublicense all retained ProverQA material. Rights lineage is unresolved, so do not ingest or redistribute its payload until resolved.

## What it evaluates, and what it does not

The published benchmark is not a measured NL-to-FOL/Narsese model evaluation. Its released symbolic forms are already supplied as targets. The reported Phi-2 LoRA baseline is three-label direct classification and the paper states it does not generate executable programs (§1, §7). The Narsese compiler and ONA runtime form a deterministic target/validation pipeline, not a comparison of learned representation acquisition methods.

Paper runtime protocol: load Narsese body, execute 20 inference cycles, pose query, decode frequency as True at ≥0.50, False at ≤0.05, otherwise Uncertain; no answer maps to Uncertain. Retained records are filtered to those where ONA's output agrees with the inherited gold label (§§4–6). Thus measuring ONA accuracy on the released gold programs is circular by construction and cannot estimate generalization. The 20-cycle cap and frequency thresholds are part of the task definition and must not be confused with a general NARS capability or with the historical architecture's theoretical resource bound.

The compiler supports a stated FOL subset (atomic predicates, negation, conjunction, disjunction, implication, XOR, quantified rules). The paper notes composite-conclusion fallback to the first atomic/negated atomic subformula (§5.3). This potentially changes the query semantics and needs a soundness audit before using any such items. The candidate’s ProverQA-derived task is also closed-world-ish FOL with explicit claims, not evidence about broad language understanding, open-domain knowledge, or the historical causes of past NARS performance.

## H/T/D/C/U candidate gate

- **H (falsifiable):** On rights-cleared, non-leaked natural-language reasoning inputs, an offline learned structure extractor coupled to a frozen ONA-like runtime can preserve a modern teacher's label quality while improving full-path inference cost; separately, a matched simple lightweight neural baseline may outperform ONA on some subset. These are distinct H1/H2/H3 questions and are not supported by this dataset audit.
- **T (minimum test):** First resolve upstream rights and pin exact dataset/code revisions. Then conduct a train-only schema/provenance audit; independently re-derive a supported FOL fragment's truth conditions and audit every compiled query, including composite fallbacks. Freeze train/dev/test lineage, an extractor and adequacy gate, a modern teacher and simple MLP/linear comparator, and a complete serving-path cost protocol. Only then run multiple seeds and one untouched evaluation split, with O=formal-structure diagnostic separated from deployable routes.
- **D (decision):** Candidate can advance only if provenance permits use, independent semantics agree, splits are lineage-disjoint, and the student/extractor passes pre-registered validation adequacy. A performance claim requires independently replayed raw predictions, confidence intervals, and full cost including tokenizer/encoder or parser, extraction, runtime, query and output decoding. No answer on a filtered gold-program run can count as a benchmark result.
- **C (alternatives):** Any apparent perfect execution may be caused by selecting only programs that already agree with ONA, labels may encode ProverQA's FOL assumptions rather than natural-language semantics, and compiler fallbacks may query a subformula. A simple symbolic closure or MLP may be the actual source of performance; runtime/compiler validation may transfer independently of NARS.
- **U (uncertainty):** Exact upstream data rights, NARS paper/compiler source implementation, ONA version/configuration, source item lineage, duplicate/group leakage, per-class distribution in each split, annotation/verification of NL↔FOL alignment, and whether the released compiler/runtime is exactly the paper's version are not established from accessible primary metadata. These block advancement.

## Decision and next action

**Park for now; do not download/read examples or claim benchmark results.** The candidate fits the architecture's symbolic-reasoning niche and may help reproduce FOL-to-Narsese compilation mechanics once code/version and rights are clear, but its test set is too small (200), selection-filtered through the target runtime, and does not itself measure the central raw-text structure-acquisition question. Continue fresh rights-cleared structure-acquisition search. R75 remains gated on independent semantic review. This cycle's gate is a literature/provenance decision, not completion of the overall research objective.

## Evidence log

- Paper passages checked: abstract; §§1, 4.1–4.2, 5.3, 6, 7; references [2] and [5].
- Hub metadata/cards checked for `MinaGabriel/NARS-Reasoning-v0.1` and `opendatalab/ProverQA`; no dataset structure preview or payload access.
- ProverGen GitHub metadata and README checked at observed default branch `main`; README served blob SHA `e5f411817b79edd3f9fceb30c3c2c58c0d813d8d`. `LICENSE` path returned 404. No source data payload accessed.
- ONA repository public README checked for lineage/implementation statements. Exact commit and license were not pinned in this metadata-only audit.

