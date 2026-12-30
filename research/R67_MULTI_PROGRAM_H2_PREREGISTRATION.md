# R67: multi-program neural-to-rule transfer confirmation

Status: **REGISTERED DESIGN; complete source set committed before registered data generation; post-commit smoke review pending.** Temporary train-only implementation fixtures have run; their outcome is not research evidence and is documented separately. This cycle extends the narrow R65/R66b H2 result across independently sampled one-step relation-composition programs. It does not reuse R65/R66b train, development, or confirmation graphs, predictions, checkpoints, or opened labels for fitting or selection. R66b's result remains a fixed-program screen only.

## Question and scope

For three independently generated balanced 16-rule programs, can the same query-marked R-GCN training and 16-probe compilation procedure transfer each trained teacher into a marker-passing rule table that retains accuracy and materially lowers serving cost on fresh graphs?

This tests **H2 across program variation**, not H1, H3 versus an MLP, natural-language knowledge acquisition, recursive inference, or historical causes. Each program is synthetic and nonrecursive. A result applies only to the declared program generator and execution task.

## Frozen program and data design

- Program seeds: `{6673, 6689, 6701}`. For each seed, independently permute the 16 ordered body-relation pairs and assign four pairs to each derived relation, using the existing R65 v3 rule-table sampler.
- Teacher seeds: `{41, 53, 67}` per program, with the frozen R65 v3 query-marked, two-layer width-64 R-GCN architecture and optimizer/training schedule.
- Per program, generate fresh train/dev/confirmation corpora of 6,000 / 1,200 / 4,800 graph clusters. Use unique PCG64 seeds `{66731,66891,67011}` for train, `{66732,66892,67012}` for development, and `{66733,66893,67013}` for confirmation, keyed by program seed order. Entity prefixes and cluster IDs must be distinct across all programs and splits. Split entity IDs must be disjoint. Confirmation uses entity counts 40–62 even, with fixed balanced eight-query structure. Data generation and all split audits must pass before fitting; confirmation data and labels remain unopened until per-program dev gates, source hashes, scorers, bootstrap and verifier are committed.
- Oracle tables are auditor-only. Teacher training, probe extraction, student evaluation and student runtime may not read them. Extraction remains exactly 16 two-edge relation probes × four derived-relation logits per teacher. Compile by maximum logit using the frozen R65 `compile_table`; no oracle correction or rule editing.
- No model, threshold, program, or seed may be selected from confirmation outcomes. All three programs are analyzed; no cherry-picking. The runtime deployable artifact is a separate per-seed 16-rule JSON file; probe logits and extraction metadata are offline only and are not loaded by the student route.

## Hypotheses and decisions

**H2:** within every program and teacher seed, the compiled rule route stays within 1 percentage point of its teacher on confirmation and reaches at least 2× complete-request throughput, while using no more stored inference bytes or isolated peak RSS.

1. **Development adequacy (per program and seed):** each teacher scores ≥95% on its own dev corpus; all three extracted tables match the program oracle on the 16 probe assignments; the student scores ≥99% on dev. A program failing any teacher adequacy floor is `NOT_RUN_TEACHER_INADEQUATE`; do not open its confirmation labels. A program with adequate teachers but incorrect extraction is `NOT_RUN_EXTRACTION_INADEQUATE`; do not adjust probes or compilation after observing dev.
2. **Confirmation quality:** for each program × teacher seed, teacher ≥95%, student ≥ teacher − 1 pp, and paired graph-cluster bootstrap 95% upper bound for teacher-minus-student ≤1 pp (10,000 draws; seed `667314 + 100*program_index + teacher_index`, with program indices 0–2 in ascending program-seed order and teacher indices 0–2 in ascending teacher-seed order).
3. **Serving efficiency:** per program × seed, complete-request student throughput ≥2× teacher; fresh isolated student peak RSS ≤ teacher; serialized inference table bytes ≤ corresponding teacher checkpoint bytes. Measure raw JSON read, graph/query feature construction, route computation, and answer decoding; load/startup and offline training/extraction recorded separately.
4. **Program-family result:** `PASS` only if all 9 program × teacher-seed cells pass all applicable gates and every program's teacher was adequate. `FAIL` if any adequately evaluable cell fails a hard gate. `UNCERTAIN` if a confidence bound overlaps a threshold. `NOT_RUN` if code/data/audit invalidity or teacher inadequacy prevents a valid comparison. Report every cell.

## H/T/D/C/U

- **H:** probe-compiled marker passing generalizes to fresh graphs for multiple randomly sampled balanced rule tables, retaining teacher-level quality at ≥2× serving throughput.
- **T:** train nine teachers, compile 27 tables, and score each program on its independently audited confirmation corpus. Run 10,000 paired cluster bootstrap draws per program-seed cell. Measure end-to-end route timing and isolated memory under one CPU backend, batch size 1, one thread, FP32, alternating route order; record cold load and offline costs separately.
- **D:** all registered program-seed cells meet §Decisions, with three-program overall PASS rule; preserve `PASS`, `FAIL`, `UNCERTAIN`, `NOT_RUN` distinctions.
- **C:** all programs share a small fixed vocabulary, balanced complete rule tables, and one-step closure; random program variation may still be too narrow. Probe behavior may match rules while full-graph behavior fails. The teacher may learn the generator convention, rather than robustly acquiring each program. The symbolic route has hardcoded supported schema and task-specific code.
- **U:** only three program samples, one architecture/backend, one synthetic task family, no language extraction, no recursion, no energy meter, and no evidence explaining historical failures. Accuracy/speed may depend on the Python/CPU implementation.

## Integrity and reproducibility

- Freeze program/data configs, generator, auditors, trainer/extractor/evaluator wrappers, independent outcome verifier, memory audit, bootstrap and adjudicator; commit and push before any R67 data are generated.
- Audit generated train/dev data and commit each program's data/audits before teacher fitting. Verify confirmation source/content hashes and entity disjointness before scoring; commit confirmation corpus and passing audit before opening predictions.
- Use immutable attempt directories, refuse overwrites, hash inputs/outputs and store raw predictions and per-request timings. Preserve failures and corrections.
- Record Python, NumPy, PyTorch, scikit-learn, CPU model, visible cores, clock/governor/affinity, backend, precision, thread count, batch size, code/config/model/data hashes, wall times, and exact commands. No paid API or external compute.

## Implementation gates before data

1. Port R65 v3 generator/trainer/extractor/evaluator to program-keyed directories without changing frozen model/training/extraction logic.
2. Test model/runtime mechanics and a tiny temporary train-only pipeline fixture; do not treat fixture scores as R67 evidence.
3. Independently review cross-program split ID isolation, bootstrap substream determinism, exact row counts, table compiler behavior, oracle isolation and no-overwrite behavior.
4. Commit the complete runner and source hash manifest; only then generate registered R67 train/dev data.

## Next-cycle sequencing

Complete R67 through sequential auditable stages under the available compute budget. At any blocker preserve its attempt and amendment before retrying. If a registered program fails, keep it in the denominator and report why; do not stop the overall Legacy Architecture Revival objective. After R67, prioritize the still-open direct simple-MLP H3 comparison and non-synthetic language-to-rule transfer.
