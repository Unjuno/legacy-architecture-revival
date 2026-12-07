# R87 FAUSTUS View Application candidate audit

Status: **`ADVANCE_TO_FORMAL_TASK_PREREGISTRATION`; no ConMeC release rows downloaded or inspected, and no benchmark data generated or scored.** Published examples reproduced in the paper were read only as part of source-method review and are not reused. This is a data-free audit of task fit, source semantics, and the next protocol boundary.

## Finding

Norvig (1989) §9.3, printed pp. 608–609, describes View Application as a path collision conditioned on a real constraint violation: a candidate view must rectify the initiating violation. Competing views are reduced by specificity when possible; otherwise the decision is deferred. The project currently implements the partial Constraint/View path pairing and a policy hook, but callers provide the violation-repair and specificity values. The path matcher alone therefore cannot validate accepted view semantics.

ConMeC is a credible independent-label source for common-noun metonymy detection: its paper describes 6,000 human-adjudicated sentences, target nouns, binary literal/metonymic labels, and six broad categories; it reports overall Cohen's κ=0.83. The public Hugging Face card declares Apache-2.0. These labels omit the resolved source-to-referent mapping, violated type/slot, repairing-view relation, and competing-view outcome. As published, ConMeC supports a separate metonymy classification study, not end-to-end FAUSTUS View Application. Only public metadata and paper text were reviewed; no CSV rows were accessed. A few examples reproduced in the paper were visible and are not reused. Underlying Wikipedia text rights were not independently adjudicated.

R19's and R63/R64's negative H1 findings motivate preserving relation identity, argument roles, and context as separate measured components. The diagnostics are task-specific and do not establish a historical cause or a representation fix.

## H / T / D / C / U

- **H:** A source-grounded View Application task can be made independently executable using formal semantics, fresh controlled-language statements, a fixed partial FAUSTUS mechanism, and a separate gold evaluator.
- **T:** Audit Norvig §9.3 and current implementation; inspect published ConMeC task labels and public metadata without loading its data rows; compare requirements for candidate, violation, and accepted-view evaluation.
- **D:** Advance only if the task defines a separately verifiable violation-repair relation and exact candidate/decision labels. ConMeC alone does not meet that endpoint. Result: `ADVANCE_TO_FORMAL_TASK_PREREGISTRATION`; H1/H2/H3 `NOT_RUN`.
- **C:** A small formal ontology may be too artificial to support natural-language claims; the public corpus labels may not line up with KODIAK's view semantics; a project-written oracle can share specification errors with its generator.
- **U:** No human review was conducted; no corpus data rows, model assets, models, or benchmarks were accessed. The task design remains formal controlled English and cannot establish real-text or historical-cause results.

## Audited records

- Norvig (1989), “Marker Passing as a Weak Method for Text Inferencing,” *Cognitive Science* 13(4):569–620, DOI `10.1207/s15516709cog1304_4`; §9.3 pp. 608–609. Local primary-source excerpts are already archived in `research/R1_FAUSTUS_IMPLEMENTATION_SPEC.md` and `research/NORVIG_1989_BIBLIOGRAPHY_AND_LIMITS_AUDIT.md`.
- Ghosh and Jiang (2025), “ConMeC: A Dataset for Metonymy Resolution with Common Nouns,” NAACL-HLT 2025, arXiv `2502.06087`.
- Public dataset metadata observed 2026-12-07: `CincyNLP/ConMeC`, Apache-2.0 card, ungated, revision `2549b20cd5293b576023e0a79d951ed80e0ac3ea`.
- Public authors' repository HEAD observed 2026-12-07: `SaptGhosh/ConMeC`, Apache-2.0 code repository, commit `fd495c74c8f33794fb46d1f105ddd094f6d98b9c`.
- Structured, data-free source snapshot: [`source_metadata.json`](source_metadata.json).

Detailed interpretation and the next pre-data gate are in [the R87 research audit](../../research/R87_VIEW_APPLICATION_CANDIDATE_AUDIT.md). This result contains no benchmark payload. The overall research goal remains **ACTIVE**.
