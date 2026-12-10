# WHiC development fit frozen-code replay preregistration001

Date: 2026-12-10. Status before execution: **REPLAY REGISTERED; TRAIN/DEV ONLY; TEST SEALED.** This replay does not upgrade attempt001 into a preregistered experiment and does not test H1.

## H / T / D / C / U

- **H:** The current committed WHiC development runner, when run from its frozen commit on the same pinned train/dev bytes and local feature assets, reproduces the attempt001 aggregate predictions, metrics and convergence decisions within numerical tolerance.
- **T:** Use exact source/resource hashes and the exact current runner on only train/dev. Run all five seeds for B/C with the same feature and fit settings. Write raw artifacts under `/tmp/legacy-whic-train-dev/fit_attempt002/`; compare dev row predictions to attempt001 locally, then run the independent metric/hash replay. No threshold, model, eligibility, fit or evaluation changes are permitted. The attempt001 output remains immutable.
- **D:** Reproducibility gate passes if exact input/resource bindings, eligibility and label counts, all ten convergence flags, every row-wise prediction for A/B/C across seeds, summary metrics, and bootstrap output match attempt001 exactly; iteration counts and coefficients should also match exactly on this runtime. Any mismatch is archived and investigated without inspecting test.
- **C:** Same machine, BLAS, libraries and assets make this a local deterministic replay, not cross-hardware reproducibility or independent scientific replication. The initial attempt is not retroactively preregistered.
- **U:** No H1/H2/H3, independent semantic validation, human-label validity, generalization, test score, inference speedup, power result, or historical-cause evidence.

The current code and preregistration are committed before this replay. Raw source rows, features, models, and predictions remain outside Git. Overall project ACTIVE / NOT COMPLETE.
