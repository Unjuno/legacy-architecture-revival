# R75 paired-prototype semantic review

Review date: **2026-12-06**. Reviewer role: **project authoring agent (AI-assisted)**. This is an internal, provisional sentence-by-sentence truth-condition review, not an independent human annotation or adjudicated dataset. Reviewed item: [`paired_template_prototypes_v1.json`](../experiments/faustus_r75/paired_template_prototypes_v1.json), before any example generation or model fitting.

## Decisions and edits

| ID | Decision | Semantic assessment / unresolved issue |
|---|---|---|
| `cf_01` | Retain provisionally | C quantifies over possible fillers; F asserts a recorded filler. Ensure the later synthetic graph has an actual F edge for every F sentence and does not treat the C constraint as asserting an actual value. |
| `cf_02` | Retain provisionally | “Any object that can occupy” states a universal constraint. “The object occupying” presupposes an actual occupant; the generator must supply one. |
| `cf_03` | Retain provisionally | “All permitted values” is the C range constraint; “the stored value” is one F assignment. “Permitted” and “stored” are still lexical cues that must be balanced/reported. |
| `cf_04` | **Edited** | Original F (“The item filling…”) did not clearly mark an actual stored assignment. Changed it to “The recorded item filling field `{a}` belongs to class `{b}`.” C’s “Whatever fills…” remains universal. Definite/recorded language still needs a native-speaker check. |
| `id_01` | **Edited** | Original D (“is included beneath”) was awkward. Changed it to “Class `{a}` is ordered beneath broader class `{b}` in the class hierarchy.” I remains individual-to-class membership. “Ordered beneath” should be checked for naturalness. |
| `id_02` | Retain provisionally | I assigns an object instance to a category. D makes both arguments categories and explicitly marks `{a}` as narrower than `{b}`. Catalogue/taxonomy words are label cues. |
| `id_03` | Retain provisionally | The appositive types `{a}` as individual in I and as class in D. D’s “below” states the subclass ordering; verify the relation is read as class inclusion. |
| `id_04` | Retain provisionally with concern | I asserts an individual member. D asserts a class nested as a subordinate class. “Contains” is metaphorical and may imply part-whole; a native-speaker reviewer should decide whether to replace it with explicit subclass wording. |
| `s_01` | Retain provisionally | Declaring a named relation slot asserts S. It does not assign a value or set the value type. The frame/slot reading is technical and needs review for clarity. |
| `s_02` | Retain provisionally | A schema has a named relation field. It asserts neither an F value nor a C range. “Schema” and “field” are direct lexical cues. |

## Review limits

The edited wording must receive independent language review before a full registry can be frozen. This agent review does not establish ordinary-language entailment, annotator agreement, or that the wordings are natural. In particular, F truth conditions entail existence of a value, while C alone does not; those assumptions must be explicit in graph construction and negative examples. The prototypes do not amend the registered study and cannot authorize data generation.

The paired-form lexical diagnostic is archived separately in [`r75_paired_template_prototype_audit_20261206_r1`](../results/r75_paired_template_prototype_audit_20261206_r1/README.md). Its measures are descriptive and are not semantic scores.
