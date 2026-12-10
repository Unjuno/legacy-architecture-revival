# Norvig (1989) antipromiscuity source audit

Verified 2026-12-03 against the author-hosted primary PDF, DOI [10.1016/0364-0213(89)90024-4](https://doi.org/10.1016/0364-0213(89)90024-4), §8.3, printed pp. 601–603. Downloaded-PDF SHA-256: `b764cbe6deaf82120c6e19acc61640bf9c9968850166e03976f6fd1c51fb9686`.

## What the source specifies

- The motivation is to avoid excessive elaboration collisions at abstract hierarchy nodes. These candidate suggestions may later fail class-specific matching, wasting work and risking improper inferences (§8.3, pp. 601–602).
- Norvig distinguishes Charniak's static cutoff (do not pass markers to nodes above a graph-link-degree threshold `n`) from FAUSTUS's dynamic solution. For the dynamic rule, run marker passing on a representative text sample, count accumulated markers at each concept, and mark the `m` most-marked concepts as promiscuous (p. 602). The values of `m` and the representative sample are explicit discretionary choices; no default or calibration procedure is given.
- Dynamic antipromiscuity does **not** stop marker propagation to promiscuous concepts. It suppresses selected inference classes there, so the expensive sequential collision filtering/evaluation stage does less work while high-level information remains available (§8.3, pp. 602–603).
- The source explicitly says spurious **elaboration** inferences can be ruled out at promiscuous concepts (p. 603).
- A specific exception preserves a referential collision at a promiscuous concept when exactly one marker origin is explicitly marked as a reference. The Bill/John collision at `person` is rejected because neither origin is explicitly marked as a reference, while `it` can refer back to the bicycle through a high-level `physical-object` collision (p. 603).
- The section says other collision types also refuse to suggest inferences at promiscuous concepts, but does not enumerate their complete class-by-class policy in §8.3. Do not infer that all classes are either always suppressed or always retained. Resolve each class from its later inference procedure and printed examples before implementing it.

## Gap from the current prototype and fixed-K intervention

The Figure 8 recognizer and Table 3 proposer do not carry explicit origin roles such as definite/pronoun/reference, do not compute representative-sample marker counts, do not rank concepts and select top `m`, and do not apply a class-specific promiscuity policy. They currently continue to recognize paths and propose Table 3 candidates without antipromiscuity gating.

The archived `fixed_cutoff_audit_20261203/` applies a fixed unique-marker threshold **after full propagation** and suppresses every inference class at a cut concept. That is an intentionally harsh sensitivity intervention. It differs from the dynamic top-`m` rule, suppresses the reference exception, and cannot show runtime savings because propagation has already completed. Its candidate/known-witness tradeoff must not be described as a FAUSTUS antipromiscuity result.

## Historical implementation plan (completed)

This section records the minimal mechanics verification that was planned at the time. It is completed; current corpus-backed work is parked as described in [current R1 status](STATUS.md).

The completed verification implemented a caller-parameterized eligibility gate, not a learned or calibrated policy, for only source-explicit cases:

1. Non-promiscuous concepts pass through to the existing candidate proposer.
2. Elaboration and Double Elaboration candidates at promiscuous concepts are suppressed.
3. A Ref+Ref referential candidate at a promiscuous concept is retained only when exactly one origin is explicitly marked `reference`; zero or two explicit-reference origins are suppressed.
4. Propagation and accepted marker records must be identical with the gate enabled or disabled; only candidate eligibility changes.
5. For other inference classes at promiscuous concepts, return an explicit `UNSPECIFIED`/deferred status until the later source rules are audited. Never silently map unknown classes to allow or suppress.

Use hand-authored fixtures corresponding to the §8.3 examples: an elaboration collision at a high-level concept, the Bill/John `person` referential collision with no explicit reference, and the `it`/bicycle `physical-object` referential collision with exactly one explicit reference. Add a low-level unmarked control. The test checks policy wiring, not language parsing, semantic correctness, cutoff selection, performance, or H1/H2/H3.

## Source-related limits

The source describes the threshold as top `m` concepts ranked on marker accumulation over representative texts; a fixed per-node count `K` is not equivalent. The rule's class-specific policy depends on origin role and inference semantics. Without the original parser/world model, caller-provided labels remain oracle inputs. A future performance experiment would need to account for how the representative sample is selected and how cutoff construction cost is amortized, while reporting inference recall lost at cut nodes.

The source-explicit gate mechanics are completed in [`R1_ANTIPROMISCUITY_GATE_PLAN.md`](R1_ANTIPROMISCUITY_GATE_PLAN.md). A separate deterministic selector check is registered in [`R1_TOP_M_SELECTION_PLAN.md`](R1_TOP_M_SELECTION_PLAN.md). It covers only top-m ordering over supplied counts; representative corpus selection, choosing m, and class-policy completeness remain open.

## Follow-up review of other inference classes (2026-12-03)

Re-downloaded the author-hosted PDF and reviewed §8.3 (printed pp. 602–603) alongside §§9.1–9.4 (printed pp. 606–612). In §8.3, the prose explicitly names spurious elaboration inferences as suppressible and referential inferences as an exception when exactly one origin is a reference. It then says “Other collision types will be seen that also refuse to suggest an inference if they occur at a promiscuous concept,” without naming those classes there. The subsequent sections define conditions for View Application (§9.3) and Concretion/Relation Concretion (§9.4), but do not explicitly connect every such class to the promiscuity rule. Therefore those passages are insufficient evidence to turn `UNSPECIFIED` into a class-specific allow/suppress rule. The implementation remains conservative; no rules are inferred from general plausibility, class semantics, or examples at non-promiscuous concepts.

Reproduction pointer: Norvig (1989), DOI [10.1016/0364-0213(89)90024-4](https://doi.org/10.1016/0364-0213(89)90024-4), §8.3, printed pp. 602–603; §§9.1–9.4, printed pp. 606–612. PDF SHA-256 remains `b764cbe6deaf82120c6e19acc61640bf9c9968850166e03976f6fd1c51fb9686`.

The deterministic selector in `experiments/faustus_minimal/antipromiscuity.py` only ranks supplied counts. It does not derive counts from a text sample. The selector's alphabetical tie-break is an implementation convention, not a source claim. A corpus-backed study remains blocked on preregistering a representative leakage-safe sample, the operational definition of marker counts, and a defensible choice of `m`.

## Next-work decision after R8 (2026-12-04)

R8's candidate feasibility gate failed for the registered teacher/training setup (see [R8 result](../results/webnlg_relation_h1_feasibility_20261204_r3/README.md)); the official test remains unopened. This does not alter the source-derived limits above. The next R1 task is a bounded source-completeness and operationalization audit for dynamic antipromiscuity, before any corpus or runtime experiment. It must produce a candidate sampling frame with rights and leakage checks, define what counts as an accumulated marker (including duplicate/state/provenance treatment), document whether the source supports a class policy for each Table 3 inference type, and identify whether `m` can be chosen without examining confirmatory outcomes. If these cannot be justified from primary sources and permitted data, record the blocker and keep corpus-backed antipromiscuity PARKED rather than invent defaults.
