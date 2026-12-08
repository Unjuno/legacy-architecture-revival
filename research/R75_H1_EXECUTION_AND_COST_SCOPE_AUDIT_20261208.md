# R75 H1 execution and cost-scope audit

Status: **STATIC SOURCE AUDIT ONLY; no data, model, or benchmark run.** Audited the frozen R75 protocol, runner, and independent replay verifier on 2026-12-08. This audit does not amend R75's registered hypotheses or gates.

## Finding

R75 is an H1 representation-quality study, not a test of the program's efficiency objective. Its registered primary contrast is B (MiniLM text-to-edge) against A (frozen source-derived parser), with the marker mechanism fixed. O is an executor diagnostic; F is a sparse extraction control. The registered H1 decision is accuracy-based and has no speed, model-size, memory, energy, or attention-removal pass condition. No R75 outcome can therefore be reported as meeting the overall `≤1 pp teacher loss / ≥2× full-path speed / bounded memory / no runtime attention` target.

This is appropriate for isolating H1, provided every report keeps the H1 and overall-goal decisions separate. It does not establish a causal explanation for any historical failure.

## What the implementation measures

- Per-story route timing is assembled as a **sum of component timers**, then amortized over that story's queries. For A it includes text ID normalization, parser prediction, graph construction, the shared query parse, and marker calls. For B it includes normalization, per-fact tokenization and encoder forward/pooling, linear-head prediction, graph construction, query parsing, and marker calls. F includes normalization, sparse pipeline prediction, graph construction, query parsing, and marker calls. O is a gold-structure diagnostic and is not a deployable route.
- The runner separately records model asset load time, startup wall time, training embedding and fit/selection costs, process CPU time, process-wide peak RSS, pinned encoder asset bytes, and fitted model artifact sizes.
- The runner scores primary target accuracy conditional on a valid shared query parse. It also reports query-parser accuracy and all-query accuracy, where an invalid query parse is incorrect for every route. This preserves the registered separation between story-to-graph H1 and the fixed query grammar.
- The independent verifier independently replays predictions/metrics and checks timing-summary arithmetic, but it does **not** remeasure elapsed time, CPU time, RSS, or per-component timings. Those resource values remain runner measurements, not independently replicated measurements.

## Interpretation limits and follow-up

Component sums are useful diagnostic estimates but are not an independently timed, externally replicated request-level wall-clock measurement. Startup/model-load and offline fit are reported separately, not charged to per-query latency; the code reports full-path cost components but R75 has no registered amortization workload or efficiency decision rule. Peak RSS is process-wide, not route-isolated. The MiniLM model remains an online attention-based encoder in B. These are acceptable limits for R75's registered H1 question and rule out treating its timings as proof of lightweight deployment.

Do not change the R75 protocol after outputs. If its human-review and data gates eventually pass, preserve its registered quality decision and report performance measures as descriptive only. Any claim of efficient revival needs a separate preregistered successor that defines the complete serving boundary, compares the same raw requests, includes structure acquisition and decoding, reports repeated wall-clock latency and memory with uncertainty, specifies artifact-load and update/query amortization, and tests H2 and H3 independently against adequate controls.

## Evidence inspected

- [R75 H1 protocol](R75_FAUSTUS_RELATION_STRUCTURE_TRANSFER.md), groups and H1 gates.
- [R75 Amendment 001](R75_PREREGISTRATION_AMENDMENT_001.md), statistical protocol and cost boundary.
- [`run_faustus_r75_h1.py`](../scripts/run_faustus_r75_h1.py), especially per-story route timing and reporting.
- [`verify_faustus_r75_h1.py`](../scripts/verify_faustus_r75_h1.py), especially timing arithmetic validation and independent replay scope.

The overall objective remains **ACTIVE / NOT COMPLETE**. R75 itself remains blocked before data by its independent human-review and freeze requirements.
