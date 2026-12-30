# R75 next candidate design proposal

Status: **DESIGN PROPOSAL / SOURCE-SCOPE CLARIFICATION REGISTERED / NO DATA GENERATED** (2026-12-06). See [Amendment 003](R75_PREREGISTRATION_AMENDMENT_003.md).

## Decision from the v7 pre-data audit

Do not generate corpus examples from v7. It has 140 templates with all semantic reviews pending, and its I/D/S/C wording was inherited from the rejected v1 candidate. This is sufficient to keep the freeze gate closed.

The grouped lexical diagnostic (90.0% word-unigram and 93.3% character 3–5gram accuracy on the 60 training templates) shows that label identity is recoverable from the authored wording. It does **not** establish leakage or invalidate the task: I/D/S/C/F denote different relations, and their meanings necessarily have lexical realizations. The diagnostic is not a preregistered numeric gate. In particular, it does not show whether the frozen parser A will exceed the 99.5% ceiling criterion on held-out lineages, nor whether MiniLM B will improve over A. Those questions require the registered development experiment, which is not yet admissible under the current freeze gate.

## Proposed next step

Create a new candidate under the already registered source-scope amendment and any additional pre-data amendment needed for changes, rather than edit v7 in place. Preserve the five Norvig Table 1 edge definitions, current sample totals, lineages, model seeds, H1 gates, and cost boundary unless a new amendment states a source-grounded reason to change them. Before freeze, replace the fixed query's “as Concretion?” wording with a generic candidate-collision question or explicitly document the phrase as shorthand: Table 3 assigns both Concretion and Relation Concretion to the same Elaboration/Filler path pairing, and this study does not rank or choose between them.

1. Do not use the legacy v2–v7 builder, which copies I/D/S/C wording from rejected v1. Write exact paired lineage families from the edge truth conditions, not by copying v1/v7 sentences. Pair I/D and C/F with the same entity names where their argument roles permit it; explicitly type individual, class, relation slot, filler type, and actual filler in the scenario metadata.
2. Vary syntactic constructions across lineages while keeping each relation's directed arguments and single-edge truth condition explicit. Avoid assigning one label a unique document frame, subject position, or punctuation pattern. Do not force identical wording where that would change the truth conditions.
3. Require an independent reviewer to annotate each of the 140 exact forms for entailment, extra implied edges, direction, ordinary-language naturalness, and non-entailments. Preserve disagreements and revisions. The project-author review remains separate and cannot satisfy this gate.
4. Run registered overlap, near-duplicate, label-cue, and train-only grouped lexical diagnostics only after a full candidate is assembled. Report them descriptively; do not add a numeric cutoff after seeing candidate scores. The already viewed v1/v7 drafts cannot be reused as held-out confirmation material.
5. Before validation generation, freeze the registry and parser A, then use only the preregistered development procedure to decide whether A is below its ceiling, B meets its adequacy floors, and O is correct. A failure leaves confirmation ungenerated.

The paired word-level classifier is a useful indication that the relation meanings are visible in the sentence forms; it is not a substitute for the registered parser A or a reason by itself to alter an H1 threshold. The material threat to the current candidate is the missing independent semantic review and inherited rejected wording. If an independent reviewer is unavailable, keep the data-generation gate closed and continue with source or implementation work that does not depend on that review.

## Hypothesis and status boundary

Amendment 003 clarifies that the endpoint is candidate-collision target accuracy, not accepted-inference quality, and that the target set is shared by both Table 3 suggestion-class names. It changes no numerical threshold or sample count. R75 remains H1-only. H2 and H3 remain NOT_RUN; no result here establishes a historical failure cause or an efficiency advantage. The overall Legacy Architecture Revival objective remains **ACTIVE**.

## Reproducibility requirements before registration

- Amendment must be committed before candidate text is evaluated.
- Candidate, exact rendered-form manifest, source hashes, reviewer protocol, overlap audit, and analysis commands must be versioned.
- Preserve all prior drafts and diagnostic archives; write a new immutable result archive.
- Do not generate train, validation, confirmation, model-output, or evaluation rows before the registry, semantic review, and implementation gate are approved.

## Data-free runtime preflight

The [runtime readiness audits r1/r2](../results/r75_runtime_readiness_20261206_r1/README.md) and [r2 padding comparison](../results/r75_runtime_readiness_20261206_r2/README.md) confirm the pinned ONNX/tokenizer hashes and dedicated R75 lock in a local CPU environment. On one neutral input, dynamic length 13 changed the pooled quantized output from the fixed length-128 route (cosine 0.9931); manually right-padding back to 128 reproduced it exactly. Amendment 004 now freezes the artifact-default 128 padding. The host exposes five logical CPUs under KVM and no readable frequency governor; this is not the future frozen H1 environment or a speed result. The next runner must account for the full 128-token B path.

## Addendum — current candidate status (2026-12-06)

This proposal records the design decision made after the v7 audit; its original “proposed next step” predates the current registry and is not the current candidate identity. Candidate v8 r7 now exists and refreshes r6's stale source-crosswalk hash while retaining r6's exact wording and role metadata. Its independent mechanical audit reports 140 normalized-unique forms, zero registered prior-cue overlaps, zero near-duplicate triggers, and 142 label-exclusive word types. The exclusivity count is descriptive and requires human inspection; it is not a frozen leakage criterion. All 140 independent semantic decisions remain pending, so r7 is still draft and `FAIL_DO_NOT_GENERATE`. No benchmark examples, fit outputs, validation scores, or confirmation data have been created. See the [r7 audit](../results/r75_template_candidate_v8_20261206_r7/README.md), [review packet](R75_CANDIDATE_V8_R7_REVIEW_PACKET.md), and [blank workbook](R75_CANDIDATE_V8_R7_REVIEW_WORKBOOK.csv). The wording-generation recommendations above remain design guidance; they do not authorize bypassing the independent review gate or retroactively classify prior diagnostics as r7 evidence.
