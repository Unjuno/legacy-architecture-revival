# R52 QUITE answer-range diagnostic

Status: **POST-R51 FAILURE DIAGNOSTIC, TRAIN PAYLOADS ONLY.** R51's frozen feasibility decision remains FAIL; no criterion is changed and no example is relabeled. This cycle asks only what coarse numeric ranges the already-approved official-train groups contain, to check whether the apparent `[0,1]` violations are percentage-scale values or another encoding issue.

## Frozen scope

Use only official `train` JSON files for the R51 fit and feasibility-validation source groups: ALARM, ASIA, CHILD, HAILFINDER, INSURANCE, MUNIN, SACHS and WATER. Do not request official `validation` or `test` payloads, any other source group, ProbLog payloads, additional QE, or any new model artifact. The read is limited to numeric `answer` fields in the `evidence_query_pairs` objects. Persist only counts in fixed bins; do not persist individual values, IDs, filenames, query/evidence text, or answer lists.

## H/T/D/C/U

- **H:** The 10 R51 out-of-range answers occupy a coherent coarse range compatible with a scale convention, rather than a scattered invalid-value tail.
- **T:** Fetch pinned metadata and only R51-allowlisted official-train JSON files, verify the metadata Git blob, and count numeric answers into preregistered bins per network group and partition: `x < 0`, `x = 0`, `0 < x < 1`, `x = 1`, `1 < x <= 10`, `10 < x <= 100`, `x > 100`, and non-finite/non-numeric. Do not write exact values or example identifiers. Record aggregate source hashes and request counts.
- **D:** Diagnostic support for a percentage-scale explanation if all 10 R51 out-of-range values fall in `(1, 100]` and no non-finite/non-numeric values occur. Otherwise the scale explanation is unsupported. This does not change R51's FAIL.
- **C:** Even coherent percentages do not prove intended semantics, correct conversion, correctness of answers, adequacy of group split, predictive performance or efficiency. A mixture can arise from source annotation or serialization errors.
- **U:** Coarse bins cannot identify the exact convention or whether each query's answer matches its ProbLog posterior. Primary paper/source documentation remains authoritative for intended meaning.

## Resource and access boundary

No paid API, model fitting, predictions, benchmark, validation/test access, reserved DIABETES/HEPAR2 access, or external compute. The corpus' public grant is described in R50; avoid the AGPL reader. R52 is a diagnostic follow-up and not an H1/H2/H3 experiment.
