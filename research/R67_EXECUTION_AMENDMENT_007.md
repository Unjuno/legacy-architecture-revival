# R67 execution amendment 007 — per-program timing lookup

Date: 2026-12-06. Corrected route-isolated RSS measurements and their audit passed. The frozen program adjudicator then aborted before producing any per-program status because it looked for route timing under `metrics.per_seed[seed].timing`; evaluator output stores route timings under `metrics.timing[seed]`. Preserve the failed adjudication attempt under `confirmation/adjudication_attempt_001/`.

Change only the adjudicator lookup to read the existing evaluator schema. No outcomes, bootstrap draws, RSS values, thresholds, or registered criteria change. Commit the correction and attempt before rerunning the adjudicators.
