# R11 initial feasibility attempt — INVALID_EXECUTOR

**Decision: INVALID_EXECUTOR; no H1 candidate decision.** The model output audit discovered that the path executor interpreted a relation direction incorrectly. When a fact says “X is north of Y,” traversal Y→X is north and X→Y is south. The initial runner instead assigned north to X→Y. The independent oracle consequently scored 0/37,260 (three seeds × 12,420 validation queries), proving the whole path comparison invalid. Preserve this run; do not report its apparent model accuracy as a candidate failure or result. The R11 test remains ungenerated.

## Run facts and failures

The committed train/validation archives contained 1,200 train worlds and 400 validation worlds. The pinned DistilBERT encoder (`12040accade4e8a0f71eabdb258fecc2e7e948be`) encoded the train/validation facts in 1,640.15 seconds on CPU. The run completed 3 seeds each for B and C and saved all heads, relation predictions, path predictions, summaries, environment, and runner checksums. Whole-process peak RSS was about 10.7 GiB. These resource figures describe the invalid run only.

The runner's own summary reported A=0.0000, B=0.0904, C=0.0173, O=0.0000. They are not valid architecture metrics because O is structurally wrong. The independent verifier re-encoded all 4,028 validation relations, audited all saved relation predictions, recomputed every route with a separately implemented breadth-first search, and reported `FAIL` with 90,718 path-row mismatches. This diagnostic exposed the executor defect. No post-correction result is inferred from these outputs.

`attempts.jsonl` retains two earlier launch failures: short SHA rejected before input access; then the default Python lacked torch after reading input metadata but before fitting. The successful attempt used `/tmp/legacy-r9-venv` (torch 2.10.0+cpu, transformers 4.57.1).

## Reproduction and boundaries

The original runner is retained at `experiments/path_cue_h1/r11_feasibility.py`; its archived output SHA file is `SHA256SUMS`. `independent_verification.json` is the corrected verifier's explicit FAIL report. `ANALYSIS_SHA256SUMS` covers this report, attempts and README. The corrected executor has been committed for the next fresh validation run. Do not overwrite these artifacts or reuse this viewed validation set for a candidate gate.

H1, H2, H3 and historical causation are all **NOT_ESTABLISHED** by this run. This is an implementation failure, not evidence against the classical path mechanism, the encoder, or structured cue training.
