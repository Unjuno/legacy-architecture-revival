# R21d same-class environment replay — attempt001

Date: 2026-12-10. Status: **PASS_EXACT_REPLAY; RUNTIME ADVANTAGE REPEATS NARROWLY; NO H1/H2/H3 RESULT.** The preregistered same-workload repeat completed on an environment reporting the same CPU class and software versions as R21c. It is not a cross-hardware comparison.

## H / T / D / C / U

- **H:** Reproduce the R21c exact output contract on the same deterministic 60-graph workload; record the new environment's timing ratio without predicting a direction.
- **T:** Run the frozen R21c implementation unchanged with 60 graphs (10 seed clusters × 2 sizes × 3 degrees), then use the existing independent verifier and analysis. R21d preregistration and environment scope amendment were committed before execution.
- **D:** Output equality passes only if M0, Mpath and Q0 match on all 60 instances under the independent verifier. The measured speed ratios are descriptive; no efficiency pass threshold was preregistered for this repeat.
- **C:** Hardware model, KVM, OS and Python match the original record, but the physical host, CPU clock/governor and system load are unknown. Timing variability cannot be attributed to hardware versus run conditions.
- **U:** Same deterministic graphs are reused; this is not independent task data, H1/H2/H3 evidence, a twofold efficiency result, natural-language-to-structure measurement, agenda evaluation, or historical-cause evidence.

## Results

| Measure | R21c original | R21d repeat | Interpretation |
|---|---:|---:|---|
| Exact output parity | 60/60 | 60/60, independent audit PASS | Same accepted sets/descriptors and operation counts |
| Q0/M0 full-route latency ratio | 1.1383 (95% seed-cluster CI 1.1278–1.1477) | **1.1167 (1.1075–1.1264)** | M0 remains faster than this BFS implementation by about 10.4% in latency; this is well below the project's 2× target |
| Mpath/M0 secondary ratio | 1.1022 (1.0938–1.1106) | 1.1028 (1.0916–1.1143) | Path-retaining marker remains about 10% slower than path-free M0 |

The R21d CI sits just below the old CI, with a gap of about 0.0014 in the ratio estimate; this is not an independent task replication. A separate **post-hoc exploratory** paired-seed calculation estimates the R21d−R21c Q0/M0 ratio shift at −0.0216 (seed-cluster bootstrap 95% interval −0.0301 to −0.0130). It is not a registered decision and its interval covers only variation across the ten reused graph-seed clusters; it cannot identify a host or hardware cause. Per-seed deltas and the calculation are in [`paired_delta_posthoc.json`](paired_delta_posthoc.json), reproducible with [`analyze_r21d_cross_run_delta.py`](../../scripts/analyze_r21d_cross_run_delta.py).

The aggregate of graph-median full-route times was about 462.6 ms for M0, 496.5 ms for Q0 and 559.5 ms for Mpath (arithmetic mean across the 60 registered graph configurations). Across all ten timing repetitions per graph, summed measured route time was 281.1 s for M0, 302.0 s for Q0 and 341.0 s for Mpath. R21d's summed repeated-route times were about 11–13% higher than the archived R21c values, while the relative Q0/M0 ratio changed by about 1.9% in the slower direction. The same CPU-class label and missing host/load controls prevent causal attribution.

**Decision:** `PASS_EXACT_REPLAY; NARROW IMPLEMENTATION-LEVEL ADVANTAGE REPEATS; H1/H2/H3 NOT_TESTED`. This is a repeatability result for a small synthetic structured-graph workload. It does not meet the 2× goal and says nothing about language acquisition, semantic agenda/acceptance, neural comparators, energy, or historical causes.

## Verification and integrity

- `scripts/verify_faustus_r21c.py` independently reports `PASS`, 60/60, zero errors.
- `scripts/audit_r21d_replay_identity.py` reports exact identity for the 60 input paths, metadata and SHA-256 hashes, and structural metrics/output hashes across old/new archives (60/60).
- `scripts/analyze_faustus_r21c.py` emitted the explicitly post-hoc degree-stratum report. Degree ratios are exploratory and did not change the registered summary.
- Runner-generated `sha256sums.txt` verifies all 64 files when checked from this archive directory. The initial check from repository root failed because those paths are relative to the archive; a second documentation command also used the wrong working directory. Both failures and corrected commands are preserved in [`FAILED_COMMANDS.txt`](FAILED_COMMANDS.txt). `R21D_SHA256SUMS` covers the finalized archive contents except itself.

## Reproduction

From repository root, the runner replay was executed from the preregistration/amendment commit listed in [`R21D_RUN_CONTEXT.json`](R21D_RUN_CONTEXT.json). The analysis scripts added after the run are committed with this archive:

```bash
python experiments/faustus_r21c/run.py run --out results/faustus_r21d_environment_repeat_20261210_attempt001
python scripts/verify_faustus_r21c.py results/faustus_r21d_environment_repeat_20261210_attempt001
python scripts/analyze_faustus_r21c.py results/faustus_r21d_environment_repeat_20261210_attempt001
python scripts/audit_r21d_replay_identity.py --old results/faustus_r21c_provenance_symmetry_20261207_r1 --new results/faustus_r21d_environment_repeat_20261210_attempt001 --output results/faustus_r21d_environment_repeat_20261210_attempt001/structural_reproduction_audit.json
python scripts/analyze_r21d_cross_run_delta.py --r21c results/faustus_r21c_provenance_symmetry_20261207_r1/metrics.json --r21d results/faustus_r21d_environment_repeat_20261210_attempt001/metrics.json --output results/faustus_r21d_environment_repeat_20261210_attempt001/paired_delta_posthoc.json
```

Machine details, commits, commands and unavailable observability fields are in `R21D_RUN_CONTEXT.json`. No network, paid service, model or dataset payload was used.

## Next step

Do not repeat this same-class replay as if it were a hardware comparison. A true environment contrast needs a controlled, separately identified hardware class and repeated runs, neither available here. Continue with the pre-data semantic gates and, when independently reviewed and authorized, measure the full language-to-structure-to-answer path. Overall objective remains **ACTIVE / NOT COMPLETE**.
