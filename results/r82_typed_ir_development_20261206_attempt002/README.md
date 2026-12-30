# R82 tokenizer-compatible typed-record development attempt 002

Status: **FAIL_ADEQUACY (conjunctive screen decisive failure observed); H1 confirmation NOT_RUN; H2/H3 NOT_TESTED.** This synthetic development screen tests a tokenization-compatible representation on a fixed ProbLog 2.3.0 executor. It does not test real-world semantics, attention-free deployment, H2/H3, efficiency superiority, or historical failure causes.

## Frozen setup and audit

The clean code/protocol commit was `0ba20781e615cb2a39430331c2d7ec1db45ac0d4`. It registers fit network seeds 1200–1211, development seeds 2300–2303, paired model seed 17 for the completed partial screen, FLAN-T5-small revision `0fc9ddf78a1e988dac52e2dac162b0ede4fd74ab`, five epochs, batch 4, CPU FP32 and fixed hyperparameters. The registered development-only corpus was generated after the audit fix at commit `0ba2078`; the data manifest SHA-256 is `8ca7dafbc1f4b5d41a2c15e1a8b093676ecaf9b7980aff6fbb9c61484b260e07`.

Independent audit passed: 2,481 fit rows, 825 development rows (800 QE), 12 fit and 4 development networks, exactly 200 QEs in each alias-novelty × template-novelty cell, 3,306 typed-target tokenizer round trips with zero unknown tokens, and zero exact ProbLog oracle mismatches. Confirmation was not created or accessed.

An earlier `attempt001` corpus was generated with a faulty independent schema-order audit and is preserved outside this accepted archive; it was not used for fitting. The audit was corrected, committed, and attempt002 was regenerated from the registered clean commit.

## Independently replayed seed 17

| Route | Numeric correct / 800 | Solver-valid / 800 | Full-path serving seconds | Throughput |
|---|---:|---:|---:|---:|
| A: direct ProbLog target | 60 (7.50%) | 206 (25.75%) | 709.30 | 1.128 QE/s |
| B: typed record → compiler → ProbLog | 481 (60.125%) | 547 (68.375%) | 527.37 | 1.517 QE/s |

B is +52.625 percentage points over A on this one seed, and B's end-to-end route is 1.345× faster than A on the same CPU/backend. B is still far below the preregistered per-seed ≥95% solver-valid gate, so the conjunctive adequacy condition is irreversibly failed. The finalizer records `FAIL_ADEQUACY` as a **partial** screen with the four unrun cells explicit; it does not label the full six-cell aggregate complete. H1 confirmation stays `NOT_RUN`.

The performance gap is descriptive. B program exact rates were 96% for CPT and 93.25% for QE, yet complete program composition produced only 68.375% valid queries. A had 24.75% QE exact rate, but only 4% exact CPT programs. A's main solver errors were 194 inconsistent-evidence, 315 invalid-value and 85 unknown-clause cases; B produced 253 record-compile errors. Heldout-alias × heldout-template cell correctness was 2/200 for A and 119/200 for B. These are fixed synthetic fixtures, not an estimate of general semantic parsing.

Full-path measurement charges per-query tokenization, generation, deterministic compile/validation, assembly, and ProbLog inference. A and B use the same FLAN-T5-small architecture and backend; therefore the 1.345× timing difference reflects generated-output length and subsequent work in this task, not evidence that the classical executor is faster than a neural model. Peak process RSS was 3.22 GB for A and 3.15 GB for B; model parameter bytes were 307,844,608 for both. Training took 3,560 s (A) and 3,286 s (B). Hardware: AMD EPYC 9V74, affinity CPUs 0–4, Linux x86_64, FP32 CPU, four training threads and one inference thread; governor unavailable.

## Interpretation and next step

This attempt demonstrates that replacing the brace-incompatible JSON serialization repairs token round-trip and raises one-seed synthetic answer accuracy substantially. It does not show that all tokenization problems are solved: 253/800 queries still failed strict record compilation, and the development adequacy gate fails. Remaining route/seeds were not run because one observed B seed below the frozen per-seed ≥95% validity conjunct makes a PASS mathematically impossible; no evaluation criterion or split was changed. Raw partial evidence is retained.

H1 development adequacy: **FAIL**. H1 confirmation: **NOT_RUN**. H2/H3: **NOT_TESTED**. Historical cause: **not established**. Do not tune this opened development set or reuse it for confirmation. Next pursue the separate primary-source and semantic-review work for FAUSTUS/Marker Passing, while keeping this failed attempt immutable. The overall Legacy Architecture Revival goal remains **ACTIVE**.

Reproduce with the pinned environment and exact commands in [`experiments/r82_typed_ir/README.md`](../../experiments/r82_typed_ir/README.md); frozen design: [`research/R82_TOKENIZER_COMPATIBLE_TYPED_IR_PLAN.md`](../../research/R82_TOKENIZER_COMPATIBLE_TYPED_IR_PLAN.md).
