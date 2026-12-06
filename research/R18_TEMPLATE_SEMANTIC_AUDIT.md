# R18 project-authored template semantic audit

Review stage: **before generation, model download, or scoring** (2026-12-04). This is an explicit project review of the frozen [template manifest](../experiments/r18_minilm_h1/template_manifest_v1.json). It checks direction and entailment of the relation label, not naturalness or general corpus representativeness. No dataset examples or outputs existed at review time.

## Review rules

For every sentence, the graph edge is ordered `head → tail`. Text may mention the tail first, but its meaning must still entail the same edge. Templates are custom study text, not historical SHRUTI rules or benchmark quotations. Template IDs 0–3 are used only to fit B; IDs 4–7 are held out for validation/test. Parser A is registered to recognize IDs 4–5 and fail on IDs 6–7.

## Relation-by-relation findings

| Relation | IDs 0–3 (fit only) | IDs 4–7 (held out) | Direction/ambiguity assessment |
|---|---|---|---|
| `parent_of` | parent; mother/father; has child; legal parent | possessive parent; birth parent; child has head as parent; adoptive parent | All state parenthood in head→tail direction. IDs 1 and 5 specify a parent subtype but entail the broad parent relation. ID 6 places tail first while preserving head as parent. |
| `part_of` | part; component; constituent piece; portion | whole includes part; whole contains part; whole comprises part; whole has component | Head is the component/part and tail the whole in every template, including reverse textual order. |
| `located_in` | located in; lies within; found inside; occupies a place inside | tail is the place where head is situated; situated within; tail is where head is located; head position is inside tail | Head remains the contained location and tail the containing place. |
| `works_for` | works for; employed by; employee at; has tail as employer | tail employs head; job with; payroll of; tail is employer of head | Head is employee and tail employer in every template, including reverse textual order. |

## Limitations

This review is not an independent annotator agreement study. Some clauses are more formal or less common than ordinary prose (`mother or father`, `on the payroll`), so their lexical distribution may favor or disadvantage MiniLM. The relation ontology is deliberately narrow and the templates are authored by the project. If a true semantic defect is found before any generated examples are inspected, preserve this file and issue a superseding manifest with a dated correction note. After data or outputs are viewed, do not edit the frozen template set; record errors and stop/re-register with fresh data instead.
