# R80 fit target AST audit (2026-12-08)

Status: **FIT_ONLY_AST_DESCRIPTIVE**. The pinned ProbLog 2.3.0 parser accepted all 583 already-used fit targets. This is a syntax/shape inventory only; parser acceptance does not validate a typed conversion or its semantics.

## Findings

The 430 premise targets comprise 405 conditional forms: 271 conditional annotated-disjunction AST roots and 134 ordinary clauses. The remaining premise targets contain 20 unconditional annotated disjunctions and five other probabilistic fact roots. There are 291 annotated-disjunction groups with 1,131 outcomes; group sizes are 2 (14), 3 (51), 4 (182), 5 (42), and 6 (2). Across premise targets there are 1,270 probabilistic atoms.

The 405 conditional premise roots contain 944 body literals: 42 one-literal, 187 two-literal, and 176 three-literal bodies; 76 body literals are negated. QE has 153 rows and 544 top-level terms, comprising 391 evidence facts and 153 queries. The AST scan found 79 negated evidence facts and 24 negated queries. The earlier fit-only audit found no QE with more than six evidence facts.

Probabilistic predicate signatures span arities 0, 1, and 2 in premise targets (51 distinct signatures); QE atom signatures span arities 1 and 2 (42 distinct signatures). The audit finds 76 distinct ground argument constants in premise and 58 in QE. Examples include numeric values and quoted categorical values with punctuation such as `'<5'`, `'>12'`, `'0-3-days'`, and `'4-10-days'`.

## Consequence for the typed representation

The current mechanics prototype validates lowercase alphanumeric/underscore identifiers and maps records to `state(variable,value)`. It does **not** yet provide a lossless encoding for all observed constants or a contract explaining how zero-, one-, and two-argument atoms map to variable identity, entity arguments, and state values. The generic representation remains viable only if that mapping is injective or otherwise proves semantic equivalence for the task; the AST counts do not justify collapsing argument roles.

Before connecting any model or new split, define a canonical, collision-free atom/argument representation covering bare predicates, unary predicates, and binary predicates with numeric and quoted atoms. Then implement a bidirectional AST-to-IR round trip on the existing fit targets and compare answers from original vs compiled programs in the pinned solver. This fit-only exercise must preserve source hashes and be reported as fit conformance, not held-out generalization. Also separate learned language-to-symbol linking from deterministic serialization and cost both in any future end-to-end evaluation.

## H/T/D/C/U

* **H:** What target language forms must the typed schema represent before any dataset experiment is valid?
* **T:** Parse every existing fit target with pinned ProbLog 2.3.0, enforce fit-only source identity, and count root/AD/body/QE/signature/argument shapes.
* **D:** All 583/583 rows parse. The observed arities, punctuation-bearing values, body sizes and AD cardinalities are requirements for a faithful adapter, not performance metrics.
* **C:** AST shape may overstate what a minimal IR needs if there is a proven lossless canonicalization; source predicates may use positional conventions whose semantics can be derived from the graph schema; parser success could mask target-generation provenance errors.
* **U:** No AST-to-IR compiler equivalence, held-out alias resolution, model, efficiency comparison, or independent semantic labeling. This audit is not evidence for historical causation or H1/H2/H3.

Attempt history and raw counts are preserved in [attempt005](../results/r80_fit_target_ast_audit_20261208_attempt005/README.md). Attempts 001–004 are retained but superseded or failed; their counts must not be cited. The R80 typed-record protocol remains DRAFT_NOT_REGISTERED and authorizes no new payload access. Overall research objective remains **ACTIVE / NOT COMPLETE**.
