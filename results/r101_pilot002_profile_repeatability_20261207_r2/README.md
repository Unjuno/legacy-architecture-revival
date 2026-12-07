# R101 pilot 002 profile repeatability screen 002

Status: **PASS_STABLE_MICROPROFILE**. This is a data-free repeated microprofile, not a task performance result or H1/H2/H3 evidence. It cannot satisfy the independent source-review gate for task-data generation.

## Registered question and result

Plan 002 was committed before measurement in commit `0d98ed615782fba600b374430b32c09dad297ea5`. It tests whether 30 train and 30 development timing steps yield more repeatable projected CPU totals than screen 001's three-step windows. Frozen criterion: all five totals ≤14,400 CPU seconds and sample CV ≤10% for `PASS_STABLE_MICROPROFILE`; if all within budget but CV >10%, `PASS_BUDGET_UNSTABLE`.

Five sequential runs on clean commit `0d98ed615782fba600b374430b32c09dad297ea5` all passed the 192-probe schema/mechanics check, collator equivalence, finite query-head gradient, source-hash check, and projected cap. Each included collate in the train/dev timing loop. Projection values (CPU seconds): 7,059.76, 5,794.72, 6,347.25, 6,189.45, 6,402.73. Mean 6,358.78; sample SD 458.33; CV 7.21%; median 6,347.25; range 5,794.72–7,059.76. Therefore the registered decision is **PASS_STABLE_MICROPROFILE**. Screen 001 had CV 10.80%; screen 002 had CV 7.21%. This is an observed difference between two screens, not an isolated effect of timing-window length: screen 002 explicitly fixes the model/NumPy seed while screen 001 did not record an explicit model seed. The screen 002 result stands on its own frozen criterion, but the causal comparison is unresolved; see [comparability amendment](../../../research/R101_PILOT002_PROFILE_REPEATABILITY_AMENDMENT_001.md).

The production labeler RNG replay passed once across nine sequential in-memory fixtures. No task rows, labels, fits, predictions, or scores were generated. Full run reports and source/configuration hashes are archived alongside this summary. Reproduction command for each unique output path: `PYTHONPATH=. python scripts/profile_r101_teacher_pilot002_long.py --report /tmp/r101_pilot002_profile_repeatability_002_runNN.json` (NN = 01..05); parity: `PYTHONPATH=. python scripts/test_r101_teacher_pilot002_label_rng.py`.

## Interpretation and limits

This profile uses one fixed eight-graph/160-query synthetic fixture and a fixed model seed, with 30 optimizer steps and 30 inference steps per run. The 54,000-step multiplier is a registered projection of the microprofile, not a measured training campaign. Five repeats on one host do not characterize between-host variation, thermal/frequency changes, or long-run load. The screen supports only repeatability of this measurement procedure under these conditions. The data gate remains closed pending exact-head independent source review. See the [frozen plan](../../../research/R101_PILOT002_PROFILE_REPEATABILITY_PLAN_002.md) and the immutable [screen 001 report](../r101_pilot002_profile_repeatability_20261207_r1/README.md).
