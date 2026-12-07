# R83 LogicInference-style semantic reasoning candidate audit

Reviewed 2026-12-07. Status: **CONDITIONAL ADVANCE TO PROTOCOL DESIGN; NO DATA PAYLOAD ACCESSED OR GENERATED.** This is a source/candidate audit, not an H1, H2, or H3 result. The overall research goal remains ACTIVE.

## H / T / D / C / U

- **H:** A project-authored, controlled subset of multi-step propositional reasoning can support a useful representation-transfer experiment in which natural-language input is converted to an explicit proof graph and evaluated by a fixed lightweight symbolic executor.
- **T:** Audit the primary paper, pinned author generator source, task/output types, split construction, rule definitions, and source-code license. Do not fetch or inspect any generated dataset, model output, or evaluation payload. Decide whether a separately authored and independently verified corpus merits a frozen experiment protocol.
- **D:** `CONDITIONAL_ADVANCE_TO_PROTOCOL_DESIGN`. The primary source covers natural-language and semi-formal inference tasks, including multi-step chains; its code supports a problem-level OOD split and is available under Apache-2.0. The published generated dataset itself has no separate license statement in the audited repository, so this project will not copy or redistribute its generated records. Any follow-on corpus must be generated from project-authored templates and published as CC0-1.0. Before generation, a new protocol must fix a sound bounded logic fragment, formal semantics, an independent oracle, train/development/confirmation partitions, and all H1/H2/H3 gates.
- **C:** The source generator uses a restricted, hand-coded unification procedure and a selected set of inference rules; generated chains are not automatically a complete or independently verified logical ground truth. The natural-language renderer is templated and does not establish broad language competence. A parser or learned representation may exploit lexical/template cues. It is possible the resulting task is too synthetic or too easy for a useful H1/H2/H3 comparison.
- **U:** No dataset records, model checkpoints, predictions, or evaluation splits were accessed. No candidate outcomes, performance, runtime, capacity, or historical-cause claims were measured. No H1/H2/H3 experiment has been preregistered or run in R83.

## Primary source and provenance

Ontañón, Ainslie, Cvicek, and Fisher, “LogicInference: A New Dataset for Teaching Logical Inference to seq2seq Models,” ICLR 2022 Workshop on Objects, Structure and Causality; arXiv:2203.15099, https://arxiv.org/abs/2203.15099; OpenReview PDF https://openreview.net/pdf?id=HAGeIS_Lcg9. Relevant scope is §2–3 and Appendices A–C. The arXiv/OpenReview records provide the paper identity; no DOI was found in those records, so none is asserted here.

The paper describes five task forms: natural-language-to-logic translation; one-step inference in logic or natural language; and inference-chain questions in logic or natural language. It covers propositional logic and a small first-order fragment. It describes IID, problem-level OOD, and length-based splits; OOD is intended to withhold reasoning-chain/problem structures while retaining rule coverage in training, and the length split trains on shorter inputs and evaluates longer ones. These are source descriptions, not independent confirmation that the splits eliminate every lexical or structural overlap.

The official Google Research source is pinned to commit [`81450efd963968249214a102e060917bea6c92a3`](https://github.com/google-research/google-research/tree/81450efd963968249214a102e060917bea6c92a3/logic_inference_dataset), dated 2022-04-11. Its root `LICENSE` is Apache-2.0. The directory README describes scripts that generate TFRecord examples; no standalone license for generated dataset records is stated there. This audit therefore treats the source-code license as a code license only and does not infer a data license.

The source supports useful candidate-design facts and limitations:

- `generate_dataset.py` defaults to seed 0, 5,000 inference problems, 25 variations, 200,000 requested examples, and a 90/10 ratio. These are generator defaults, not a preregistered project workload.
- `splits.py` partitions underlying problems before rendering for OOD and checks that every rule used in OOD is present in training. IID partitions rendered examples; length splitting separates examples by premise count. A follow-on project must independently audit duplicate/group leakage for its own split.
- `inference_problems.py` constructs chains by repeatedly unifying a selected premise with predefined rule conclusions. `inference_methods.py` explicitly documents that its unification is restricted rather than full unification, to control generation. Contradictions and explosion-style answer cases exist in the source and require explicit treatment or exclusion.
- `rules.py` lists the project’s propositional and quantified rules and contains templated natural-language rendering. This creates controllable structures but does not yield naturalistic language coverage.

Source-file SHA-256 values, source commit, paper HTML fingerprint, and the metadata-only audit boundary are archived in [`source_manifest.json`](../results/r83_logicinference_candidate_audit_20261207_r1/source_manifest.json) and the [candidate-audit archive](../results/r83_logicinference_candidate_audit_20261207_r1/README.md). No source code, generated examples, or paper text has been copied into the dataset or result archive.

## Decision and next step

LogicInference is a **conditional task-design reference**, not an adopted external dataset. There is a material duplication risk: the existing R3 project-authored 72-theory mechanics scaffold recovered every structure with parser A (72/72), making representation H1 non-informative. R83 must not reuse the R3 grammar or examples. Before any model fitting, a new protocol must use independently defined proof-lineage/OOD conditions and an untouched development split where A is demonstrably below ceiling while the independent oracle validates every answer. If this condition cannot be met without weakening A or tuning on evaluation data, park R83.

If that gate is met in a future cycle, preregister a project-authored narrow propositional task with a separately implemented semantic oracle. Prioritize multi-step proof cases and OOD proof-composition splits. Keep contradictions, quantifiers, and the full source rule inventory out until independently specified and audited. Fix the output object and runtime boundary before fitting any model. R84 is a separate H3-only structured-input study; it does not satisfy this R83 H1/H2 gate.

The follow-on protocol must separate:

- **H1:** modern learned text-to-structure representation versus a competent frozen parser, with the same fixed classical executor and an ideal-structure diagnostic;
- **H2:** offline transfer/compilation into an attention-free representation, with complete input-to-answer cost and quality retention;
- **H3:** the classical executor versus an adequate small neural model on identical raw inputs and split access.

No representation or architecture advantage is presumed. If a project-authored grammar makes A ceiling-level or makes the learned route exploit template cues, record the screen as non-informative or reject the candidate rather than relaxing gates after generation. Keep R75's independent semantic-review gate closed; R83 does not replace or approve its templates.
