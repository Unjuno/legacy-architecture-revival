# RAMS H1 CPU profile attempt 001 — implementation failure

Status: `FAILED_IMPLEMENTATION`; no budget projection and no H1 performance result.

## Frozen intent

This was the Amendment 006 train-only 64-record reservoir profile (seed 4508), not model evaluation. The exact command was:

```bash
python scripts/profile_rams_h1_budget.py /tmp/RAMS_1.0c.tar.gz
```

The running source was committed as `ff7480b79d1c149d807c488de9ce29bcd425de52`, SHA-256 `f0efb268d675d3cfe08bb517e041ac33a407dbc5290e6d509e3287c10f3171f7`.

## Observed outcome

The process sampled and parsed 64 records from the official **train** member only. The A one-pass profile completed in memory. B loaded the pinned tokenizer/encoder and entered its one-micro-epoch forward/backward route, then raised PyTorch `RuntimeError: Trying to backward through the graph a second time`. Candidate chunks for one record share the encoder autograd graph; the implementation freed it after the first chunk. The process exited nonzero before it printed aggregate timings, pair counts, or peak RSS. Exact per-stage elapsed time was not recorded. The invocation returned after approximately 26 seconds of tool-observed wait, which is not a full-process benchmark record.

No weights, text, document identifiers, predictions, or metrics were written. No dev/test archive member or annotation was opened. The consumed train sample is excluded from any quality evaluation; this failed budget attempt did not produce an H1 result.

## Correction and disposition

The profiler now retains each record's encoder graph across candidate chunks and frees it after that record's final chunk. The source correction is prospective and will be committed separately. Rerun the same preregistered reservoir profile as attempt 002; preserve this failed attempt unchanged. The overall RAMS H1 status remains `NOT_RUN` until a valid budget screen and, if eligible, the registered model fits.
