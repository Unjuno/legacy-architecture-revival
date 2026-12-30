# R102 preregistration 002 — Amendment 001

Registered 2026-12-08, before attempt-002 benchmark data generation or model fitting. This amendment resolves two analysis details left ambiguous in the original registration; it uses no attempt-002 benchmark outcomes.

## Development-depth gate and selection

Treat K=8 and K=16 as separate candidate serving depths. For each depth, compute micro-F1 and exact per-marker accepted-set accuracy separately for each of the four in-distribution development graph cells, then average each metric over the four cells and five paired model seeds. A depth qualifies only when both averages are at least 0.99. If neither qualifies, confirmation is `NOT_RUN_CONFIRMATION / DEV_SCREEN_FAIL`. If one qualifies, select it. If both qualify, select the one with the lower median complete-route development latency, using the preregistered randomized five-repeat measurements pooled over the four in-distribution cells and all five seeds; exact latency ties select K=8. The selected depth is used for both E and P in confirmation. This makes the gate conservative at the depth actually served and avoids averaging a failing depth into a passing one.

## H_aux reporting

Retain the original pooled-primary H_aux decision as the primary secondary-analysis status. In addition, report the paired P−E exact-set and micro-F1 bootstrap intervals, and the registered PASS/FAIL/UNCERTAIN rule, separately for each of all six confirmation graph cells. Use the same 10,000 two-way paired bootstrap draws, resampling confirmation graph seeds and matched model seeds. Cellwise results are descriptive strata; they do not replace or multiply the primary pooled H_aux decision.

## Scope

H3 quality and speed decisions remain restricted to the four registered primary cells. Report full-route p50/p95 over all cells and separately for the primary four; use only the primary-four paired bootstrap ratio for the H3 speed gate. The two larger/dense cells remain out-of-distribution descriptive results. The model memory comparison remains an isolated-process peak-RSS check and is not bootstrap-resampled.

This amendment changes no model, input, target, seed, training budget, threshold rule, primary H3 margin, speed threshold, or memory criterion. Its first application is before attempt-002 data generation.
