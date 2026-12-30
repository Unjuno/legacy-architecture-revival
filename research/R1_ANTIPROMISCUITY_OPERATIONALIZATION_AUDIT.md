# R1 dynamic antipromiscuity operationalization audit

Status: **COMPLETED — BLOCKED_SOURCE_OR_DATA_GAP** (2026-12-04). This is a source and protocol audit, not a performance experiment. It accessed no benchmark labels, dataset examples, or evaluation split.

## Purpose and provenance

Determine whether Norvig's dynamic antipromiscuity proposal can be operationalized as a reproducible, leakage-safe study with the sources and implementation available here. The primary source is Norvig (1989), “Marker Passing as a Weak Method for Text Inferencing,” *Cognitive Science* 13, 569–620, DOI [10.1016/0364-0213(89)90024-4](https://doi.org/10.1016/0364-0213(89)90024-4), §8.3, printed pp. 601–603. Pinned author-hosted PDF SHA-256: `b764cbe6deaf82120c6e19acc61640bf9c9968850166e03976f6fd1c51fb9686`. Related source review: [R1 antipromiscuity source audit](R1_ANTIPROMISCUITY_SOURCE_AUDIT.md).

## H/T/D/C/U

- **H:** The source and an explicitly rights-cleared representative corpus either provide enough information to define (i) marker accumulation, (ii) a leakage-safe representative sample and (iii) a defensible top-`m` selection protocol, or they do not. The audit is not predicated on finding a feasible operationalization.
- **T:** Re-read only the pinned primary source and existing source-transcription artifacts; enumerate every representation decision needed to reproduce §8.3 (marker identity, state/provenance deduplication, corpus unit, concept identity across texts, sample size/selection, cutoff `m`, tie handling, class-specific eligibility, and cost amortization). Check candidate corpora only through published rights/provenance metadata; do not download examples or inspect labels. For each item classify `SOURCE_SPECIFIED`, `SOURCE_DISCRETIONARY`, `UNSPECIFIED`, or `REQUIRES_EXTERNAL_PROTOCOL`, with page-level source pointer and implementation consequence. Then decide if a no-leakage pilot can select `m` while preserving an untouched, independently sourced confirmatory set.
- **D:** `OPERATIONALIZABLE_FOR_PILOT` only if a rights-cleared source frame, marker-count definition, fixed sample-selection procedure, top-`m` calibration rule, tie handling and full Table 3 class policy can all be specified before outcome inspection. Otherwise `BLOCKED_SOURCE_OR_DATA_GAP` with a list of unresolved decisions and no corpus/runtime claim. Any source ambiguity remains explicit; no local convention is promoted to a historical rule.
- **C:** A modern benchmark could impose defensible engineering conventions even if Norvig left them open; that would test a newly specified variant, not reproduce the historical method. Conversely, inability to recover original KODIAK/parser data does not prove that the approach is inherently unimplementable.
- **U:** This audit cannot assess candidate reduction, recall, latency, memory, H1/H2/H3, or historical performance. It is based on one primary paper and available public metadata, and source discretion can support several plausible modern variants.

## Fixed constraints

1. Do not access official test splits or viewed R8 development examples for cutoff design.
2. Do not infer unspecified class rules from general plausibility or modern intuition.
3. Keep static degree cutoffs, the existing post-hoc fixed-K intervention, and the source's dynamic top-`m` mechanism distinct.
4. If feasible, register any corpus-backed protocol and all thresholds before reading candidate outcomes; otherwise mark the line parked.
5. Report setup/representative-sample cost separately from query-time savings and include complete propagation cost.

## Reproduction record

## Audit outcome (2026-12-04)

The audit was completed using the pinned primary-source review in [R1_ANTIPROMISCUITY_SOURCE_AUDIT.md](R1_ANTIPROMISCUITY_SOURCE_AUDIT.md), the implementation boundary in [R1_FAUSTUS_IMPLEMENTATION_SPEC.md](R1_FAUSTUS_IMPLEMENTATION_SPEC.md), and the existing rights audits. No dataset examples or labels were opened.

| Requirement | Finding | Status |
|---|---|---|
| Marker accumulation identity and duplicate treatment | Norvig refers to markers accumulated at concepts but the available description does not fully define whether counts mean marker tokens, unique origins, marker-state/property records, or how reconvergent paths count. The current runner retains provenance and merges selected product states; that is a project implementation convention. | `UNSPECIFIED` |
| Concept identity across representative texts | Requires a shared KODIAK/world-model concept inventory and stable cross-text identity; no source corpus/world model or identity protocol is present. | `REQUIRES_EXTERNAL_PROTOCOL` |
| Representative sample | The paper says to use representative texts, but does not define corpus, sampling frame, sample size, or selection procedure. Existing candidate corpora either have incompatible task semantics, unresolved rights, or are not licensed for redistribution; WebNLG+ is a curated RDF verbalization corpus rather than a documented representative sample of general text understanding. | `SOURCE_DISCRETIONARY` / no eligible frame established |
| Top-m value and ties | The paper explicitly leaves `m` discretionary. Its tie handling and calibration rule are not specified. | `SOURCE_DISCRETIONARY` |
| Full Table 3 class policy at promiscuous concepts | Source explicitly suppresses Elaboration-family candidates and describes a narrow Ref+Ref exception; it says other collision types may also be refused but does not enumerate a complete per-class policy. Current source audit therefore correctly returns `UNSPECIFIED` for remaining cases. | `UNSPECIFIED` |
| Outcome-independent cutoff calibration | Without an identified representative sample and predeclared objective (e.g., candidate reduction constrained by retained reference inferences), selecting `m` from outcomes has no non-arbitrary rule. No independent, rights-cleared corpus and untouched confirmation design is currently established. | `REQUIRES_EXTERNAL_PROTOCOL` |

**Decision: `BLOCKED_SOURCE_OR_DATA_GAP`.** The historical dynamic policy cannot presently be reproduced as a unique algorithm from the source, and a full corpus/runtime study would require modern conventions that would constitute a new variant. A future variant can be studied if its conventions are explicitly labeled, rights-cleared, and preregistered before outcomes. Do not use R8's viewed development data or bAbI test for this purpose. The next work should move to another source-grounded classical mechanism or a distinct dataset/representation hypothesis; this operationalization audit does not close R1 or the overall goal.

Reproduction: read the pinned PDF DOI/hash and cited implementation/rights audits; no code execution or data access. This is a documented source/data blocker, not a performance finding.
