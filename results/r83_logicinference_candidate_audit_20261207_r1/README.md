# R83 LogicInference-style candidate source audit

**Status: CONDITIONAL_ADVANCE_TO_PROTOCOL_DESIGN.** This metadata and source-code review identifies a possible task-design reference for a future project-authored experiment. It is not an H1/H2/H3 result.

## What was inspected

- Primary paper identity and text from Ontañón et al., ICLR 2022 Workshop; arXiv:2203.15099; relevant sections §2–3 and Appendices A–C.
- Official Google Research repository metadata and source files at commit `81450efd963968249214a102e060917bea6c92a3` (2022-04-11): README, generator, split code, rule/problem construction, and inference code.
- Root Apache-2.0 license at the same commit.

No generated dataset file, model, prediction, split payload, or evaluation example was requested or read. The paper HTML was fingerprinted only for provenance. No candidate performance or runtime was measured.

## Finding

The paper describes five task forms spanning natural-language/formal-logic translation, one-step inference, and multi-step proof-chain reasoning in propositional logic and a small first-order fragment. Its generator exposes an OOD split over underlying inference problems and a length split. The code is Apache-2.0, but the audited directory README does not separately license generated data. We therefore do not adopt or redistribute its generated records.

A project-authored controlled-language fragment could be useful because its proof structure can be independently checked and split by proof lineage. Before any generation, a protocol must define the logic fragment, independent oracle, no-leakage splits, and separate H1/H2/H3 criteria. Source-generator limitations (restricted unification, selected rules, templated language, contradiction semantics) are candidate risks, not proof that the project generator is wrong.

**Prior-art gate:** the existing R3 72-theory mechanics scaffold was recovered exactly by parser A on all 72 rows. R83 therefore must not reuse its grammar or claim H1 from a parser-ceiling setup. Any continuation needs a fresh, proof-lineage-held-out development set where A is below its frozen ceiling threshold and the semantic oracle validates all answers; otherwise park this candidate.

## H/T/D/C/U decision

- **H:** A project-authored bounded fragment can support an informative fixed-executor text-to-structure study.
- **T:** Metadata/source audit only; no data or evaluation payload access.
- **D:** Conditional advance to protocol design; no experiment is preregistered or run.
- **C:** Templated language may be too easy or cueable; restricted source inference can introduce label artifacts; H1/H2/H3 may be uninformative.
- **U:** No claims about model quality, speed, memory, energy, architecture advantage, or historical failure cause.

The detailed source decision is in [R83 candidate audit](../../research/R83_LOGICINFERENCE_CANDIDATE_AUDIT.md). Exact URLs, hashes, and counts are in [`source_manifest.json`](source_manifest.json).
