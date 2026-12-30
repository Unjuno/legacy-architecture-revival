# R58 FLDx2 proof-bearing inference candidate audit

Reviewed: 2026-12-05. Decision: **ADVANCE TO A TRAIN-ONLY STRUCTURE PREFLIGHT**. No dataset split file has been downloaded or opened locally. H1/H2/H3 are **NOT_RUN**.

## Why this candidate

FLDx2 (Formal Logic Deduction Diverse) supplies the ingredients missing from several earlier semantic-inference candidates: English-rendered facts and hypotheses paired with formal formulas, gold proof sequences, three-way proof labels, and generated multi-step cases. That enables a controlled separation between text-to-structure and reasoning over structure. A classical proof/marker engine can receive exactly the same formal inputs as a lightweight neural baseline; a later parser study can hold that executor fixed.

The fit is intentionally bounded. FLDx2 is a synthetic formal-logic corpus, not open-domain text understanding. The paper describes formula-first generation followed by template-based English translation, random content words drawn from a WordNet-derived vocabulary of about 100,000 words, adversarial distractors, roughly 50 deduction rules and proofs with up to eight steps. It is useful for testing compositional semantic formalization and symbolic inference under controlled conditions. It cannot establish natural-document understanding or why a historical system failed.

## Sources and provenance

1. Morishita, T., Morio, G., Yamaguchi, A., & Sogawa, Y. (2024), “Enhancing Reasoning Capabilities of LLMs via Principled Synthetic Logic Corpus,” NeurIPS 2024, [proceedings paper](https://proceedings.neurips.cc/paper_files/paper/2024/file/8678da90126aa58326b2fc0254b33a8c-Paper-Conference.pdf), [arXiv:2411.12498](https://arxiv.org/abs/2411.12498). Relevant sections: §3 (corpus construction), Appendix D.1 (answer labels), D.2 (splits), and D.3–D.4 (generation and English translation). The paper describes proof generation, variable-depth deduction, adversarial distractors and English template realization.
2. Authors' [`hitachi-nlp/FLD-corpus`](https://github.com/hitachi-nlp/FLD-corpus), branch `NeurIPS_2024`, pinned commit `a14103509a0843f99a1ceb1ae46869615039fd00`. Its README identifies FLDx2 as a released corpus and points users to the matching Hub release. The repository's `LICENSE` is CC BY 4.0. The Hub dataset card explicitly points back to this corpus repository for details.
3. Authors' [Hugging Face release](https://huggingface.co/datasets/hitachi-nlp/FLDx2), pinned revision `4ed4bc0dac57ebe4b34020070f29f8105d672e57`. Its metadata-only API record reports train/validation/test splits of 100,000/5,000/5,000 rows, a 161,305,190-byte download, and fields including `facts`, `facts_formula`, `hypothesis`, `hypothesis_formula`, `proofs`, `proofs_formula`, `world_assump_label`, proof depth, and step counts. The card's front matter does not itself name a license; the rights basis is the authors' linked corpus repository and its CC BY 4.0 license, not the generator's license.
4. Authors' [`hitachi-nlp/FLD-generator`](https://github.com/hitachi-nlp/FLD-generator), branch `NeurIPS_2024`, pinned commit `f17473b4c0dfa3bbbcf613bb87bc8e9719607ddc`. Its README says this release branch generated FLDx2 and documents a 95k/5k corpus construction; its code is Apache-2.0. The generator code license is not substituted for the corpus license.

The upstream corpus statement, author-controlled Hub release and paper are mutually consistent about corpus identity. For redistribution, retain CC BY 4.0 attribution and mark modifications. This audit makes no legal determination beyond the source notices.

## Exposure and split controls

The Exa search result used during this audit displayed two abbreviated example rows from the Hub viewer. The interface did not identify their split. Treat this as accidental preview exposure: before any data-driven work, exclude every row in every split whose exact `(hypothesis, hypothesis_formula)` pair matches either displayed pair; report the exclusion count. Do not use those rows for fitting, validation or test. No other split examples have been intentionally inspected, and no official test file has been requested. Keep all split text local unless a later artifact requires publication; aggregate results, hashes and source notices are sufficient for the first preflight.

For future model work, respect the author-provided train/validation/test assignments, preserve source rows as the grouping unit, and keep the official test closed until candidate selection and independent verification are frozen. Since formulas and proof labels are generated jointly, report template/logic-form overlap and avoid describing random split performance as systematic generalization. Include at least one atom-renamed or rule-family-held-out diagnostic before making any OOD claim.

## Hypothesis separation and next action

- **Candidate feasibility (next, R59):** profile only the pinned official train split; check row integrity, parseability of the released formula/proof representation, label/depth counts, repeated input fingerprints, and whether a bounded, explicitly stated logic fragment has enough examples for a later comparison. Save aggregates, file hashes, code revision and environment. Do not fetch validation or test in R59.
- **H1 (later, separate protocol):** modern text-to-formula extraction versus a frozen deterministic lexical/grammar representation, with the same proof engine and the formal-formula oracle O. H1 is about representation quality only; a pass does not establish a cheap deployed parser.
- **H2 (later, separate protocol):** transfer a learned representation into a lightweight runtime. Any natural-language query parser that runs for a new query belongs in the full inference path; it cannot be charged as offline preprocessing. Report build, query parsing, retrieval and proof costs separately.
- **H3 (later, separate protocol):** classical proof/marker execution versus an adequately trained compact neural baseline over identical formalized inputs, task cases, and measurement boundaries. If the neural comparator misses a preregistered validation adequacy floor, do not score the hidden test for H3.

## H/T/D/C/U for R58

- **H:** FLDx2 is a viable, openly reusable, CPU-bounded source for a proof-bearing semantic-inference study that can separate input formalization from execution.
- **T:** inspect primary paper, author-controlled corpus/generator repositories, the Hub card/API metadata and their notices only; compare task semantics, schema, splits, terms and known contamination limits; perform no split-file access.
- **D:** advance only to the train-only R59 structure preflight if the pinned release, split sizes, proof/formula fields and CC BY 4.0 corpus notice are all confirmed from author-controlled sources. This criterion is met. No performance gate or architecture result is implied.
- **C:** text is generated from formal logic using templates and WordNet content; train/validation/test may share logic families and surface templates; benchmark familiarity of later pretrained models may be unresolved.
- **U:** no data payload has been independently audited; formula semantics, parser coverage, train-only feasibility, held-out generalization, H1/H2/H3, efficiency and historical causation are all untested.

## References

- Morishita et al. (2024), NeurIPS 2024 / arXiv:2411.12498, §3, Appendix D.1–D.4.
- FLDx2 corpus: `hitachi-nlp/FLD-corpus` at `a14103509a0843f99a1ceb1ae46869615039fd00`, `README.md`, `LICENSE`.
- FLDx2 data: `hitachi-nlp/FLDx2` at `4ed4bc0dac57ebe4b34020070f29f8105d672e57`, metadata only.
- FLDx2 generator: `hitachi-nlp/FLD-generator` at `f17473b4c0dfa3bbbcf613bb87bc8e9719607ddc`, `README.md`, `LICENSE`.

The overall Legacy Architecture Revival goal remains **ACTIVE**.
