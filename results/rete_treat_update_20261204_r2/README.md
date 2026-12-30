# R6 update diagnostic r2 — predictions audited, timing unusable

Status: **UNCERTAIN / TIMING_CONTAMINATED**. The corrected generator ran five seeds, 16 rules, 120 initial facts and 60 insert/delete events. An independent direct-scan audit later verified all 900 predictions with zero mismatches; see `summary.json`, `raw_updates.jsonl`, and `python scripts/verify_rete_treat_update.py results/rete_treat_update_20261204_r2`.

The runner called the all-scan oracle after every update before stopping its end-to-end timer. Therefore end-to-end wall times include audit work that production methods do not perform and are not evidence about speed. Peak traced memory also came from this audit-heavy process. Do not use r2 latency/memory for an efficiency claim. The archived predictions and exact parity remain useful as a first mechanics check, but they will be checked independently against the workload files. r1 runner failure is separately preserved.

The r3 rerun corrects the measurement path, uses three timed repeats per seed with a discarded warm-up, rotates method order, and moves oracle work outside the timed interval. The same frozen threshold is retained.
