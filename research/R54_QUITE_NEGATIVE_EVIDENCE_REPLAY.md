# R54 QUITE negative-answer evidence replay

Status: **POST-R53 TRAIN-ONLY SYMBOLIC DIAGNOSTIC.** R51 remains FAIL. R53 found one repeated negative value among ten answers, consistent with a sentinel pattern; its exact numeric value is not saved. The paper describes answers as numeric probabilities, and public documentation does not specify a negative sentinel. R54 tests whether those ten query/evidence programs have zero-probability/inconsistent evidence under the published ProbLog representation.

## Frozen scope and protocol

Use only official `train` rows for R51 groups ALARM, ASIA, CHILD, HAILFINDER, INSURANCE, MUNIN, SACHS and WATER. Fetch their JSON to identify negative-answer indices. For only files that contain a negative answer, read corresponding official-train premise and evidence/query ProbLog files. Align list indices as in the official reader. Evaluate each negative query's premise program plus its associated evidence/query block with ProbLog **2.3.0** (`PrologString` and `get_evaluatable().create_from(...).evaluate()`). No upstream AGPL reader is imported. No answer, query, sentence, program text, filename, or example ID is written.

## H/T/D/C/U

- **H:** The shared negative value is a sentinel for an undefined posterior because its evidence has zero probability; the official ProbLog program should signal inconsistent evidence for those queries.
- **T:** Re-run only the allowed official-train JSON selection, identify negative indices in memory, fetch paired ProbLog payloads only for those rows' subnetworks, and classify each solver outcome as `valid_probability`, `inconsistent_evidence`, `other_solver_error`, `no_query_result`, or `invalid_probability`. Store only category counts per partition and aggregate, plus payload hashes and software provenance.
- **D:** Strong evidence for the sentinel interpretation only if all ten cases raise a recognized inconsistent-evidence/zero-evidence condition and none returns a valid probability. Any valid posterior or unrelated solver error makes the full claim FAIL/UNCERTAIN as appropriate. R51 criteria and outcome remain unchanged.
- **C:** Parser/runtime incompatibility or malformed published ProbLog may cause solver errors; an error does not prove zero evidence unless specifically identified as inconsistent evidence. A valid result may still differ from the negative answer for a separate release/data defect.
- **U:** Whether a common sentinel is documented or intended; whether the grouped validation partition is large enough; whether any classical or lightweight model can predict the text/structure accurately or efficiently.

No official validation/test or DIABETES/HEPAR2 payload, no model fitting, no language-model use, no performance benchmarking and no H1/H2/H3 claim. The full solver path is diagnostic, not the eventual deployed executor comparison.
