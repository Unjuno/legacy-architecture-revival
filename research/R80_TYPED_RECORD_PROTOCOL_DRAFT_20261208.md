# R80 typed-record protocol draft (2026-12-08)

Status: **DRAFT_NOT_REGISTERED; NO_NEW_PAYLOAD_AUTHORIZED**. This document is an implementation-facing design draft informed by the fit-only surface audit. It does not reopen HAILFINDER, authorize the reserved development payload, or authorize confirmation/test access.

## Research question

Can a tokenizer-safe, typed serialization reduce invalid probabilistic-program output while preserving language-to-variable/state semantics on source-network-disjoint data? Keep the hypotheses separate:

* **H1:** with the executor fixed, fit-learned representations improve over a classical/closed-form representation on a frozen fresh development set.
* **H2:** structured extraction/compilation from a high-capacity teacher preserves answer quality while reducing complete serving-path cost versus that teacher. Teacher extraction cost is reported separately; no external model call is allowed at serving time.
* **H3:** after graph/program construction is supplied identically and costed consistently, the revived executor beats a simple lightweight learned baseline on the task-specific reasoning workload. Typed serialization alone cannot establish H3.

The prior R80 run failed its frozen validity gate: every A/B seed had 0/60 numeric and solver-valid QE predictions. That is a route/setup-specific development result. It is not evidence of intrinsic ProbLog or classical-architecture limits. The prior R82 synthetic typed-record attempt also failed its validity gate and cannot be repaired by tuning on its opened development records. This draft proposes a fresh split candidate already screened at metadata level; exact payload scale and adequacy remain unknown.

## Source and record separation

Use the metadata-audited source-name roles only if the full pre-run gates later pass:

* Fit: existing ALARM/ASIA/CHILD/INSURANCE/MUNIN fit records.
* Fresh development: reserved DIABETES/HEPAR2 official-train source rows.
* Confirmation: CANCER/PHYTOPHTHORA/WIN95PTS official-test source rows, opened only after a successful frozen development gate. Exclude HEPAR2 official-test, PHYTOPHTHORA official-validation, and any overlapping or previously used source rows.

The source assignment is public-held-out rather than sealed. The fit-only predicate audit (`R80_FIT_PREDICATE_SURFACE_AUDIT_20261208.md`) does not itself establish component-level adequate power or rights for a new payload access. Resolve file-level provenance/rights and train/dev/confirmation inventory before registration. If any source overlap or license uncertainty remains, park before payload.

## Typed representation v0 (proposed)

The wire format is line-oriented ASCII key/value text with an explicit record tag, fixed field order, lowercase canonical booleans, and percent-escaped UTF-8 only for values that are not canonical identifiers. The grammar must be implemented with a strict parser that rejects unknown, duplicate, missing, malformed, or out-of-order fields. No free-form Prolog fragments are allowed.

Illustrative records (not yet a frozen grammar; field spellings are still under review):

```text
type:rule; p:0.01; head:visits_asia=true; body:none
type:rule; p:0.80; head:tuberculosis=true; body:visits_asia=true
type:ad; body:none; outcomes:vertical_motion=strong_up@0.25,vertical_motion=weak_up@0.25,vertical_motion=neutral@0.25,vertical_motion=down@0.25
type:qe; evidence:visits_asia=true,tuberculosis=true; query:lung_cancer=true
```

The examples above intentionally expose an unresolved semantic issue: ProbLog's negated atom is not always equivalent to a named `false` outcome (especially for multi-valued variables). A final grammar must distinguish Boolean complement from a negative literal querying the absence of one categorical outcome. It must also preserve the original QUITE QE interpretation of evidence/query expressions. Do not implement this by normalizing all negation to `false` until equivalence fixtures pass against the pinned solver.

Semantic requirements before freezing:

1. **Rule** records preserve probability, one head variable/state, zero or more body literals, body polarity, and source-row boundaries.
2. **Annotated disjunction (AD)** records preserve a shared body and the ordered set of mutually exclusive outcomes with their probabilities; the probability mass and residual/implicit-false semantics must match the reference executor exactly. Do not silently split an AD into independent rules.
3. **QE** records contain exactly one query and a set of zero or more evidence literals. Evidence ordering is semantically irrelevant; canonical ordering may be applied only after identifiers are resolved.
4. Variables/states are typed, escaped, and validated against a namespace policy. Never infer equivalence by lossy punctuation stripping, substring match, or network-name-specific rules.
5. Compiler output uses one generic predicate family such as `holds(variable,state)` plus explicit rule/AD structure, avoiding a requirement for the decoder to invent arbitrary target predicates. The exact lowering must preserve target semantics under the pinned ProbLog version and an independently implemented oracle.
6. Sentence-to-symbol linking is a separate learned/closed-form stage. It must produce stable aliases shared across all premise and QE records in a network; a compiler cannot infer aliases from syntax alone.

