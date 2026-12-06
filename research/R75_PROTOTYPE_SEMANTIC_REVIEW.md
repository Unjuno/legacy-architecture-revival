# R75 paired-prototype semantic review

Review date: **2026-12-06**. Reviewer role: **project authoring agent (AI-assisted)**. This is an internal, provisional sentence-by-sentence truth-condition review, not an independent human annotation or adjudicated dataset. Reviewed item: [`paired_template_prototypes_v1.json`](../experiments/faustus_r75/paired_template_prototypes_v1.json), before any example generation or model fitting.

## Decisions and edits

| ID | Decision | Semantic assessment / unresolved issue |
|---|---|---|
| `cf_01` | **Corrected after role audit** | C has argument roles slot→filler-type. F has slot→actual-filler. The earlier F wording (“filler belongs to type `{b}`”) failed to state that the edge target itself was `{b}`. It was changed to “The recorded value of slot `{a}` is object `{b}`.” C and F must use distinct `{b}` entity IDs/namespaces because their target roles differ. |
| `cf_02` | **Corrected after role audit** | C has slot→filler-type; F has slot→actual-filler. The earlier F wording only described an unspecified filler as belonging to a type, which did not encode the registered `(slot, F, {b})` edge. It now says “The value occupying relation `{a}` is object `{b}`.” |
| `cf_03` | **Corrected after role audit** | C has slot→filler-type; F has slot→actual-filler. The old F wording described a stored value falling within category `{b}`, not the F edge to `{b}`. It now says “For slot `{a}`, the stored value is object `{b}`.” |
| `cf_04` | **Edited and corrected after role audit** | Changed F to “The recorded value for field `{a}` is object `{b}`.” This names the actual edge target. C’s “Whatever fills…” remains universal with a type-class target. The role difference must be preserved in pair construction. |
| `id_01` | **Edited** | Original D (“is included beneath”) was awkward. Changed it to “Class `{a}` is ordered beneath broader class `{b}` in the class hierarchy.” I remains individual-to-class membership. “Ordered beneath” should be checked for naturalness. |
| `id_02` | Retain provisionally | I assigns an object instance to a category. D makes both arguments categories and explicitly marks `{a}` as narrower than `{b}`. Catalogue/taxonomy words are label cues. |
| `id_03` | Retain provisionally | The appositive types `{a}` as individual in I and as class in D. D’s “below” states the subclass ordering; verify the relation is read as class inclusion. |
| `id_04` | Retain provisionally with concern | I asserts an individual member. D asserts a class nested as a subordinate class. “Contains” is metaphorical and may imply part-whole; a native-speaker reviewer should decide whether to replace it with explicit subclass wording. |
| `s_01` | Retain provisionally | Declaring a named relation slot asserts S. It does not assign a value or set the value type. The frame/slot reading is technical and needs review for clarity. |
| `s_02` | Retain provisionally | A schema has a named relation field. It asserts neither an F value nor a C range. “Schema” and “field” are direct lexical cues. |

## Review limits

The C/F role audit exposed a substantive annotation error in the earlier prototype versions: F target `{b}` was incorrectly phrased as a type/class. The current contract is C `(relation_slot, filler_type)` versus F `(relation_slot, actual_filler)`, and paired stories must use different target IDs/types. The corrected F forms identify `{b}` as the actual recorded object. This agent review does not establish ordinary-language entailment, annotator agreement, or that the wordings are natural. F entails existence of a value, while C alone does not; these assumptions must be explicit in graph construction and negative examples. The prototypes do not amend the registered study and cannot authorize data generation.

The paired-form lexical diagnostic is archived separately in [`r75_paired_template_prototype_audit_20261206_r1`](../results/r75_paired_template_prototype_audit_20261206_r1/README.md). Its measures are descriptive and are not semantic scores.

## Follow-up argument-role correction

The first semantic review still missed a key Table 1 role error: in the initial C/F prototypes, some F sentences said that an unspecified filler belonged to type `{b}`, but the registered F edge requires `{b}` itself to be the actual filler object. That wording did not entail `(slot, F, {b})`. The current prototype manifest explicitly stores C target role `filler_type` and F target role `actual_filler`; the F sentences now identify `{b}` as the recorded value. The pair must therefore use distinct type/value target nodes. The data-free role metadata check passes and old R1 cue overlap remains zero in the [r3 archive](../results/r75_paired_template_prototype_audit_20261206_r3/README.md). This check cannot establish that human readers infer the intended edges; sentence-level independent review remains open.
