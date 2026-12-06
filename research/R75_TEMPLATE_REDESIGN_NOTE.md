# R75 template redesign note — paired semantic contrasts

Status: **DESIGN WORK / NOT PREREGISTERED / NO DATA GENERATED** (2026-12-06).

## Why this design step

The first 140-form registry candidate was rejected before data generation. Its [data-free audit](../results/r75_template_candidate_audit_20261206_r1/README.md) found six phrases matching old R1 cues and 49 recurrent words exclusive to one label. Some are legitimate semantic vocabulary, but the audit cannot distinguish necessary meaning from an exploitable surface shortcut. The next candidate should make the decisive contrast explicit and paired, then measure how much remains recoverable from word presence alone before deciding whether the H1 study is informative.

## Proposed paired-form constraints

1. **C/F pairs:** keep the relation-slot argument and most syntax fixed, but distinguish target roles: C is `(slot, filler_type)` and F is `(slot, actual_filler)`. Use separate target IDs/namespaces for the type and the actual value. C must assert that all admissible values of a slot have a type; F must directly identify a specific recorded value. Never phrase F as an unspecified filler belonging to a class; that fails to identify the F edge target.
2. **I/D pairs:** keep class vocabulary and argument IDs fixed. I must type the first argument as an individual and assert its class membership; D must type the first argument as a class and assert a subclass relation to the broader class. Do not let a generic “is a member of” phrase stand in for both.
3. **S controls:** describe slot existence or declaration without asserting any particular value or its permitted type. Reuse the same slot vocabulary as C/F where the statement remains semantically one primitive.
4. Vary voice/order and surrounding neutral context across held-out lineages, but keep all transformations paired with their directed graph edge. Review each exact sentence before freeze.
5. Run a train-only bag-of-words and exact cue audit on the frozen candidate before any validation generation. It is a design diagnostic, not a result about MiniLM or human understanding. If it classifies labels at near-ceiling from one cue, redesign or explicitly narrow the claim before data.

## Tiny wording probes (illustrative, not a manifest)

| Contrast | Form A | Form B | Intended distinction |
|---|---|---|---|
| C/F | “Every admissible value recorded for slot `{a}` belongs to type `{b}`.” | “The recorded value of slot `{a}` is object `{c}`.” | all possible fillers have a type versus the slot's specific value; target roles differ |
| C/F | “Whatever fills relation `{a}` must belong to class `{b}`.” | “The recorded value of relation `{a}` is object `{c}`.” | universal admissibility versus a specific assignment; `{b}` is a type and `{c}` is an actual value |
| I/D | “Individual `{a}` is included among the members of class `{b}`.” | “Class `{a}` is included beneath broader class `{b}`.” | individual membership versus subclass ordering |
| I/D | “The catalog records object `{a}` as a member of category `{b}`.” | “The taxonomy records category `{a}` as a narrower class than `{b}`.” | instance-to-class versus class-to-class |
| S/C/F | “Frame `{a}` declares relation slot `{b}`.” | “Every value that fills slot `{a}` belongs to class `{b}`.” / “The recorded value of slot `{a}` is object `{c}`.” | slot existence versus type constraint/value assignment; C and F targets have different roles |

These examples are not accepted templates. Several may still expose direct lexical clues or encode more than one primitive; only exact semantic review and the registered overlap/shortcut diagnostics can resolve that.

## Next gate

Build a new candidate registry from explicitly paired lineage families. Audit exact/near-duplicate/cue overlap against prior template manifests and report per-label lexical cues. Have a human semantic reviewer inspect all rendered forms and truth-condition pairs. If adequate paired wording cannot be produced without making the relation labels explicit, stop R75 before data and reconsider whether this is a meaningful representation-learning task; keep H1/H2/H3 and the overall project status separate.

This note does not alter Amendment 002's sample counts, hypotheses, or gates. No candidate data, model outputs, validation rows, or confirmation rows exist.

## Paired prototype audit

A small set of eight C/F and I/D wording pairs plus two S controls is stored at [`paired_template_prototypes_v1.json`](../experiments/faustus_r75/paired_template_prototypes_v1.json). A data-free word-overlap and old-cue scan found zero prior R1 cue substring hits after revising two forms; pairwise word-set Jaccard ranges 0.27–0.60 for C/F and 0.30–0.57 for I/D. This only measures text overlap. The provisional project-author semantic review and unresolved definite-value/metaphorical-containment concerns are in the [audit archive](../results/r75_paired_template_prototype_audit_20261206_r1/README.md). No forms are approved and no rows have been generated.

The project-author semantic review is in [`R75_PROTOTYPE_SEMANTIC_REVIEW.md`](R75_PROTOTYPE_SEMANTIC_REVIEW.md). A follow-up role audit found and corrected that F must identify an actual value as `{b}`, while C's `{b}` is a filler type; paired rows therefore require distinct target nodes. It also changed `cf_04` to mark a recorded value and `id_01` to improve the D wording. The data-free role/cue scan remains a design diagnostic only; see [r3 archive](../results/r75_paired_template_prototype_audit_20261206_r3/README.md). Independent language review remains outstanding.
