# R21c: symmetric path-provenance cost comparison

Status: **COMPLETED — PASS_NARROW_OUTPUT_EQUIVALENCE; PATH-FREE M0 LATENCY ADVANTAGE ON THE REGISTERED SYNTHETIC GRID.** Protocol commit `5c00277` predates the R21c runner and all R21c fixture/full-input generation. The runner/verifier commit `2f67fe2` predates the full inputs and timing. See the [full report](../results/faustus_r21c_provenance_symmetry_20261207_r1/README.md). This is not H1/H2/H3 or historical-cause evidence.

## Motivation and scope

R21b compared exact accepted marker/concept/property sets and factored suggestions. Static source audit found that its marker executor copied and retained path tuples on every recognized transition even though R21b immediately projected paths away; its BFS retained no paths. R21c isolates that implementation asymmetry for the same narrow Table-2 path recognition contract. R21b remains immutable and its observed values remain measurements of the exact implementations it ran.

## H / T / D / C / U

- **H:** A path-free combined-DFA marker executor (`M0`) and path-free Table-2 BFS (`Q0`) produce identical accepted sets and factored descriptors on fresh inputs; removing unused provenance work from M changes the paired latency comparison relative to the legacy path-retaining marker route (`Mpath`). No direction of speed change is assumed.
- **T:** Add an optional path-free transition in a separate R21c runner, preserving `Mpath` and `Q0` implementations as controls. Freeze an independent accepted-set/descriptors verifier before inputs. Generate 60 fresh graphs using ten new base seeds `(2101, 2203, 2309, 2411, 2503, 2609, 2711, 2801, 2903, 3001)`, sizes 200/800, degrees 2/8/32, and 40 origins. Save graph inputs before scoring. Run ten alternating paired full-route repetitions for `M0` vs `Q0`; include JSON input read/parse, graph indexing, path recognition, canonical output projection and descriptor serialization. Separately time `Mpath` on the same inputs as a diagnostic comparison only. Keep all code, commands, environment details, component timers and per-input raw measurements.
- **D:** Output mechanics must exactly match the independent regex oracle on every graph, and `M0` accepted/descriptors hashes must match `Mpath` and `Q0`. Any mismatch is FAIL and stops timing. Report latency as `Q0/M0` paired graph medians, averaged within the ten seed clusters and bootstrapped across those clusters with 20,000 draws, RNG seed `20261207`. An interval wholly above one favors M0; wholly below one favors Q0; otherwise uncertain. Report Mpath/M0 as a descriptive paired provenance-cost sensitivity with the same clustered interval, explicitly secondary. No ≥2× architecture gate: this is an implementation fairness diagnostic, not H3.
- **C:** Removing paths may alter allocation and memory locality but can also change code generation and interpreter overhead. M0 still uses a combined DFA while Q0 runs per-pattern searches; this is an executor comparison, not a backend-neutral complexity proof. The graph generator is synthetic and may amplify path copying. Equality of path-free outputs does not imply equality of proof explanations.
- **U:** No natural-language extraction, KODIAK agenda acceptance, learned representation, neural baseline, OOD task, energy measurement, or historical-cause claim. The result applies only to this output contract, synthetic graph family, Python version and host.

## Implementation constraints

1. Preserve R21b code and archives unchanged.
2. M0 must not allocate path tuples in its timed route. Its visited key and accepted record must preserve `(marker, concept, DFA state)` semantics and the R21b final output projection.
3. Q0 remains the independent regex-position BFS and must not import DFA transitions.
4. The independent verifier must not import either executor. It must reconstruct Table-2 path acceptance and factored descriptor expansion independently.
5. Do not select thresholds, graph conditions, or report strata after observing R21c timings. Keep exact outputs and all 60 instances.
6. Measure peak RSS only in separate method processes per complete frozen suite and label it suite-level. Do not claim per-query memory from `ru_maxrss`.

## Interpretation rules

If M0 and Q0 remain near the R21b crossover, path-copy asymmetry is insufficient to explain it; inspect other representation and algorithm costs before claiming a mechanism advantage. If M0 moves substantially toward Q0 or reverses strata, attribute the difference only to removing path provenance from this measured implementation. Neither outcome establishes H1/H2/H3, an abstract architecture-wide speed ranking, nor the cause of historical FAUSTUS performance.
