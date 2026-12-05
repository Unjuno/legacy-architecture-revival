# R63 template semantic review

Review stage: before data generation (2026-12-05). These are project-authored synthetic candidate templates, not quotations from a corpus. Manifest: [`experiments/r63_text_to_graph/template_manifest_v1.json`](../experiments/r63_text_to_graph/template_manifest_v1.json). A normalized exact-string check against R18/R19 source template material found no exact collisions (32 R63 templates; 34 legacy strings inspected). This check does not establish semantic validity or rule out paraphrase similarity.

## Relation meanings and direction

All edges are ordered `a -> b` according to the relation definition, even when `{b}` is mentioned first in the sentence.

| Relation | Intended interpretation | Review notes |
|---|---|---|
| `contains` | container `a` includes item `b` | All eight templates concern catalog-record inclusion/nesting, avoiding a mix of physical and abstract containment. |
| `precedes` | event `a` occurs earlier than event `b` | “after”, “follows”, and “predecessor” phrases are oriented to preserve `a -> b`; all describe general sequence precedence rather than immediate adjacency. |
| `assigned_to` | unit `a` has operator/custodian `b` | All templates encode a mapping/assignment from service unit to person. |
| `derived_from` | artifact/result `a` has source `b` | “Origin”, “parent record”, “upstream basis”, and lineage wording point from product `a` to source `b`. |

## Material semantic risks

1. Several sentences remain formal catalog prose rather than ordinary language; performance is limited to this controlled register.
2. “Parent record” in `derived_from` may suggest immediate ancestry; the label must be interpreted as direct provenance, not transitive closure.
3. Predicate-specific vocabulary may permit lexical shortcuts; the held-out-lineage parser-A feasibility gate must test whether B has room to improve.

## Decision

The revised draft is **not yet approved for data generation**: each relation/rule/query currently has only eight surface templates and lacks reviewed semantic lineage groups. Expand and re-review to meet the registered minimum of 16 templates and four lineages per split, then freeze a dated amendment. Only after that may train-only generation begin. Only one reviewer is currently available in this execution context, so independent multi-reviewer agreement is not claimed. The finite vocabulary, direct-provenance interpretation, and synthetic register are explicit limitations. Run an independent automated forbidden-phrase audit and structural data audit before training. After any payload or model output is inspected, do not edit in place; version the manifest and use a fresh seed namespace.