This draft is intentionally not yet executable: the exact AD representation, alias-resolution contract, empty-body representation, escaping, namespace validity, duplicate handling, and probability semantics require a formal grammar and hand-derived oracle fixtures before any benchmark scoring.

## Required groups and baselines

Only after independent protocol, rights, split, and resource gates pass, compare:

* **A:** frozen classical/closed-form fit representation with the same strict compiler.
* **B:** modern fit-learned contextual representation feeding the same typed records/compiler.
* **C:** teacher-distilled/structured-transformed representation feeding the same compiler; offline teacher cost recorded.
* **D:** high-capacity teacher with its complete serving path. No teacher may be omitted from route timing.
* **E:** directly learned compact representation feeding the same compiler.
* **F/G:** supervised and distilled lightweight neural end-to-end routes with identical inputs/queries and full-path cost.
* **O:** ideal gold typed records as diagnostic only; not a practical performance claim.

Primary task metrics are solver-valid output rate, exact numeric answer accuracy on answerable queries, and undefined-probability correctness separately. Report syntax, semantic canonicalization, executor validity, and answer errors independently. Measure full path from raw text through encoding/extraction, identifier resolution, validation, compilation, reasoning, and answer decoding. Report offline preparation/training separately. Use multiple frozen seeds, independent source networks, paired intervals, full-path batch-one latency and throughput, model/artifact size, peak memory, FLOPs/operations where defensible, and per-network results. Do not label a timing delta an architecture advantage across mismatched backends.

## H/T/D/C/U and gates

* **H:** On fresh, source-disjoint networks, typed serialization with a frozen alias contract improves solver-valid QE rate over direct ProbLog generation while preserving answer accuracy; separately, does any end-to-end route satisfy project efficiency criteria?
* **T:** Before data: strict parser/compiler and oracle fixture suite using only project-authored cases, including conditional rules, negation, multi-clause/AD groups, 0–6 evidence facts, malformed syntax, unknown aliases, and probability edge cases. After full preregistration only: minimum development run with multiple seeds on the reserved development sources and independent route/oracle replay.
* **D:** Development gate requires every required seed and source stratum to meet a preregistered validity floor, answer-quality noninferiority within 1 percentage point to D, and complete-path timing/memory thresholds. The program's provisional deployment target is at least 2x end-to-end speedup, artifact size and peak memory no greater than D, and no serving-time attention. Freeze exact estimators, uncertainty intervals, and resource caps before reading new development payload. If the teacher cannot reach task adequacy, classify the comparison `UNCERTAIN/NOT_RUN`, not as a classical pass.
* **C:** Gains may come from constrained decoding, extra target structure, data leakage, easier source networks, incorrect oracle assumptions, or backend differences rather than the classical executor. A fit-only closed grammar, direct-Prolog matched model, gold-record O diagnostic, and simple MLP F/G are necessary controls. Historical failure causes remain unproven even if a new route succeeds.
* **U:** AD semantics and canonical alias learning are not frozen; candidate source counts/adequacy and file-level rights are unresolved; the public test is not sealed; cross-network uncertainty may be large; tokenizer behavior and full-path resource cost need current-runtime verification.

## Explicit decision sequence

1. Formalize grammar and exact compiler semantics on authored fixtures; build an independent literal-program oracle.
2. Verify all rules can be expressed without source-specific alias tables or held-out labels; document any unavoidable symbol inventory.
3. Audit rights and exact source-row inventory without opening new payload, and compute counts only after access is authorized by completed protocol gates.
4. Profile full count and memory under the available CPU budget; reject or reduce the design before benchmark scoring if limits fail.
5. Freeze protocol, scripts, environment, seeds, partition hash, estimands, thresholds, and immutable result directories.
6. Run only fresh development; archive every seed, including partial/failed runs, and independently replay.
7. Confirmation is a separate later gate. No confirmation is authorized by this draft.

## Current decision

The fit-only surface audit shows that a direct literal component-copy map would leave many predicate occurrences without complete matches (premise 48.4%, QE 61.2%). It does not establish that a learned contextual alias resolver will fail. Continue grammar/compiler work on authored fixtures. The fresh dev/confirmation split remains a candidate, not registered. No R80 H1/H2/H3 result changes in this draft.
