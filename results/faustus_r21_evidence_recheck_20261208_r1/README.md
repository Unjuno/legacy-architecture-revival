# R21b/R21c evidence recheck (2026-12-08)

Status: **R21b output recomputation PASS / archive integrity FAIL on one README hash; R21c independent output verification PASS.** No timing or data-generation stage was rerun.

## H / T / D / C / U

- **H:** Existing R21b/R21c results are reproducible at their bounded output-verification scope, and their current archive integrity status can be reproduced.
- **T:** Reran the R21b independent verifier and archive replay wrapper; reran the R21c independent verifier and registered summary analysis on their frozen archives.
- **D:** R21b exact-output audit passes 60/60 with zero output errors; the wrapper returns `INDEPENDENT_ARCHIVE_REPLAY_FAIL` because one listed documentation hash is stale. R21c exact-output audit passes 60/60 with zero errors.
- **C:** The archive replay validates integrity and output mechanics, not semantic fidelity or timing. R21b's existing verifier and replay implementation may share assumptions with the source protocol.
- **U:** No graph generation, timing, memory, energy, model, language input, H1/H2/H3, or historical-cause evidence was added.

## R21b finding

`python scripts/verify_faustus_r21b.py results/faustus_r21b_search_comparison_20261205_r1` returned 60/60 instances, independent audit `PASS`, zero errors. `python scripts/replay_faustus_r21b_archive.py` independently returned 60/60 output verification but overall `INDEPENDENT_ARCHIVE_REPLAY_FAIL`: the sole manifest mismatch is `README.md`, expected `7b9c5a3a76ae19b7507d9d643ee997514e25e50c4841d5b0ca1e8e48baf04751`, actual `a5e571934e9254565f4cf7b2479da03765097a6a1d7e0d9c578b7d21554e96b2`.

Git history identifies the cause: commit `5c00277` edited the R21b README to record the path-provenance audit but did not update the R21b archive's `sha256sums.txt`. The manifest entry remains at the original `cf2f8db` README hash. The old replay record in `results/faustus_r21b_archive_replay_20261207_r1/` incorrectly claims every listed file matched; it is preserved and superseded by this recheck. No data, metrics, inputs, or executable result files failed their checks in the current R21b replay.

## R21c finding and scope

The independent verifier passes 60/60 new synthetic graphs for M0, Mpath, and Q0 accepted-record and factored-descriptor hashes. Recomputed registered summary agrees with the archived result: Q0/M0 full-route ratio 1.1383 (seed-cluster 95% CI 1.1278–1.1477), favoring path-free M0 on this grid; Mpath/M0 is 1.1022 (CI 1.0938–1.1106), showing provenance retention cost in this implementation. The study includes all five Table-2 path classes, but is still a synthetic executor comparison, not H1/H2/H3 or raw-language end-to-end evidence.

## Corrected continuation decision

R1 BFS, R21b, and R21c already cover the narrow Elaboration BFS comparison, all-five-property factored search, and path-retention symmetry. A new generic search study on the same source-derived synthetic task has low incremental value and is not scheduled. The unresolved research question is representation acquisition: accurate language-to-structure construction under independent semantic evaluation, with complete serving-path H1/H2 and a qualified H3 comparison. R75 remains blocked by its exact-hash independent human review; R101 remains source-review gated. Preserve both gates. Keep goal ACTIVE / NOT COMPLETE.

## Reproduction commands

```bash
python scripts/verify_faustus_r21b.py results/faustus_r21b_search_comparison_20261205_r1
python scripts/replay_faustus_r21b_archive.py
python scripts/verify_faustus_r21c.py results/faustus_r21c_provenance_symmetry_20261207_r1
python scripts/analyze_faustus_r21c.py results/faustus_r21c_provenance_symmetry_20261207_r1
```

`r21b_replay.json`, `r21c_verification.json`, and `r21c_analysis.json` preserve the current raw recheck outputs; `recheck.json` binds their concise interpretation and source hashes. The R21c analyzer emits explicitly post-hoc degree strata separately from its registered summary; they are not used to revise the registered decision. `SHA256SUMS` binds each report file except itself.
