# R63 template semantic review

Review stage: before data generation (2026-12-05). These are project-authored synthetic candidate templates, not quotations from a corpus. Manifest: [`experiments/r63_text_to_graph/template_manifest_v1.json`](../experiments/r63_text_to_graph/template_manifest_v1.json). The current manifest has 16 fact templates per relation, 16 rules and 16 queries. The normalized exact-string overlap audit is a separate structural check and neither establishes semantic validity nor rules out paraphrase similarity. One primary review is documented; no independent human agreement is claimed.

## Relation meanings and direction

All edges are ordered `a -> b` according to the relation definition, even when `{b}` is mentioned first in the sentence.

| Relation | Intended interpretation | Review notes |
|---|---|---|
| `contains` | container `a` includes item `b` | All eight templates concern catalog-record inclusion/nesting, avoiding a mix of physical and abstract containment. |
| `precedes` | event `a` occurs strictly earlier than event `b`, with no implication of immediate adjacency | “after” and “follows” phrases preserve `a -> b`; the two predecessor/adjacency-risk templates were rewritten to explicit earlier-than statements. |
| `assigned_to` | unit `a` has operator/custodian `b` | All templates encode a mapping/assignment from service unit to person. |
| `derived_from` | artifact/result `a` has direct source `b` | The four parent/ancestry/inheritance-risk surfaces were rewritten to say direct source; all wording points from product `a` to source `b`. |

Composition axioms are stipulated by this artificial benchmark. A rule explicitly licenses its head edge even when the relation combination would be odd as a real-world or commonsense inference. The task therefore measures extraction and formal rule execution under a supplied symbolic theory, not natural entailment.

## Material semantic risks

1. Several sentences remain formal catalog prose rather than ordinary language; performance is limited to this controlled register.
2. Relation predicates have a narrow synthetic meaning. Composition combinations are axioms supplied by the benchmark and must not be read as natural semantic compatibility.
3. Predicate-specific vocabulary may permit lexical shortcuts; the held-out-lineage parser-A feasibility gate must test whether B has room to improve.

## Review log for all manifest templates

Review convention: edge order is `(source,target)`; template placeholders are rendered mechanically; rule sentences preserve `X -> Y -> Z` and infer `X -> Z`; query sentences preserve ordered endpoints `{a},{b}`. All statements belong to a deliberately formal synthetic register.

| Family | Entries reviewed | One primary review finding | Status |
|---|---:|---|---|
| contains | 16 | Each template encodes outer/container `{a}` to included/member `{b}`, including target-first wording. | PASS |
| precedes | 16 | Each template encodes strict earlier-than `{a}` to `{b}`. Entries 03 and 13 were revised to exclude adjacency implication. | PASS after wording edits |
| assigned_to | 16 | Each template encodes service unit/workstation `{a}` to operator/agent `{b}`. | PASS |
| derived_from | 16 | Each template encodes artifact/output `{a}` to direct source `{b}`. Entries 03, 04, 07, and 14 were revised to avoid parent/ancestry/transitive ambiguity. | PASS after wording edits |
| rule | 16 | Every template preserves premises `{p1}(X,Y)`, `{p2}(Y,Z)` and conclusion `{p3}(X,Z)`; universal or imperative wording is read as a stipulated task axiom. | PASS |
| query | 16 | Every template asks whether the ordered atom `{p}({a},{b})` follows under the supplied facts/rule. | PASS |

The wording edits are contained in the current manifest. Independent symbolic validation is a separate control and does not count as another human semantic review.

## Decision

**Primary review complete for 96 surfaces; no independent human agreement.** The revised manifest still requires structural/overlap audit, renderer checks, and independent row/closure verification before any corpus can be generated. The finite vocabulary, stipulated rule semantics, and controlled register bound the claim to formal synthetic extraction and one-step reasoning. After a corpus or model output is inspected, any semantic change requires a versioned manifest and fresh seed namespace.
