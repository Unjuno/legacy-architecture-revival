# FOL-NLI / Unigram-FOL candidate audit (2026-12-08)

## Decision

**Conditional candidate for source/protocol design only; no experiment is preregistered.** FOL-NLI offers explicit first-order-logic semantics and mechanically checkable entailment/contradiction/neutral labels, which makes it a potentially useful task for a classical resolution prover. It does not directly test FAUSTUS marker passing or KODIAK View Application. Treating it as evidence for FAUSTUS would be a task-mechanism mismatch. R75 remains the nearest source-aligned H1 route and is still gated on independent human semantic review.

## Primary source and claim boundary

Damien Sileo, “Scaling Synthetic Logical Reasoning Datasets with Context-Sensitive Declarative Grammars,” *Proceedings of EMNLP 2024*, pp. 5275–5283, DOI [10.18653/v1/2024.emnlp-main.301](https://doi.org/10.18653/v1/2024.emnlp-main.301), [ACL Anthology](https://aclanthology.org/2024.emnlp-main.301/), [arXiv:2406.11035](https://arxiv.org/abs/2406.11035). The paper describes a 100k-scale FOL NLI corpus with 1–32 premises and a hypothesis, using satisfiability tests for entailment, contradiction, and neutral labels, with TPTP formulas and Vampire proof annotations. It reports experiments on FOLIO; those reported model metrics are literature claims and were not reproduced here.

The public dataset card for `unigram/FOL-nli` declares Apache-2.0 and lists 102,774 rows (82,219/10,278/10,277 train/validation/test) and fields including natural-language premise/hypothesis, labels, TPTP, proof inputs, proof, and rule concentration. The cloned author repository `sileod/unigram`, inspected at commit `a83364169b0ba8dea6cce4ce17bb85ec57356246`, carries an MIT license for the code. These are separate license statements. This screen did not fetch or inspect dataset files. During public-page metadata retrieval, preview rows appeared; they are quarantined and must not be used for any evaluation.

## Source-code findings

The inspected repository is a general declarative context-sensitive grammar library. `src/gramforge/grammars/FOL.py` defines a controlled English/TPTP grammar, including conditionals, negation, quantifiers, properties, entities, and a finite “room” setup. It does not, by itself, establish faithful regeneration of the released FOL-NLI corpus, its published split, proof annotations, or generator lineage. The repository README’s example is a small LogicNLI grammar, not the complete FOL-NLI release protocol. Therefore fresh data cannot be presumed independent merely because this grammar package is available.

`src/gramforge/solver_utils/tptp.py` resolves Vampire at import time by checking PATH, attempting a GitHub binary download, then cloning/building Vampire. That is an external runtime dependency and would need to be replaced with a pinned, locally provisioned and fully cost-accounted solver before any controlled experiment. No solver was run. No dataset rows were downloaded, generated, or scored.

## Hypothesis fit and controls

- **H1:** A controlled, frozen language-to-FOL representation could be varied while keeping the same prover fixed. This would test representation quality for a prover on a synthetic controlled-language task, not establish that historical representation weakness caused a historical system’s failure.
- **H2:** Transferring a teacher’s outputs into FOL/proof structures might eliminate a neural runtime, but only if the input-to-structure stage is also included in end-to-end cost. If the teacher is called at inference, it is not lightweight deployment. The generated task may leak its grammar or proof construction unless grouped holdouts are designed before generation.
- **H3:** A resolution prover could be compared against a small neural direct-label model on identical formal inputs. This is a narrow theorem-proving/classification comparison and may largely measure exact symbolic semantics versus a learned answerer; it is not a fair claim about FAUSTUS. It requires a competent neural baseline, controlled solver/backend and full-path timings, plus O and simple symbolic controls.

The published random row split and public test are not suitable as fresh confirmation. A future study would need a new, preregistered split grouped by grammar/template and lexical lineage, or independently generated examples with audited lineage; frozen input grammar and label oracle; fit/dev/confirmation separation; A–O lanes tailored to formal inputs; multiple seeds for learned routes; independent proof/label and prediction replay; uncertainty at the generation-lineage cluster level; and cost accounting for parsing, grounding, proof search, output decoding, model initialization policy, CPU/RSS and any offline extraction. The key decision is whether this structured-input task contributes useful evidence beyond existing graph/prover diagnostics, rather than simply being easy to implement.

## Current status and next gate

FOL-NLI is **not selected over R75** and no hypothesis has been run: H1/H2/H3 `NOT_RUN`. Before payload access or preregistration, establish (1) an exact author-controlled generation recipe and lineage-disjoint split or a clean new-generation protocol, (2) a pinned offline solver/toolchain compatible with available compute, (3) a task distinction from existing prover and marker-passing studies, and (4) a feasible independent baseline/uncertainty design. Continue independent source/protocol work while the R75 human review gate remains outstanding. Do not treat candidate screening as experimental evidence or overall completion.

## Reproducibility record

- Source inspected: `https://github.com/sileod/unigram`, commit `a83364169b0ba8dea6cce4ce17bb85ec57356246`.
- Files inspected: `README.md`, `LICENSE`, `src/gramforge/grammars/FOL.py`, `src/gramforge/solver_utils/tptp.py`, `src/gramforge/assets/fol_nli_verbalization.py`.
- Dataset payload: not accessed. Solver: not run. No metrics produced.
- Environment: source-only audit in the project workspace on 2026-12-08; network used for public source/metadata access; no paid API or external compute.
