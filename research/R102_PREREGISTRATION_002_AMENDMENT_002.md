# R102 preregistration 002 — Amendment 002: runtime budget

Registered 2026-12-08, before attempt-002 benchmark graph generation, target creation, or model fitting. This amendment responds to the required data-free runtime and memory projection; no attempt-002 benchmark examples or registered graph seeds were used.

## Measurement

The profile is archived at [`budget_profile.json`](../results/r102_attempt002_budget_profile_20261207_r1/budget_profile.json), with its procedure and limits in the adjacent README. It used eight in-memory synthetic fit-shape probes from reserved seeds 780001–780008, three measured repeats after warmup, one-thread deterministic CPU execution, and no benchmark files. The estimate scales the measured median exact-loss/update epoch from 8 to 80 fit graphs and the measured development pass and full repeated development timing harness from 8 to 40 graphs. It includes a post-fit development pass, 30 epochs, all five paired seeds in both E and P, and a 1.25 safety factor.

The projected aggregate is 15,487.81 s before the safety factor and **19,359.77 s with it**, exceeding the originally registered 14,400 s cap. Confirmation-shape probing measured K=16 forward medians from 0.06 to 0.90 s across six conditions. Process peak RSS was 1,460,796 KiB (about 1.39 GiB), against 16 GiB cgroup memory; this leaves more than the required 20% headroom. These numbers are environment-specific projections, not benchmark performance results.

## Updated cap and stop behavior

Increase the aggregate fit/development wall-time cap from 14,400 to **22,000 seconds**. If training reaches 22,000 seconds before all ten paired models and their registered development evaluation are complete, preserve all partial checkpoints, epoch histories, and progress records; mark the screen `BUDGET_EXHAUSTED`, do not run confirmation, and do not claim H3 or H_aux. No other sample sizes, seeds, model settings, selection criteria, metrics, thresholds, or confirmation gates change.

The additional 7,600 seconds is based on the pre-data full-path estimate plus its 25% safety factor and roughly 2,640 seconds of remaining headroom. The estimate assumes the full 30-epoch maximum for each model; early stopping can reduce actual usage. This amendment does not authorize external compute or paid APIs.
