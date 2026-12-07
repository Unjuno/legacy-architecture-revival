# R83 generator and runner pre-data audit r1

Status: **PASS_DATA_FREE_MECHANICS; NOT_REGISTERED; NO CORPUS OR PERFORMANCE RESULT.** This archive records code and design checks only. The deterministic generator was invoked directly in memory for the first 30 fixed IDs of each split. It did not write JSONL records, train a model, or load the encoder.

## Question and scope

Can the R83 data generator, independent verifier, fit trainer, and full-path evaluator be made internally consistent before protocol registration? This does not test H1, H2, H3, architecture efficiency, real-language generalization, or historical failure causes.

## H / T / D / C / U

- **H:** The frozen intended split shapes and query strata can be generated deterministically, and the independent parser/oracle agrees with the generator's labels and reachability targets.
- **T:** Generate 30 theory objects per split in memory, independently parse every rendered premise using the verifier's separate cue-pattern implementation, recompute query reachability with Floyd–Warshall, and check frozen record counts/strata. Separately check score aggregation on repeated local `p00`/`q00` IDs across distinct theories, Python compilation, hand-authored mechanics/cue fixtures, and the pinned encoder feature-shape smoke.
- **D:** All structures, labels, counts, query strata and answers agree; repeated local IDs remain independent across cases; fixtures/compilation pass. Any mismatch blocks protocol registration.
- **C:** This small sample may not reveal rare generator failures, semantic ambiguity in authored cues, distributional quality problems, or scoring/reporting defects outside the exercised paths.
- **U:** No file corpus, trained model, quality score, confirmation result, speed comparison or H1/H2/H3 evidence was produced.

## Findings

- The fit branch initially added six extra edges from a held-out component, while the protocol and trainer expected six edges plus six no-edge controls. The generator now omits that component in fit. Amendment 002 describes the corrected fit count and explicitly supersedes Amendment 001 on counts; Amendment 001 is retained unchanged as historical context.
- The independent verifier now optionally writes an exclusive-create audit report with SHA-256 hashes for each split's input and gold files. The evaluator checks that the supplied audit report hashes match its inputs.
- The evaluator's initial aggregate dictionaries reused local premise/query IDs (`p00`, `q00`) across theories and overwrote earlier cases. It now prefixes case indices. A focused two-theory synthetic metric check returned two correct query records and perfect edge F1 when all three classes were present. A later A/B/O scoring-path check caught and fixed O's absent premise predictions causing a `KeyError`; O is now safely scored for queries and its edge metrics are explicitly nulled in the final report.
- The evaluator's B path timer now includes feature extraction (tokenization, BGE forward, ordered-span pooling), head prediction, graph construction, marker execution and query answering. Model/head loading is separately reported as startup. It records graph bytes, per-cue edge accuracy, model/head artifact sizes, CPU affinity/model, thread count and precision.
- Development gate adjudication distinguishes a weak A baseline from failure of B to exceed A. Oracle parity failure is labeled invalid/not-run. The evaluator reports 10,000-replicate theory/query-cluster CIs per seed and query stratum, plus the 10,000-replicate hierarchical paired B−A interval on confirmation; vectorized bootstrap fixtures check exact null/perfect effects.
- 30 fixed theories per split passed independent cue-direction/edge checks, exact premise/edge/query counts and independent query-oracle labels; all evaluation query strata matched 3 seen-only positive / 2 held-out-dependent positive / 5 negative.
- Python compilation, the six-case mechanics fixture, the eight-fit/eight-held-out cue fixture, the 4-string BGE feature-shape smoke, and `git diff --check` passed. The model smoke used BGE-small CPU; `[4,1152]` finite features, no quality score. Its local run is not included as a benchmark result.

## Outcome and resume

`PASS_DATA_FREE_MECHANICS` only. The protocol remains **PRE-DATA / NOT_REGISTERED**; generator CLI guards remain active. Before registration: independently review all authored cue semantics and the generator/verifier/scorer/bootstrap/baseline adequacy logic; pin runtime dependencies and the entire script/model/split manifest hash set; resolve documentation and final preregistration thresholds. Only then may fit/development records be emitted. Confirmation remains gated on a development PASS. Overall research objective remains ACTIVE.
