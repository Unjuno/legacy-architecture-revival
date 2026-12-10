# R75 template registry audit specification

Status: **DESIGN SPECIFICATION / NOT A TEMPLATE REGISTRY / NO DATA GENERATED** (2026-12-06). This elaborates existing R75 requirements and Amendment 002; it does not change sample sizes, H1 thresholds, hypotheses, or approve the ten wording probes.

## Exact Table 1 edge roles

Every rendered sentence must assert exactly one directed primitive edge, with the roles below. The IDs `{a}` and `{b}` are distinct within the fact. Do not infer reverse edges or additional primitive links unless they are separately stated in a separately labeled sentence.

| Label | Directed source role | Directed target role | Truth condition to render |
|---|---|---|---|
| `I` | individual / instance | class | source is a particular member of target class |
| `D` | subclass / narrower class | superclass / broader class | source class is a subclass of target class |
| `S` | frame / class | relation slot | source has the named relation slot |
| `C` | relation slot | admissible filler type (class) | every possible filler of source slot belongs to target type |
| `F` | relation slot | actual filler object | target is the specific value assigned to source slot |

**Critical C/F constraint:** C target `{b}` denotes a type/class; F target `{b}` denotes the actual value object. Paired C/F forms may share a slot identifier and syntax, but must use different target entities typed for those roles. A sentence such as “the filler of slot A belongs to type B” does not state `(A,F,B)`; it relates an unspecified filler to a type and is invalid as an F template. F must directly identify the target value, for example “the recorded value of slot A is object B.” If an F sentence also asserts that B belongs to a class, that is an extra `I` edge and must not be silently included in a single-edge row.

The registered path halves depend on these roles:

- Elaboration: origin individual → `I` → class → `D*` → class/frame → `S` → slot → `C` → type → `D*` → collision class.
- Filler: origin actual value → `F^-` → slot → `S^-` → frame/class → `I` → class → `D*` → collision class.

This path crosswalk is why the F target-type mistake invalidated the initial prototype wording. Every generated story must make these node roles and edge directions explicit in structured gold, while the models receive only raw text.

## Registry shape and split integrity

The frozen registry will have exactly 28 semantic lineages, partitioned 12 train / 8 validation / 8 confirmation. Each lineage has exactly one reviewed template per label `I,D,S,C,F`, for 140 forms total. A lineage's five forms stay together in one split. No exact, normalized, or near-duplicate template family may cross splits. Identify the primary lexical trigger(s) for each form, report their train/dev/confirmation overlap, and review overlap as a potential shortcut; common grammar and necessary relation vocabulary are not automatically leakage. All templates are project-authored; license metadata is CC0-1.0.

For balanced row counts, designate the high-count lineage set once per split and reuse it for all five labels:

- Train: 8 of 12 lineages receive 167 rows per label and 4 receive 166, totaling 2,000 per label.
- Validation: 4 of 8 lineages receive 63 rows per label and 4 receive 62, totaling 500 per label.
- Confirmation: all 8 receive 125 rows per label, totaling 1,000 per label.

This preserves row totals and balances template lineage across labels. The exact high-count lineage IDs must be fixed in the registry before generation. CV folds group the whole training lineage.

## Per-template semantic review fields

The frozen machine registry must bind the current R75 plan, Amendments 001–005, Norvig source crosswalk, and this audit specification by SHA-256. It must store, for every exact surface form:

- immutable `template_id`, `lineage_id`, split, label, and source citation to Norvig Table 1;
- exact sentence template and unique argument placeholders;
- source and target role types from the table above, plus the exact surface order of `{a}` and `{b}` (these placeholders always map to graph source and target respectively, even when `{b}` appears first);
- a plain-language truth condition and a statement of what the form does **not** entail;
- its paired C/F and I/D contrast IDs where applicable;
- word order/voice/negation/relative-clause/modifier tags;
- reviewer role, review date, decision, revisions and rationale.

Reviewers must flag existential presupposition, generic readings, class/individual ambiguity, type-versus-instance entailment, metaphorical containment, and any sentence that states more than one primitive. In particular, a definite F description must correspond to an actual F edge; a C sentence alone must not create an actual value edge.

## Mechanical audit before data generation

The independent registry verifier must fail closed on any of the following:

1. Not exactly 28 lineages × 5 labels, or the split counts are not 12/8/8.
2. Missing/duplicate IDs, non-unique placeholders, split/lineage mismatch, stale/missing registered-document hashes, or a mismatch between declared and actual surface argument order.
3. Argument roles or edge orientation contradict the role table, especially C/F target roles.
4. A paired contrast does not use a shared relation slot where required, or mistakenly reuses a type target as an F value target.
5. Exact or normalized duplicate form; exact/near-duplicate or registered cue-string overlap with prior R1/R18/R19/R61/R63 project templates. Read template registries/cue manifests only for this audit, not their closed generated result data. Report cross-split primary-trigger reuse separately; shared function words and unavoidable role vocabulary need semantic adjudication rather than automatic rejection.
6. Lineage row allocations do not sum to the registered per-label totals, or any label differs in its high-count lineage set.
7. Entity substitution round-trips to the declared source/target spans without changing roles. An independently implemented graph generator/verifier recomputes structural gold labels without calling the sentence renderer. Natural-language entailment is a separate documented human review; code cannot certify it from string matching alone.

For the implementation, normalized-template `SequenceMatcher` ratio ≥0.90 is a conservative near-duplicate review trigger, not an automatic semantic judgment. Each flagged pair needs a human reviewer decision `DISTINCT` with rationale or must be rewritten; otherwise the registry freeze gate fails. This diagnostic rule is fixed before the replacement registry is created.

Lexical cue statistics (label-exclusive tokens, train-only unigram and simple TF-IDF baselines, per-lineage generalization) are design diagnostics. They must be reported before validation generation and interpreted with the semantic review: a word can be unique because it names an essential relation meaning, so counts alone do not prove leakage. If the project chooses a numeric shortcut cutoff, register it before computing those candidate statistics; no threshold is created by this specification.

## Current status

The v8 r1/r2 registries remain historical draft candidates; r1's old-cue overlaps are preserved, and r2's four wording changes have not received independent semantic review. Amendment 005 freezes a proposed deterministic 25-edge validation/confirmation cluster topology, query subtype mix, split RNG seeds, label-order pool allocation and row allocation. v8 r3 is preserved with a stale Amendment 005 binding; v8 r4 is superseded after a protocol-document update; v8 r6 binds the current contract and remains draft with all 140 human reviews pending. No train, validation, confirmation, model-output, or evaluation rows exist. See [prototype semantic review](R75_PROTOTYPE_SEMANTIC_REVIEW.md) and [paired probe r3 audit](../results/r75_paired_template_prototype_audit_20261206_r3/README.md).
