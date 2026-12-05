# R15 SHRUTI source-bounded pulse/switch mechanics plan

Status: **PREREGISTERED MECHANICS QUALIFICATION; NOT_RUN.** This plan tests a digital operationalization of explicitly stated SHRUTI pulse propositions and multiple-instantiation switch transitions. Appendix B is used as qualitative external consistency evidence only: the period/phase headers are readable, but low-resolution node symbols do not uniquely encode every activation as machine-readable ground truth. This cycle does not claim a full reproduction of the published simulation. It does not test learned representations, efficiency, H1/H2/H3, biological timing, or historical failure causation.

## Sources and claim boundary

Primary source: Mani & Shastri, *Multiple Instantiation of Predicates in a Connectionist Rule-Based Reasoner*, MS-CIS-92-05 / LINC Lab 212 (January 1992), University of Pennsylvania record https://repository.upenn.edu/cis_reports/376 and report PDF https://repository.upenn.edu/bitstreams/0b768910-4a92-43de-91f6-9ce9a88a7a2c/download. The retrieved PDF SHA-256, sections and figure descriptions are in [R14 transcription](R14_SHRUTI_1992_PULSE_SWITCH_TRANSCRIPTION.md).

Included claims are only those directly specified in §2 printed pp.2–3, §§4.2–4.3 pp.8–12, §§5–6, and Appendix B snapshots: ρ-btu phase/pulse behavior; τ-and full-period conjunction rule; τ-or activation; inhibition; sequential argument selection; mismatch rejection; latch transfer; duplicate routing; left-to-right ensemble allocation; bounded capacity and overflow. Appendix B's introduction (printed p. 22) says the figures trace activation over time, each identified by period and phase, and points to the Appendix A facts/rules/query; the figure pages (printed pp. 22–23; PDF pp. 23–24) are low-resolution screen dumps. Before scoring any visual state, transcribe a symbol-to-node map and expected state only where the figure's labels, legend and image support a unique reading. Ambiguous pixels or events between snapshots are descriptive only, not scored. Appendix A query traces are excluded from the initial R15 implementation because their exact state observations have not been transcribed.

R3 `integrated_bank_join.py` already passes a separate finite symbolic phase/bank/two-premise audit. It is a semantic comparator, not the circuit under test; R15 will not rerun the same integration cells. No numeric timing advantage can be claimed from this mechanics qualification.

## Operational model and assumptions

Represent a ρ-btu pulse as a half-open interval `[start, start + ω)` in symbolic time. Use integer ticks, with period `π` and width `ω` as explicit parameters. Phase offsets and tick granularity are **project-defined**, because the report does not provide a calibrated modern digital clock. The report says τ-and requires uninterrupted input for one full `π` period; it prints its pulse width as `π` followed by footnote marker 2, which is atypical compared with ρ-btu width `ω`. Preserve this wording, but do not score exact τ-and waveform width until the 1992 CogSci version and cited foundational source are cross-checked. Separate tests verify the source propositions directly (phase-sensitive ρ-btu train, full-period conjunction, phase mismatch inhibition); the phase transformation itself is project-defined and not a source-recovery claim.

Model ρ-btu output period as `π` and width as `ω`, with phase depending on its active input; model τ-and as emitting only after uninterrupted joint activation spans one full `π` period; model τ-or and inhibitory modifiers according to the report's stated pulse logic. For the switch, implement ordered argument-selector stages and the described arbitrator notifications; after all selectors accept, transfer the tuple through the latch, activate the next eligible ensemble, route duplicates to their existing bank, assign a novel instance to the next available ensemble, and ignore fresh instances after capacity `k` is exhausted.

The implementation must not invent a universal winner for arbitrary equal-time or near-threshold conflicts that the source does not resolve. Such cases are marked `UNSPECIFIED` and excluded from source-fidelity scoring. Any deterministic event-queue tie-break used to run specified traces is labeled project-defined and must not affect the registered source traces.

## Hypothesis and decision

