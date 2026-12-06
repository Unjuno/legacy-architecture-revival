# R75 Parser A train-only prototype screen r1

Status: **PRE-EVALUATION DEVELOPMENT DIAGNOSTIC / NOT A FROZEN BASELINE / NO CORPUS ROWS** (2026-12-06).

This screen uses only the 60 template strings from the 12 training lineages in candidate v8 r6. It substitutes fixed synthetic entity tokens and runs each fixed rule set on 5-fold GroupKFold partitions by whole training lineage. It does not load R75 benchmark rows, score validation or confirmation forms, or generate data. The output includes the exact rule lexicons, per-fold results, candidate-registry digest and script digests.

## Results

- **v1:** label coverage 83.3%; label accuracy among covered forms 90.0%; exact directed-edge accuracy 0%. Error inspection found that the wide role context often included cues for both entities, causing direction abstentions; C/F and S/F generic terms also tied.
- **v2:** after a versioned train-only revision to local role-cue proximity and C/F cue weighting, label coverage is 100%, label accuracy 91.7%, direction accuracy 90.0%, and exact directed-edge accuracy 90.0% (54/60). Fold exact accuracies are 93.3%, 73.3%, 100%, 90.0%, and 100%.

## Interpretation

The v2 result is evidence that a compact hand-written cue parser could be a candidate for comparison A, but this does **not** demonstrate a competent parser on held-out lineages. This small screen uses only 12 author-created training lineages, has no uncertainty interval, and is not story-level or query-level evaluation. The rules may be incomplete or brittle; especially, the candidate contains only a narrow set of sentence forms. It does not establish semantic correctness and cannot replace the 140 independent human reviews. Keep v2 as a research prototype; freeze neither rules nor H1 gates from this diagnostic. Any further design must be finalized before validation data are generated or opened.

The original v1 failure is preserved separately from v2. Candidate wording and protocol were not changed based on these results. H1/H2/H3 are **NOT_RUN**.

## Reproduction

Run from repository root in the R75 locked environment:

```bash
/tmp/r75env/bin/python scripts/audit_faustus_r75_parser_a_train_only_v1.py experiments/faustus_r75/template_registry_candidate_v8_r6.json
/tmp/r75env/bin/python scripts/audit_faustus_r75_parser_a_train_only_v2.py experiments/faustus_r75/template_registry_candidate_v8_r6.json
```

Exact scripts and JSON outputs are archived in this directory; `SHA256SUMS` covers all four files plus this report.
