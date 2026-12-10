# R55 QUITE negative-answer evidence replay: full network context

Status: **CORRECTED TRAIN-ONLY REPLAY AFTER R54 IMPLEMENTATION DEFECT.** R54's archived execution is invalid for inference: it paired each query with only one premise block indexed by query position. The official reader instead constructs the complete ProbLog program by concatenating every numeric premise block, then adds the matching evidence/query block. R55 freezes that complete-network construction before repeating the allowed source reads. R51's feasibility FAIL is unchanged.

## Frozen protocol

Use only official `train` rows in R51 groups ALARM, ASIA, CHILD, HAILFINDER, INSURANCE, MUNIN, SACHS and WATER. Read each selected JSON to identify negative answer indices; for a subnetwork containing at least one, read its full numeric-premise ProbLog file and evidence/query ProbLog file. For each negative query, construct the model using **all** premise blocks in file order plus the corresponding QE block in index order, matching the official reader's assembly. Evaluate with ProbLog 2.3.0 (`PrologString`, `get_evaluatable`, `InconsistentEvidenceError`). Do not import upstream dataset-reader code. Retain only category counts, group aggregates, and payload content hashes; never write values, examples, text, identifiers, or solver messages.

## H/T/D/C/U

- **H:** The ten identical negative values from R53 indicate a sentinel for undefined posterior; full-network ProbLog will detect inconsistent evidence for all ten cases.
- **T:** Run the full-network replay above, counting each outcome as `valid_probability`, `inconsistent_evidence`, `other_solver_error`, `no_query_result`, or `invalid_probability`.
- **D:** Support the sentinel interpretation only if all 10 are `inconsistent_evidence`, with zero valid posterior and zero other outcomes. Any other pattern fails or leaves the explanation uncertain. R51 remains FAIL whatever R55 finds.
- **C:** Even a perfect match could mean a shared data-generation sentinel rather than an intended published convention; solver semantics/source code could differ from the unpublished target-calculation pipeline.
- **U:** The meaning and intended handling of the negative answer, whether all released values are correct, and whether this corpus can support the planned grouped evaluation.

Scope excludes official validation/test, DIABETES/HEPAR2, models, predictions, and timing. Solver execution is a source-data diagnosis, not a runtime or H1/H2/H3 result.
