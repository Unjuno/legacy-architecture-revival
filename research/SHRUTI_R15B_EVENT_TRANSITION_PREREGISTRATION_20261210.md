# SHRUTI R15b event-transition mechanics preregistration

Registered 2026-12-10 before implementation. Status: **DATA-FREE MECHANICS STUDY; NO RUNTIME OR H1/H2/H3 CLAIM.** This is a corrected, bounded follow-up to R15. It tests whether an actual event-processing implementation can realize source-explicit switch dependencies. It is not a biological oscillator simulation, a reproduction of Appendix B node traces, or a performance study.

## Why this candidate was selected

The next-cycle comparison found: (1) FAUSTUS R75 is the closest natural-language H1 candidate, but its exact r9 target still lacks independent human semantic/trigger/overlap review; (2) the current WHiC-to-FraCaS Natural Logic route is parked before test/FraCaS access and must not be retuned; (3) the controlled property-inheritance A/B/C/D/E/G/O study has the clearest separated H1/H2/H3 plan but cannot generate registered examples before independent source review and its integrated temporary-runner/resource gate; and (4) another SHRUTI/HDC runtime comparison has no present basis. R15b is selected only as the smallest executable task that repairs a concrete evidence-quality gap: R15's 19/19 were direct case-formula outputs rather than simulated event traces. It does not displace the eventual FAUSTUS semantic goal.

## Source and scope

Primary source: Mani & Shastri (1992), *A Connectionist Solution to the Multiple Instantiation Problem Using Temporal Synchrony*, UPenn MS-CIS-92-05, §§4.2–4.3, printed pp. 8–12, especially Fig. 4 and the accompanying switch description. Exact report PDF SHA-256 is recorded in [R14](R14_SHRUTI_1992_PULSE_SWITCH_TRANSCRIPTION.md) and [R15 source assertions](R15_SOURCE_ASSERTIONS.md). The source supports ordered argument selectors, rejection of nonmatching phase inputs, latch transfer after the final selector, sequential ensemble enablement, duplicate inhibition/routing, left-to-right priority, and ignoring fresh instances beyond capacity. This preregistration uses only those qualitative dependencies.

All tick values and the discrete event scheduler below are project-defined. Numeric phase values act as opaque identity labels; R15b does not claim to recover the source's exact ρ-btu phase transformation or analog timing. Equal-time collisions, multiple simultaneous matching inputs, near-boundary pulse overlap, oscillator waveforms, arbitrary rules, neural activation, and Appendix B exact-node states are excluded.

## H / T / D / C / U

- **H:** For a single predicate switch with ordered, conflict-free input events, an explicit event-queue implementation produces the preregistered sequence of selector, rejection, latch, bank, duplicate, overflow and enable events and final bank state for every frozen case; a separately implemented state-transition oracle agrees on final outcomes.
- **T:** Execute the six frozen cases in [`experiments/shruti_r15b/trace_manifest_v1.json`](../experiments/shruti_r15b/trace_manifest_v1.json): fresh two-argument binding; first-argument mismatch; later-argument mismatch; duplicate tuple; fresh tuple allocated to next ensemble; fresh tuple rejected at capacity. Each case specifies initial banks, opaque phase labels, event schedule, exact expected event trace and final state. Run the event engine and independent oracle; retain raw traces and verify hashes.
- **D:** `PASS_BOUNDED_EVENT_TRANSITIONS` only if all six traces match every hand-frozen event field and all six final allocations/decisions match the independent oracle with no missing, extra or duplicate events. Any discrepancy is `FAIL`; an event requiring excluded timing arbitration is `UNCERTAIN`; unexecuted is `NOT_RUN`. A pass establishes this finite project-defined transition contract only.
- **C:** The result may follow from the explicit scheduler and small hand-authored cases; the expected traces and oracle encode the same source interpretation. Ordered ticks eliminate timing races rather than explaining them. This does not test source-faithful oscillator propagation, representation quality, semantic task accuracy, H1/H2/H3, or efficiency.
- **U:** No numeric phase map, exact neural state, complete SHRUTI circuit, Appendix B trace recovery, real workload, or hardware advantage is addressed. Generalization beyond these six conflict-free cases is unknown.

## Frozen transition contract

For each incoming candidate, an enabler starts selector 1 in the lowest eligible ensemble. Each selector compares exactly one argument's opaque candidate phase against the frozen selected phase. A mismatch records rejection and terminates that candidate. A match records acceptance and schedules the next selector one project tick later. After the last selector, a latch-transfer event carries the complete ordered tuple. The switch then routes a duplicate to its existing bank; otherwise it assigns the next bank/ensemble if capacity remains, or records overflow if full. A successful fresh allocation schedules `enable_next_ensemble` one project tick later. The event queue orders by `(tick, insertion_sequence)`; the six registered inputs have no same-tick conflict, so tie behavior is not evaluated.

The independent oracle is a separately written tuple/state procedure. It must not import the event engine or its scheduler. The manifest contains human-authored expected traces, frozen before implementation; the verifier checks both the trace and the oracle-derived final state against those expectations.

## Reproducibility and limits

Use Python standard library only. Save manifest, engine, oracle/verifier, environment, exact command, raw event traces, per-case decision, and SHA-256 manifest in a new immutable `results/shruti_r15b_event_transitions_20261210_attempt001/` directory. Preserve failures. Do not modify R15 artifacts or repeat its 19 fixtures. This cycle is not eligible for an architecture-efficiency PASS. Overall Legacy Architecture Revival remains ACTIVE / NOT COMPLETE.
