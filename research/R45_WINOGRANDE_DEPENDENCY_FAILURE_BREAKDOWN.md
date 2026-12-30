# R45 WinoGrande train-only dependency failure breakdown

Status: **PREREGISTERED DESCRIPTIVE FOLLOW-UP; NO LABEL/DEV/TEST ACCESS.** R44's registered gate failed and remains unchanged. R45 decomposes that failure; it does not replace the R44 result or advance evaluation access by itself.

## H/T/D/C/U

- **H:** Some R44 coverage loss may result from applying a single-root condition to an entire document and from spaCy-tokenization mismatch, rather than from the blank token lacking a usable local dependency tree. The candidate options may still connect to the blank within the same sentence/root component at a lower rate.
- **T:** Re-fetch only `train_debiased.jsonl`; ignore answer labels. Parse the original underscore sentence with the pinned spaCy model. Report the number of blank tokens, dependency annotation availability, global root-count and sentence-count histograms, blank-to-own-sentence-root connectivity, and option mention coverage using both R43 raw-regex offsets and R44 spaCy-token sequences. Map exact raw character spans to overlapping spaCy tokens and aggregate blank-to-option path rates within the same sentence and same dependency-root component. Store only aggregate counts/histograms, exact requested ranges and hashes. No row text/IDs, label file, dev or test payload.
- **D:** Descriptive breakdown only; no new candidate acceptance threshold and no change to R44's FAIL_OR_UNCERTAIN. If sentence-local blank connectivity materially exceeds document single-root coverage, identify that as an R44 operationalization limitation. If exact raw spans map poorly to spaCy tokens or both-option path coverage remains below 80%, retain the failure as a real blocker for the current schema. A later graph-schema proposal must be preregistered before dev.
- **C:** A dependency path is not coreference, semantic role, useful marker path, or correct answer. Multi-root components may remain disconnected, and merging them with discourse or commonsense edges changes the graph design. Regex span matching still misses aliases and inflections.
- **U:** Source sentence boundaries, multi-root behavior, spaCy token offsets, repeated candidate mentions, and whether the parser's syntax relations align to the KODIAK/Fähndrich graph conventions.

## Procedure

Runner: `scripts/audit_winogrande_dependency_breakdown.py`. The R45 script and this plan must be committed before the train-only rerun. It imports the pinned parser intentionally for offline feature audit, verifies the model tree digest, fetches only the official debiased train JSONL member, and emits aggregate-only output. It must not mutate R44 artifacts or create a dev/test request.
