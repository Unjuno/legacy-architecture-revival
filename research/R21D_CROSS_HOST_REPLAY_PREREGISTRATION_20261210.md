# R21d: cross-host replay of the R21c FAUSTUS mechanism comparison

Date: 2026-12-10. Status: **PREREGISTERED EXPLORATORY HARDWARE REPLAY; NOT AN H3 TEST.** Register this note before the replay command. The replay answers whether the already-reported runtime ratio is stable across a different execution environment for the exact same frozen input family. It does not add a task or architecture arm.

## H / T / D / C / U

- **H:** The R21c path-free combined-DFA marker executor (M0) and the independent path-free Table-2 regex BFS (Q0) continue to return identical outputs on the exact deterministic 60-graph workload. The cross-host latency ratio is an empirical result; no winner or minimum speedup is predicted.
- **T:** From the clean repository commit containing this preregistration, run the already frozen `experiments/faustus_r21c/run.py run` once into a new attempt archive. Use its exact seeds, graph sizes, degrees, paired timing order, repetitions, bootstrap procedure and input/output contract. Do not edit the R21c runner, analysis code, input schedule, or thresholds. Capture host/OS/Python/networkx/CPU/thread and clock-governor information. Verify exact parity with the existing independent `scripts/verify_faustus_r21c.py` and aggregate with the existing `scripts/analyze_faustus_r21c.py`.
- **D:** The only correctness decision is exact agreement of M0, Mpath and Q0 accepted sets/descriptors on all 60 instances, with independent verifier success. Report Q0/M0 and Mpath/M0 ratios and seed-cluster 95% intervals as observed, even if unfavorable. Compare descriptively with R21c's original 1.1383 Q0/M0 and 1.1022 Mpath/M0 ratios; do not pool intervals or call them independent task replications. There is no efficiency pass criterion in this replay.
- **C:** The same generated graph identities and deterministic seeds are reused to isolate runtime environment. Repeated timings within one host can still be affected by clock, thermal, virtualization, scheduling and interpreter effects. Different Python/library versions or hidden host contention can alter the result. This protocol cannot separate those causes from a generic hardware effect.
- **U:** This reproduces only a narrow synthetic path-recognition and factored-output workload. It does not measure graph construction from natural language, KODIAK agenda/acceptance, a neural baseline, model/representation learning, energy, or the project's end-to-end 2× target. It is not H1/H2/H3 evidence, independent graph-seed confirmation, or historical-cause evidence.

## Fixed comparison and measurement boundary

The R21c runner remains the measurement authority. Its full route times file read, JSON parse, graph deserialization/indexing, executor recognition, accepted-record projection, and factored descriptor construction. M0 and Q0 alternate first position over ten paired repetitions per graph; Mpath is diagnostic only. The runner's fixed bootstrap uses ten seed clusters, 20,000 draws, and RNG seed 20261207. The graph schedule remains seeds `(2101, 2203, 2309, 2411, 2503, 2609, 2711, 2801, 2903, 3001)`, sizes 200/800, degrees 2/8/32, and 40 origins.

Use the current environment's default CPU/thread behavior; do not pin or alter governors. Record available host facts and explicitly mark unavailable fields. Do not add another timing loop, remove outliers, or retune code. Preserve the complete runner output and hash manifest. If the source commit is dirty or verifier fails, preserve the failed/partial archive and do not repair it in place.

## Prior result and interpretation

R21c's source-verified original result is Q0/M0 = 1.1383 (seed-cluster 95% CI 1.1278–1.1477) and Mpath/M0 = 1.1022 (1.0938–1.1106), measured on its recorded AMD EPYC 9V74/KVM environment. Those are implementation-specific synthetic ratios. This replay is paired at the workload level, but the repeated instances are not new independent examples and cross-host ratios must not be pooled into a universal architecture claim.

Primary record: [R21c report](../results/faustus_r21c_provenance_symmetry_20261207_r1/README.md), protocol [R21c plan](R21C_PROVENANCE_SYMMETRY_PLAN.md), and source [Norvig (1989) crosswalk](R75_SOURCE_IMPLEMENTATION_CROSSWALK.md).

Overall objective remains **ACTIVE / NOT COMPLETE**.
