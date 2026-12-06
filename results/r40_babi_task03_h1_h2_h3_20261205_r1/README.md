# R40 bAbI Task 3 H1/H2/H3 validation screen

Status: **H1 FAIL (this task/protocol); H2 NOT_RUN (resource instrumentation invalid); H3 NOT_RUN (MLP comparator adequacy gate missed); independent output audit PASS.** Overall Legacy Architecture Revival remains active. This is a 20-story validation screen, not a test result or a general architecture conclusion.

## Question and protocol

The frozen protocol asks whether modern parsing improves fixed event-state execution (H1), whether a compact learned role representation transfers teacher performance to a smaller runtime (H2), and whether the classical execution path is competitive with a lightweight direct-answer MLP (H3). Protocol and thresholds: [`R40_BABI_TASK03_H1_H2_H3_PLAN.md`](../../../research/R40_BABI_TASK03_H1_H2_H3_PLAN.md). Primary task source: Weston et al. (2015), *Towards AI-Complete Question Answering*, arXiv:1502.05698, DOI [10.48550/arXiv.1502.05698](https://doi.org/10.48550/arXiv.1502.05698), §3/Table 1 and §5. The authors describe the benchmark as generated from a small-vocabulary simulator, which limits claims about natural language.

Frozen validation member: `tasks_1-20_v1-2/en-valid/qa3_valid.txt`, SHA-256 `36964df287aa88afad243837d4fc87461e5fd0f51f5ab74be8c8688573b284ef`, 20 stories / 100 questions. Test was not opened. Training SHA-256: `3177a5aa6de0b6a0f83a341f0929c5a0db85239cffa615dcf6fd36bd28e10258`. Three seeds: 4101, 4102, 4103. Story-cluster bootstrap: 10,000 draws, seed 401040. Data are CC BY 3.0 English bAbI; source archive and model artifacts are pinned in the freeze manifest.

## Results

| Group | Runtime / role | Validation exact accuracy | p50 latency | p95 latency | artifact bytes | Interpretation |
|---|---|---:|---:|---:|---:|---|
| A | Lexical events + fixed Q | 100/100 | 0.161 ms | 0.415 ms | 22,543 | Classical surface baseline |
| B | spaCy events + same Q | 100/100 | 74.755 ms | 203.667 ms | 15,242,296 | Modern representation; no lift over A |
| C | Train-distilled character role model + Q | 100/100 for each seed | 22.059–22.078 ms | 61.335–63.199 ms | 40,445 | Retains answers; runtime is not spaCy-free in this measurement |
| D | spaCy teacher path | 100/100 | 67.998 ms | 205.748 ms | 15,242,296 | H2 reference |
| E | Direct train pseudo-label role model + Q | 100/100 for each seed | 21.209–22.202 ms | 59.089–91.379 ms | 40,445 | Diagnostic representation arm |
| F | Direct answer MLP, gold targets | 24%, 27%, 28% by seed | 1.596–1.733 ms | 3.824–5.164 ms | 16,792,779 | Below H3 adequacy gate |
| G | Distilled direct answer MLP | 24%, 27%, 28% by seed | 1.618–1.723 ms | 3.697–4.083 ms | 16,792,779 | Below H3 adequacy gate |
| O | Gold answer oracle | 100/100 | 0 ms by construction | 0 ms | N/A | Diagnostic only; not deployable evidence |

Latency is batch-size 1 and includes each method's implemented input-to-answer path. Host: Linux 6.18.64, Python 3.12.14, AMD EPYC 9V74, 5 logical CPUs exposed, CPU-only; float32 where applicable; thread limits are in `benchmark.json`. Energy was NOT_RUN. Offline costs: A lexical feature generation 0.075 s; B spaCy load plus feature generation 21.043 s; D train teacher inference 68.353 s; per-seed C fit 1.157–1.946 s, E 1.075–1.105 s, F 13.200–13.754 s, G 12.780–13.496 s. C/E model artifacts are about 40 KB, while direct MLP pickles are about 16.8 MB.

## Registered hypothesis decisions

### H1 — FAIL for this task

A and B both achieve 100%; B−A is 0 percentage points, paired story-bootstrap 95% CI [0, 0]. Registered requirement was at least +1 pp plus a CI excluding zero. B's extraction coverage is 100%, so the failure is not caused by an observed coverage deficit. The small-vocabulary scripted language and A's train-source grammar coverage plausibly make this task uninformative for representation lift; that is a limitation/alternative explanation, not evidence about why historical systems failed.

### H2 — NOT_RUN after contaminated measurement

Mechanical analysis reports C−D accuracy 0 pp, CI [0, 0], and D/C p50 speed ratio 3.175×, story-bootstrap 95% CI [3.036, 3.359]. C artifact bytes are lower (40,445 vs 15,242,296). However, the common runner freeze guard calls `installed_model_tree_hash()`, which imports spaCy before all isolated workers start. Consequently every method reports `runtime_modules.spacy: true`, including C/F/G, and every worker reports exactly 500,432,896 bytes peak RSS. Thus the speed ratio is a measurement from a spaCy-contaminated worker and the RSS comparison is non-discriminating; it cannot establish a spaCy-free runtime or the registered memory condition. The frozen `analysis.json` is retained unchanged and says FAIL from its mechanical gate computation. This report's research adjudication is NOT_RUN because those resource observations are invalid for the intended H2 claim. No result is retroactively repaired by inference. Corrected harness must use a fresh untouched validation source or a newly preregistered independent dataset; this viewed validation set is closed to tuning.

### H3 — NOT_RUN

F mean accuracy is 26.33% (seed values 24%, 27%, 28%), well below the preregistered 95% adequacy threshold. F/G also reached their 150-iteration cap with non-convergence warnings on all three seeds (warnings and losses are preserved in `profile.json`). Per protocol, a weak comparator does not establish a classical advantage; H3 was not evaluated. The MLP path has lower observed latency, but accuracy is inadequate.

## Independent audit and known issues

`independent_audit_eval.json` reports PASS: all 1,600 expected predictions (A–O plus learned seed arms) replayed, with zero missing/extra rows, zero prediction mismatches, zero metric recomputation errors, zero distillation-target mismatches, and no target coverage error. It also verified the query-time input behavior. A first audit invocation without `PYTHONPATH=.` failed before audit output with `ModuleNotFoundError: No module named 'experiments'`; it is preserved in [`attempt_001/README.md`](attempt_001/README.md). Rerunning the same frozen verifier with `PYTHONPATH=.` succeeded. This was an invocation/import-path issue, not a prediction correction.

The all-worker spaCy import is a benchmark harness defect. It contaminates runtime dependency inventory and peak RSS and can affect process initialization. Do not compare worker RSS in this archive as architecture evidence. The per-query latency values are preserved but should be treated as contaminated/exploratory for H2. The single validation screen is not a basis for statistical generalization beyond the 20 stories.

## Reproduction

From repository root, with the frozen `experiments/babi_task03_h1_h2_h3/requirements-lock.txt` environment:

```bash
PYTHONPATH=. .venv-r40/bin/python scripts/run_r40_babi_task03.py --split eval
PYTHONPATH=. .venv-r40/bin/python scripts/verify_r40_babi_task03.py --split eval
.venv-r40/bin/python scripts/benchmark_r40_babi_task03.py
.venv-r40/bin/python scripts/analyze_r40_babi_task03.py
sha256sum -c results/r40_babi_task03_h1_h2_h3_20261205_r1/SHA256SUMS
```

The runner fails closed against a changed freeze manifest. The above evaluation command documents the original run and must not be rerun against this viewed validation set for model selection. Raw per-query outputs, per-seed pickles, profile, benchmark, unmodified registered analysis, independent audit, freeze manifest, and checksums are retained in this directory and `experiments/babi_task03_h1_h2_h3/freeze_manifest.json`.

## Next research step

Keep the overall objective active. First prepare a new runner whose resource guard does not import runtime packages in measured workers, and test that isolation only on synthetic fixtures. Then pursue a harder, source-grounded task where representation is genuinely ambiguous and the classical mechanism's intended structured reasoning is directly exercised. Require an adequate, converged lightweight neural comparator before opening any evaluation split. Preserve this screen, its contaminated benchmark, and its negative/NOT_RUN outcomes unchanged.