- **H:** An event simulator matches an independent oracle for every preregistered operational test directly entailed by the text: phase-sensitive pulse generation, uninterrupted full-period conjunction, inhibition/mismatch handling, selector order, duplicate routing, next-free ensemble allocation, latch transfer and capacity overflow.
- **T:** Translate §2 and §4.3 statements into atomic source assertions and hand-calculated traces. Add finite pulse coincidence/non-match, inhibition, selector progression, duplicate, fresh allocation and overflow cases only where each expected transition follows directly from a source statement. Use a separate declarative reference evaluator that does not share event scheduling or simulator code. Exhaustively enumerate the registered small phase/instance domain. Compare only qualitative outcomes with Appendix B's clearly described query and readable period/phase labels; do not score ambiguous pixels as exact node states.
- **D:** `PASS_SOURCE_BOUNDED_MECHANICS` only if the independent oracle and simulator match every registered expected observation, all source-specified transition assertions pass, all outputs carry provenance, and no `UNSPECIFIED` event is scored as a pass. Any contradiction is `FAIL_MECHANICS`; missing source-grounded expected state is `UNCERTAIN`; no execution is `NOT_RUN`.
- **C:** Agreement can result from both implementations encoding the same textual propositions. Digital timing conventions can alter behavior not specified by the report. The visual screenshots do not provide an independently auditable exact neural trace at every node.
- **U:** Small source-derived transition tests, idealized nodes, project-defined numeric timing, no exact Appendix B activation reconstruction, no hardware parallelism, learned representations, task accuracy, energy or runtime advantage. This cannot establish why historical systems underperformed.

## Frozen observable record

Each event row must include: case ID, source citation, tick, pulse interval, node and node type, phase, input activations, inhibition state, selector index, ensemble, bank/tuple ID, duplicate/overflow decision, latch action, emitted answer/marker, and simulator/oracle provenance. Preserve initial state, parameter manifest, full event stream, expected observations, comparison report, source transcription and SHA-256 hashes in an immutable run directory under `results/`.

## Reproducibility and execution sequence

1. Before coding, add a source-to-assertion table with exact page/figure/appendix citation and hand-transcribed expected observations.
2. Freeze a machine-readable source-to-assertion table, expected observations, event semantics, parameter values, tie handling and exclusion rules in [`r15_trace_manifest_v2.json`](../experiments/shruti_cm5/r15_trace_manifest_v2.json); validate its JSON syntax and commit the protocol, assertion table and manifest before implementation. Manifest v2 fixes `π=12` ticks, `ω=3` ticks, and `k=3`; the oscillator values are project-defined test conveniences, not historical calibration. It supersedes committed manifest v1 after a source-notation read error and an interrupted-interval fixture error; v1 remains preserved. Do not treat the source figures' intervening, unshown periods as observed ground truth. Because the raster symbols in Appendix B do not uniquely expose all individual-node activation values, no pixel-derived state is a gold label unless a symbol-to-node map can be independently justified from the figure and text.
3. Implement simulator and independent oracle in separate modules without shared scheduling helpers.
4. Run only the registered mechanics cases; save raw traces before analysis.
5. Recompute every expected observation independently, verify all hashes, and report each case as PASS/FAIL/UNCERTAIN/NOT_RUN.
6. Archive negative, invalid and interrupted attempts without overwriting prior results. Update README, results index and next-study decision.

No test split or external model is involved. No performance timings are to be collected or interpreted in R15. After this qualification, proceed to a separately preregistered SHRUTI-inspired H1 representation study or, if the mechanics are underdetermined, document the precise exclusion and continue with the best independently viable historical candidate. The overall Legacy Architecture Revival goal remains active.


## Post-run literature addendum

After execution, the cross-source review in [R16](R16_SHRUTI_NODE_TIMING_CROSSCHECK.md) resolved the τ-and pulse-width wording: its output is broad, comparable to period π; R15 simply did not register waveform-width scoring. The frozen R15 protocol and result are unchanged.
