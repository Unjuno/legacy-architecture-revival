# R107 varied-topology duplicate profile — attempt 006

**Status:** exploratory resource profile on temporary noise-only shape records. No registered graphs, labels, models, or task outputs were created. R107 remains `NOT_PREREGISTERED`.

After the initial profile, a separate design audit found density allocation could collide graph IDs if the two density classes independently reused indices 0–24. The run source actually uses the corrected collision-free allocation introduced in [Amendment 009](../../research/R107_DESIGN_DRAFT_AMENDMENT_009.md); the historical contract correction and its arithmetic audit are recorded separately. This does not convert the performance profile into a registered result.

## H / T / D / C / U

- **H:** The role-colored WL prefilter plus exact VF2 can audit the draft's per-density, three-split graph count within a modest standalone wall-time budget under varied noise topology.
- **T:** Construct 80-node directed labeled noise-only records with 160 facts (sparse) or 640 facts (dense), 12 origin-role nodes and 16 candidate-role nodes. Profile 24, 250, and 750 records per density at requested exact-copy fractions 0% and 10%, with three repetitions per cell. The 750 count distributes 250 records to each of three split names. Measure WL time and full `duplicate_pairs` time.
- **D:** At 750 records, three-run median full scan was 1.410 s sparse and 3.909 s dense at 0% duplicates; 1.863 s sparse and 5.637 s dense at 10%. The latter found 75 exact duplicate pairs in each density cell. No threshold was preregistered, so this is descriptive and `UNCERTAIN`, not a pass.
- **C:** The graph topology omits the ten planted witness paths. Exact copies are injected by design; all other graph records are deterministic draws from the same contract-like index universe, not independently sampled semantic workloads. VF2 cost depends on WL bucket occupancy and graph shape.
- **U:** One CPU/software stack, three repetitions per cell, noise-only facts, no production generation or manifest serialization, and no independent source review. NetworkX 3.7 emitted its directed-WL version warning. The duplicate audit is only one part of end-to-end cost.

At 750 records the all-pair count is 280,875. In the 0% condition, all 750 WL keys were unique, so no exact VF2 pair checks were required. In the 10% condition, maximum bucket size was two and 75 copies were detected. This suggests WL prefiltering suppresses pairwise work for these specific fixtures; it does not characterize real data's collision distribution. Process high-water memory across the run was 81,220 KiB.

## Reproduction

```bash
python scripts/profile_r107_duplicate_varied_shapes.py --output /tmp/r107-varied-profile.json --max-n 750 --repeats 3
```

The command refuses to overwrite an existing report. Runner source is snapshotted in `source/` and hash-bound. The 750-record scale is 250 per split, per density. Combining sparse and dense medians arithmetically is not a directly measured mixed-cell run. These data are resource diagnostics only, not H1/H2/H3 evidence or architecture-speed evidence.
