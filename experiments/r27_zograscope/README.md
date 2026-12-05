# R27 ZOGRASCOPE bounded transducer candidate

Candidate stage only. No model has been trained; no validation/test examples or graph dump have been accessed. The next frozen step is a train-only gold-query grammar/renderer mechanics audit; it is not a blind or confirmatory model evaluation. The candidate audit and train-only profile are in [`research/R27_ZOGRASCOPE_CANDIDATE_AUDIT.md`](../../research/R27_ZOGRASCOPE_CANDIDATE_AUDIT.md) and [`results/zograscope_candidate_audit_20261205_r1`](../../results/zograscope_candidate_audit_20261205_r1/README.md).

The proposed historical mechanism is a bounded weighted finite-state transducer from typed lexical/semantic slots to Cypher syntax. Any first model must be preceded by a frozen train-only protocol, deterministic query canonicalizer, independent fixture verifier, and strong lexical baseline. The published compositional test remains closed until a train-only adequacy screen passes. Pole graph execution is excluded until the assembled graph's provenance and reuse terms are verified.


The candidate's next frozen step is the gold-query grammar/renderer mechanics screen in [`R27_WFST_TRAIN_MECHANICS_PLAN.md`](../../research/R27_WFST_TRAIN_MECHANICS_PLAN.md). Its parser is a bounded subset for the official train Cypher dialect, not a general Cypher parser.


The initial registered mechanics attempt is invalid due to CSV embedded-newline loss; its failure and independent audit are preserved at [`results/zograscope_mechanics_20261205_r1`](../../results/zograscope_mechanics_20261205_r1/README.md). The R27 plan records a new-reader amendment; any corrected run uses a separate immutable directory.

## Grammar mechanics outcome

The registered newline-preserving r2 audit passes 2,905/2,905 train queries, with zero AST round-trip mismatches and an independent verifier PASS. It supports 1–3 `MATCH` clauses and preserves shared variables, filters, return projection and order/limit clauses. Attempt r1's CSV newlines defect is preserved at [`results/zograscope_mechanics_20261205_r1`](../../results/zograscope_mechanics_20261205_r1/README.md). This is output grammar coverage only; no parser accuracy, query execution, H1/H2/H3, or historical claim. Full record: [`r2 archive`](../../results/zograscope_mechanics_20261205_r2/README.md).


A separate train-only label profile finds 444 value-stripped Cypher AST labels; 85 official template IDs merge multiple schema-specific labels. A query-grouped feasibility screen can cover 400 labels / 2,803 rows while keeping one exact query group per label in train. See [`label-profile plan`](../../research/R27_TRAIN_ONLY_LABEL_PROFILE_PLAN.md) and [`profile archive`](../../results/zograscope_target_label_profile_20261205_r1/README.md).

## Target-label profile

The [train-only label profile](../../results/zograscope_target_label_profile_20261205_r1/README.md) independently confirms 444 value-stripped full-AST classes. Official `template_id` merges schema-specific outputs in 85 cases. A strict exact-query-grouped within-label split can cover 400 classes / 2,803 rows while keeping all repeated NL intact; 44 labels / 102 rows remain train-only. No parser was fit, and no test split was opened.
