# SHRUTI R15b event-transition attempt 001

Status: **PARTIAL / VERIFIER_IMPORT_FAILURE; NO DECISION.** The frozen event engine completed all six cases. The independent verifier then exited with an import error before reading the event file. This attempt is preserved unchanged and is not counted as a mechanics result.

## Commands and outcome

1. Environment capture completed.
2. `python experiments/shruti_r15b/event_engine.py --manifest experiments/shruti_r15b/trace_manifest_v1.json --output results/shruti_r15b_event_transitions_20261210_attempt001/events.jsonl` exited 0 and emitted six rows.
3. `python scripts/verify_shruti_r15b.py --manifest experiments/shruti_r15b/trace_manifest_v1.json --observed results/shruti_r15b_event_transitions_20261210_attempt001/events.jsonl --report results/shruti_r15b_event_transitions_20261210_attempt001/verification.json` exited 1 before verification: running a script from `scripts/` did not place the repository root on `sys.path`, so `experiments.shruti_r15b.independent_oracle` could not be imported. No verification report was written.

The verifier now explicitly adds the repository root to its import path. That correction is source commit `pending-attempt002-freeze` and will be used only in a separate attempt002 directory. The frozen six cases and their expected traces remain unchanged.

## Preserved files

- `events.jsonl`: unverified output from the frozen event engine.
- `runner_stdout.txt`, `verifier_stdout.txt`: captured process output; verifier traceback is retained.
- `environment.json`: available Python/platform fields.

No H1/H2/H3 or performance conclusion follows. The original protocol result remains `NOT_RUN` pending a complete independent audit.
