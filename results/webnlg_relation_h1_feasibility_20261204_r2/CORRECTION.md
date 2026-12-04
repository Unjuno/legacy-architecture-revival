# R2 execution correction

Status: **INVALID EXECUTION / PREREGISTERED FEASIBILITY NOT RUN**.

The archived `source_manifest.json` contains only the 16 category XML files from `1triples` for each of train and dev. The pinned release uses `*_allSolutions.xml` at size 1 and `<category>.xml` at sizes 2–7. Therefore r2 did not implement the registered seven-size sample. Its three DistilBERT checkpoints, input rows, predictions, metrics, and original `FEASIBILITY_FAIL_CANDIDATE_ONLY` field are preserved as debugging artifacts, but none are H1/H2/H3 or candidate-feasibility evidence.

The independent verifier failed on attempt 1. Attempt 2 used a corrected entry-order reconstruction and independently detected missing split/size and file-count coverage, as well as pair-level prediction/metric disagreements. The r2 runner's pair metric had a second bug: it converted a relation string to a tuple of its characters. This makes pair-level precision/recall/F1 and the derived feasibility decision invalid. The verifier computed these metrics from relation strings and exposed the mismatch.

The source metadata correction specifies 16 XML files per split for each of sizes 1–5 and 4 files per split for sizes 6–7. Runner and verifier now enforce the full inventory, both filename forms, deterministic entry order, and relation-string metrics. A fresh r3 run must acquire the complete pinned train/dev inventory; neither r1 nor r2 cache is valid for reuse. Official test files were not requested. See the dated [protocol amendments](../../research/R8_WEBNLG_SEMANTIC_PARSING_PLAN.md).

## Checkpoint storage probe

As a serialization-only diagnostic on the invalid seed-17 checkpoint and its same invalid 132-row dev archive, symmetric per-tensor int8 replay changed 6 prediction rows; fp16 replay changed 0. The valid runner uses fp16 shards and checks exact label replay. These are storage compatibility measurements only and do not rehabilitate r2's source coverage or metric errors.
