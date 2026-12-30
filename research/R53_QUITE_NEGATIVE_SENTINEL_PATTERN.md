# R53 QUITE negative-answer multiplicity diagnostic

Status: **POST-R52 TRAIN-ONLY DIAGNOSTIC.** R51 stays FAIL; no criterion is relaxed and no values are reinterpreted. R52 established that exactly ten answer fields in the R51-approved sample are negative, while paper/source documentation describes probabilities and does not mention a sentinel.

## Frozen scope and output

Use only official `train` JSON payloads for ALARM, ASIA, CHILD, HAILFINDER, INSURANCE, MUNIN, SACHS and WATER, exactly the R51 group allowlist. Read only numeric `answer` fields. Count the number of distinct negative numeric values and the highest multiplicity of any one negative value, overall and by fit/feasibility-validation partition. Do not write the values, hashes of individual values, IDs, filenames, text, or per-record lists. No ProbLog files or other source groups are needed.

## H/T/D/C/U

- **H:** If all ten negatives equal a single value, that pattern is consistent with a sentinel; if several distinct negative values occur, a single-sentinel account is unsupported.
- **T:** Fetch pinned `Metadata.csv` plus only JSON files selected by official `split=train` and frozen source-group allowlist; verify the metadata Git blob. Calculate exact numeric equality multiplicities in memory; emit only aggregate counts.
- **D:** Sentinel-pattern support if the count of distinct negative values is one, its multiplicity is ten, and there are no non-finite/non-numeric answers. Otherwise the single-sentinel explanation fails. This is not proof of intended semantics.
- **C:** A common repeated invalid numeric answer can also arise from an annotation/conversion bug; different sentinels may be purposeful, but undocumented. Only source documentation or author clarification can establish intended meaning.
- **U:** Whether the shared value is documented or intentional; whether any answer matches its underlying ProbLog computation; answer-count sufficiency on a clean group holdout.

No official validation/test, DIABETES/HEPAR2 or any unapproved payload; no models, predictions, solver execution, or runtime benchmarks.
