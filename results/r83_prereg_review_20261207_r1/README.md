# R83 pre-registration review, r1

Date: 2026-12-07. Scope: data-free internal cue-semantics and evaluator/adjudicator code audit. Status: **DESIGN REVIEW ONLY; protocol remains NOT_REGISTERED.**

## Findings

1. The dev cue `Every model with X has Y` was ambiguous because “model” can refer to a formal interpretation or a learned model. Before any data existed, it was replaced by `Every truth assignment satisfying X also satisfies Y` in Amendment 003. The previous Amendment 002 is preserved unchanged.
2. The internal source-code comparison found the evaluator's development/confirmation numerical gates and H1 PASS/FAIL/UNCERTAIN branches consistent with Amendment 002. The paired bootstrap applies common sampled theory/query positions to A and the corresponding B observations within each bootstrap draw.
3. The B timed path includes tokenization, encoder forward pass, ordered span pooling, readout, graph assembly, marker execution, and answer extraction. Model/head initialization and offline fitting are outside the per-theory path and are separately recorded. `peak_rss_kib` is a process-wide high-water mark in a combined evaluator process, not a route-isolated A-vs-B memory estimate.
4. The data verifier independently checks cue-to-label orientation, edge set, split allocation, graph closure, and query strata, but it consumes the same cue manifest. This is implementation independence for graph/oracle logic, not an independent semantic judgment of the English cues.

## Limits and status

This review was performed internally by the project implementer. It is not independent human review, a natural-language user study, or validation against an external semantic benchmark. The remaining cue families and scorer/adjudicator need an independent review before registration. No corpus rows were generated, no model was trained, no benchmark was scored, and there is no H1/H2/H3 result. No historical failure-cause claim follows from this audit.

The project-level requirements for external-review completion are still open. Do not generate fit/development/confirmation records until registration has been frozen after that review. Overall objective remains ACTIVE.
