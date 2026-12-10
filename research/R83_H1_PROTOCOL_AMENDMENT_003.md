# R83 H1 protocol amendment 003: formalize one ambiguous cue

Date: 2026-12-07. Status: **PRE-DATA DESIGN CORRECTION; NOT REGISTERED.** This amendment supersedes Amendment 002 only for the development cue `dev_02`. It retains all counts, split rules, hypotheses, endpoints, thresholds, and decision logic from Amendment 002. No generated records or model outputs exist.

## H / T / D / C / U

- **H:** Unchanged from Amendment 002. Under the bounded propositional interpretation, B's learned representation can improve full query accuracy over parser A on the frozen cue/graph design.
- **T:** Replace `Every model with {x} has {y}.` with `Every truth assignment satisfying {x} also satisfies {y}.` before any benchmark records are emitted. The revised wording explicitly names a truth assignment and expresses universal implication; retain the same `X_TO_Y` label and development-only allocation. Run the existing data-free parser/fixture and independent record-verifier code checks after the manifest change.
- **D:** The replacement passes syntactic cue-fixture checks, maps x to y under the stipulated material-implication semantics, and remains `UNPARSED` by A as a held-out cue. This is a design-gate condition, not an H1 performance criterion. Do not register until a reviewer independent of the authoring/implementation pass reviews the full cue manifest and hand-authored graph fixture.
- **C:** A's held-out failure could reflect lexical coverage by design, while B's success could reflect familiarity with formal vocabulary rather than robust semantic transfer. Truth-assignment language may still not be interpreted uniformly by ordinary readers.
- **U:** This is an internal formal-language audit, not independent human adjudication or empirical validation of natural-language truth conditions. The other cue families also need independent review. No historical failure cause is established.

## Rationale and preservation

Internal audit flagged `model` in the original dev cue as polysemous (e.g. a formal interpretation versus a learned model). It therefore failed the intended unambiguous-direction review. The replacement states the intended formal domain directly. Amendment 002 remains unchanged as historical context; this amendment controls the revised cue string. Recompute every registration/source hash after this design change. Do not generate data using a registration bound to the old manifest.

The internal scorer/code audit found the evaluator's development and confirmation threshold checks consistent with Amendment 002. The 10,000-replicate confirmation bootstrap resamples B seeds, theory clusters, and query positions; within each draw, A and each sampled B seed share the corresponding sampled cluster/query positions. Scoring remains unreviewed by an independent person, so that review gate is still open. Timing includes B's raw-text tokenization, encoder, pooling, head, graph assembly, marker executor, and answer extraction; encoder/head loading and offline fitting are recorded separately. Peak RSS is process-wide and should not be interpreted as an isolated per-route memory comparison. Throughput, energy, and architecture attribution remain unestablished until measured under the frozen environment.

This amendment records design review only. H1/H2/H3 remain `NOT_RUN`; the R83 protocol is not registered, no corpus was emitted, and the overall research objective remains ACTIVE.
