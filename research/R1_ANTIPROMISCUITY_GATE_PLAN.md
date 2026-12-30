# R1 source-explicit antipromiscuity eligibility gate (registered before implementation)

Status: **COMPLETED — SOURCE-EXPLICIT MECHANICS PASS**. This is a mechanics test only; no dynamic threshold selection, semantic benchmark, or H1/H2/H3 result.

Primary source: Norvig (1989), “Marker Passing as a Weak Method for Text Inferencing,” DOI [10.1016/0364-0213(89)90024-4](https://doi.org/10.1016/0364-0213(89)90024-4), §8.3, printed pp. 601–603. See [`R1_ANTIPROMISCUITY_SOURCE_AUDIT.md`](R1_ANTIPROMISCUITY_SOURCE_AUDIT.md).

## H/T/D/C/U

- **H:** A caller-parameterized gate can apply only the source-explicit §8.3 rules while leaving marker propagation/accepted records unchanged: suppress Elaboration-family suggestions at promiscuous concepts; retain a promiscuous-concept Ref+Ref referential suggestion only when exactly one origin is explicitly marked as a reference; return `UNSPECIFIED` for other promiscuous classes whose full policy has not been source-audited.
- **T:** Four hand-authored cases plus a control: (1) Elaboration and Double Elaboration at a promiscuous node are suppressed; (2) Ref+Ref at a promiscuous `person` node with neither origin marked reference is suppressed; (3) Ref+Ref at a promiscuous `physical-object` node with exactly one explicit-reference origin remains eligible; (4) Ref+Ref with two explicit-reference origins is suppressed under the “exactly one” condition; (5) a non-promiscuous node passes through to ordinary Table 3 proposal. Verify accepted path records are byte-for-byte/equality unchanged when the gate is enabled. Other classes at promiscuous nodes must yield `UNSPECIFIED`, not implicit allow/suppress.
- **D:** PASS if all expected eligibility statuses match and propagation outputs are identical with gate on/off. FAIL on any mismatch. No speed or candidate-volume threshold.
- **C:** Reference-role and promiscuity labels are supplied by the fixture, not inferred from text or selected from a representative corpus. A gate result means eligibility only; semantic matching and agenda acceptance remain separate.
- **U:** Does not implement dynamic top-`m` ranking, representative-sample selection, all class-specific exceptions, origin typing/parser, KODIAK, runtime savings, or cutoff recall. Four examples cannot establish policy completeness.

## Result (2026-12-03)

Implemented in [`experiments/faustus_minimal/antipromiscuity.py`](../experiments/faustus_minimal/antipromiscuity.py); fixtures: [`scripts/verify_faustus_antipromiscuity.py`](../scripts/verify_faustus_antipromiscuity.py). The policy is downstream of path recognition and partitions suggestions into `eligible`, `suppressed`, and `unspecified`. The fixture confirms unchanged accepted path records, the two Elaboration-family suppressions, zero/one/two explicit-reference Ref+Ref cases, a non-promiscuous control, and explicit `UNSPECIFIED` for unaudited classes or missing role data. Result: **PASS** for the registered mechanics condition.

This does not establish historical failure causes, full §8.3 policy coverage, semantic accuracy, candidate-volume/runtime savings, or H1/H2/H3. Promiscuity and explicit-reference flags remain caller-supplied; unknown class rules remain visible for review.

## Implementation boundary

Use a pure policy function over `(promiscuous, inference_class, origin_reference_flags)` and apply it after path recognition but before candidate emission. Keep unknown source rules explicit. Record the source page/section on fixtures. This test establishes only wiring for the rules expressly stated in §8.3.
