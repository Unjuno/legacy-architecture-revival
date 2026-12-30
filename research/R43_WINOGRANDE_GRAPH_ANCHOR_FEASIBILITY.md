# R43 WinoGrande train-only graph-anchor feasibility

Status: **PREREGISTERED TRAIN-ONLY FEASIBILITY AUDIT; NO LABELS OR DEV/TEST ACCESS.** This study follows the R42 source audit. It tests one narrow requirement for a FAUSTUS-style semantic graph: whether the two candidate antecedent phrases can be linked to the sentence through exact lexical spans without adding unlicensed or invented knowledge edges. It is not a model experiment.

## H/T/D/C/U

- **H:** The debiased training items expose enough exact lexical anchors for both candidate options in their sentence context to support a source-grounded local syntactic/semantic graph. If candidates are mostly absent from the sentence, a marker-passing system would need external entity/concept linking or commonsense knowledge; that may still be possible, but it is a different, higher-cost representation design.
- **T:** Fetch only `train_debiased.jsonl` using R42's pinned range helper. Ignore `answer`, `qID`, and separate labels. Normalize sentence and options into lowercase word-token sequences, remove the blank placeholder from sentence tokens, and count whether each option occurs as a contiguous exact token phrase. Output counts and proportions for both options present, exactly one present, neither present, missing/empty fields, and option lengths. Save no row text or identifiers. No model, parser, graph, dev/test, or label is used.
- **D:** Local lexical graph anchoring is a viable next design only if both candidates occur in at least 70% of sentences and at least one candidate occurs in at least 90%. If either threshold fails, mark this local-graph route FAIL/UNCERTAIN and investigate a separately licensed, explicit concept-linking path before any model/evaluation work. These thresholds are feasibility gates, not accuracy claims.
- **C:** Exact phrase matching undercounts inflection, coreference and paraphrase; a candidate token appearing in a sentence is not evidence that its semantic role is clear. WinoGrande's answer field may have benchmark-specific construction effects; it is deliberately ignored. This audit cannot establish that a path shape or FAUSTUS inference class applies.
- **U:** Tokenization may alter edge cases; aliases/head lemmas may increase coverage but can also create spurious links. The released dataset has no gold mention spans, semantic roles, graphs or proof paths. Results may justify a follow-up manual annotation protocol but cannot be tuned to dev.

## Procedure and boundary

Runner: `scripts/audit_winogrande_graph_anchors.py`. It reuses the R42 HTTP range utility and fetches only the `train_debiased.jsonl` member. It must not request the separate label file or any dev/test member. Record exact ranges, archive ETag, code digest, counts, and checksum in a new result directory. Do not print, save or hash individual sentences, options, or IDs. The R42 archive/attempts remain immutable.

## Interpretation

A PASS only supports the availability of a cheap lexical candidate-to-sentence anchor. It is not graph extraction quality, H1, H2, H3, generalization, efficiency, or historical-cause evidence. If the audit advances, next freeze a graph schema and a train-only manual source-alignment sample before any dev inspection.
