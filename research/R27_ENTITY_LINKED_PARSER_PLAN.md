# R27 gold-entity-linked parser variant

Status: **SUPERSEDED BEFORE MODEL FIT; NOT_RUN**. The candidate definition below used an incomplete interpretation of the linked fields. See the amendment at the end and the replacement [slot-annotated structure plan](R27_SLOT_ANNOTATED_STRUCTURE_PLAN.md). No outcomes may be pooled with the raw-NL screen.

## Source basis

Cazzaro et al. (2025), *ZOGRASCOPE: A New Benchmark for Semantic Parsing over Property Graphs*, Findings EMNLP 2025, DOI 10.18653/v1/2025.findings-emnlp.227, §3 (PDF pp. 4240–4241), §4 (PDF p. 4242), Tables 3–5. The authors state that their transformer experiments pass gold entities to the models for perfect entity linking; Table 5 evaluates without gold entity-linking information. Their main execution-accuracy evaluation executes queries over Pole; this repository's graph reuse terms remain unresolved, so the project variant cannot reproduce execution accuracy or use the graph.

## Distinct task definition

Input is `nl_gold_linked` only, from the pinned official train member. Target is the complete Cypher AST with all literals retained (not value-stripped skeleton). This avoids the raw-NL screen's missing value-recovery target while granting gold entity linking, making the condition explicit. It remains a train-only program exact-match task, not result-equivalence or graph reasoning. `nl_bracketed` is excluded from this first variant to avoid ambiguity between linked canonical entity strings and bracket surface conventions.

## H/T/D/C/U

- **H:** Given the same gold-linked input, grouped by full value-stripped AST skeleton and exact query, a modern offline-learned representation can improve a fixed classical structured decoder's exact complete-query accuracy over lexical features.
- **T:** First audit train-only coverage and unambiguous mapping of `nl_gold_linked` to literal AST conditions. Freeze a fresh grouped fold, a compositional target representation (typed operator/property/relation/value slots) and deterministic decoder. Compare lexical extraction vs task-supervised token/slot representation with the same finite-state/slot transducer. Include raw complete-query exact match and AST semantic-slot accuracy; no graph execution.
- **D:** H1 passes this screen only if mean complete-query accuracy gain ≥3 pp and paired query-group bootstrap 95% lower bound >0, with zero invalid renderer outputs. The screen is exploratory because the shared train data was previously inspected.
- **C:** Gold entity linking makes the task conditional and easier than raw NL; exact-match penalties can punish harmless formatting. Train support may not cover relation/value combinations. A feature learner may simply memorize entity strings.
- **U:** No official split is opened in this candidate protocol. No graph execution, application latency, hidden encoder removal, H2 or H3 is claimed. Pole data rights and performance equivalence remain unresolved.

## Fold and integrity rules

- Use only the pinned train CSV; verify source SHA-256/Git blob and preserve embedded quoted newlines.
- Use `nl_gold_linked` only. Do not inspect/use official IID, compositional or length test files, or graph dump.
- Hold out exact raw `mr` groups within each full AST skeleton, keep repeated input groups indivisible, and ensure all scored classes/slot types remain supported in train.
- Archive fold row IDs and hashes only after disclosing the prior r2 row-ID deviation; never archive input or target strings.
- Freeze a new runner and independent parser/verifier before fit. Use a fresh run root. Do not tune on R27 raw-NL screen outputs.

## Decision

This plan is NOT_RUN and cannot replace the failed raw-NL contextual H1 screen. First perform the train-only source-column/profile audit and a finite slot-alphabet adequacy check; if the literal value mappings cannot be parsed deterministically from the official linked field and target AST, reject this variant before modeling. The overall research goal remains active.

## Amendment — source-field interpretation correction (2026-12-05)

The initial `nl_gold_linked` interpretation above is incomplete. A train-only inspection of records shows that `nl_gold_linked` prefixes `[Class] = grounded-value` lines; `entities` contains `xN.Class.property:value = surface-form`; and `nl_bracketed` embeds `[xN.Class.property:value]` slots inline. Both `entities` and `nl_bracketed` encode the exact distinct WHERE-slot set in all 2,905 train rows when audited against two independent Cypher parsers (4,099 distinct slots, 4,140 condition occurrences; 41 repeats). See the correction at [`zograscope_linked_field_audit_20261205_r2`](../results/zograscope_linked_field_audit_20261205_r2/CORRECTION.md).

The candidate defined above remains **NOT_RUN** and should not use `entities` as an input if the goal is to avoid directly supplying the exact target filter slots. A more defensible conditional task is `nl_bracketed` → value-stripped AST skeleton, where gold slot alignment is explicitly given and only remaining query structure is predicted. That is a separate, oracle-conditioned structure task, not full natural-language semantic parsing. It needs a new protocol and no outcomes may be pooled with the raw-NL runs.
