# Controlled property inheritance: five-seed synthetic integration mechanics

Date: 2026-12-08. **PASS_MECHANICS_ONLY.** This is a temporary synthetic route-and-replay check. It is not a registered result, task-quality estimate, H1/H2/H3 decision, or architecture efficiency claim.

## H / T / D / C / U

- **H:** On five synthetic seed groups, the existing A/B/C/D/E/G/O mechanics-only routes can emit the shared prediction, extraction, and timing interfaces, which the three implementation-independent replay programs can validate.
- **T:** Generate two fit worlds per seed (16 and 64 entities) and 101 development worlds per seed (100 with 16 entities and one with 64); run all four mechanics route runners (H1 A/B, H2 C/D, H3 E/G, and oracle O); merge outputs and run prediction, extraction, and timing replays.
- **D:** PASS if all routes report `PASS_MECHANICS_ONLY`, every independent replay reports `PASS`, and all expected route/seed/scale records are represented.
- **C:** The five-seed synthetic fixture exercises fewer fit/evaluation worlds than the registered study and cannot establish the registered inventory, train-time reproducibility, semantic quality, distributional generalization, or efficiency advantage. H2 uses the pinned local FLAN-T5-small model; timings are a single CPU host run.
- **U:** The production integrated orchestrator was not invoked. The source review and full registered resource gate are still outstanding. No confirmation data were generated or accessed.

## Outcome

Attempt 001 used seed IDs `{11,23,37,53,71}`. All four route runners completed, but the independent prediction replay rejected the seed inventory because its frozen validator permits only the study's IDs `{11,22,33,44,55}`. This is a harness identity error, not evidence about a route. The failed run's partial data, route reports, and error log are preserved under `attempt001_failed_seed_inventory/`.

Attempt 002 used the frozen seed IDs `{11,22,33,44,55}`. The input contains 10 fit worlds and 505 development worlds (101 per seed). Results:

| Measure | Result |
|---|---:|
| Route inventory | A/B/C/D/E/G/O |
| Prediction rows | 47,820 |
| Extraction records | 37,465 |
| Timing records | 4,695 |
| Route reports | all `PASS_MECHANICS_ONLY` |
| Prediction replay | PASS |
| Extraction replay | PASS |
| Timing replay | PASS |
| Wall time | 210.53 s |
| Child process CPU | 212.76 s |
| Maximum child RSS | 787,128 KiB |

Attempt 002's synthetic inputs, raw child and merged outputs, reports, subprocess logs, hashes, and exact driver are preserved under `attempt002_pass/` and `attempt002_driver.py`. The pinned local FLAN-T5-small is recorded in the H2 route report. The data and outputs are generated solely for this mechanics check.

## Interpretation and next step

This confirms five-seed interface coverage in the existing route runners, but not the production orchestrator's schema-v2 manifest, full registered input inventory, source-audit enforcement, failure preservation, confirmation authorization, or the conservative full-run resource budget. Those gates still must pass before registered development generation. The exact source-review target must be updated after this documentation commit; no reviewer report has been received, and no registered data or scoring is authorized by this mechanics result.
