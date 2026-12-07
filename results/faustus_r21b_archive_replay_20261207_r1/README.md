# R21b archived output re-verification — attempt 001

Status: **INDEPENDENT ARCHIVE REPLAY PASS / NO TIMING RERUN** (2026-12-07).

## H / T / D / C / U

- **H:** The archived R21b marker-passing and BFS accepted-record/factored-descriptor outputs still pass the committed independent output verifier when replayed from an untouched copy of the archive.
- **T:** Verify every entry in the archive's existing SHA-256 manifest, copy the archived inputs/metrics into a temporary directory, run the committed independent verifier there, compare its result with the archived verification JSON, and confirm the original directory's tree did not change.
- **D:** Pass requires all manifest entries to match, verifier exit code zero, exact equality to the saved verification report, 60/60 instances, zero errors, and no source-tree changes.
- **C:** The verifier's correctness mechanism may share assumptions with the original protocol. Hashes establish file identity, not the correctness of graph semantics or timing implementation.
- **U:** This rechecks output equivalence only. It does not rerun graph generation, time either method, reproduce the bootstrap, assess semantic plausibility, or establish H1/H2/H3 or historical causation.

## Result

All **69 files listed** by the archive SHA-256 manifest match; the source directory contains 70 files including that manifest. The independent verifier replayed **60/60** graphs with exact marker/BFS output agreement, `independent_audit: PASS`, and zero errors. The generated verification object is exactly equal to the saved `verification.json`. The original archive's 70-file hash/size inventory was identical before and after the replay in a temporary copy.

This validates the archived output-equivalence check; the registered timing decision is inherited from the original result report and was not repeated. That report's registered equal-condition statistic narrowly favors marker passing (Q/M 1.0306, seed-cluster 95% CI 1.0238–1.0376), while dense graph strata and the cumulative-workload sensitivity favor BFS. The aggregate is therefore workload-conditional and remains a mechanism comparison, not H1/H2/H3.

## Reproduction

```bash
python scripts/replay_faustus_r21b_archive.py \
  > results/faustus_r21b_archive_replay_20261207_r1/replay.json
```

The wrapper verifies the archive manifest, uses a temporary copy, and fingerprints the source tree before/after. It uses the Python standard library. `replay.json` records the verifier/wrapper hashes and results. `SHA256SUMS` binds this report and output.
