# R104 Amendment 005: exact query-pair primary metric

**Registered:** 2026-12-08 UTC, before development generation or evaluation.
**Scope:** resolve an implementation ambiguity in H1a without changing any registered numerical threshold or task.

## Clarification

The preregistration names H1a's outcome as **exact TRUE/UNKNOWN query-pair accuracy**. Therefore the primary cluster outcome is 1 only when both the TRUE and UNKNOWN query answers for that cluster are correct, and 0 otherwise. H1a development adequacy and all paired H1a deltas, confidence intervals, and noninferiority calculations use this exact-pair outcome. The already registered thresholds remain unchanged: O=100%, A below 90%, B-pair mean at least 95%, and no B-pair seed below 90%. On any later confirmation, the registered +3 percentage-point gain, paired lower-bound >0, and -1 pp noninferiority margin apply to exact-pair accuracy.

Individual query answer accuracy (correct answers / total questions) remains reported as a secondary diagnostic, including for comparison with R63. It does not satisfy or fail H1a gates. Direction accuracy and H1b retain their original definitions. No threshold or test is altered based on observed development outcomes; no development rows exist as of this amendment.

## H / T / D / C / U

- **H:** B-pair improves exact paired-query success over A on unseen R104 template lineages while the executor is fixed.
- **T:** Freeze scorer and an independently implemented verifier that calculate pair correctness from both answer labels, then run the registered development adequacy screen.
- **D:** Development readiness passes only when O exact-pair accuracy is 100%, A exact-pair accuracy is below 90%, B-pair mean exact-pair accuracy is at least 95%, and every B-pair seed is at least 90%. This is a readiness gate, not H1a confirmation.
- **C:** The generated finite task can reward template-specific cues; seed averaging and cluster bootstrap do not establish external validity.
- **U:** This clarification cannot establish a historical cause, H2 transfer, H3 executor advantage, or operational efficiency.

The runner must report both estimands with separate uncertainty intervals. The independent verifier reconstructs answer correctness and pair outcomes from saved predictions and independently recomputed closure, then separately replays pair-level and query-level statistics.
