# R21b path-provenance cost audit

Status: **IMPLEMENTATION ASYMMETRY CONFIRMED; EFFECT ON TIMING NOT MEASURED.**

## H / T / D / C / U

- **H:** R21b's marker and BFS timing paths do not perform equivalent path-provenance work, despite comparing accepted marker/concept/property sets and factored candidates that discard path provenance.
- **T:** Trace the measured call path in `experiments/faustus_r21b/run.py`, the reused marker executor in `experiments/faustus_minimal/marker_states.py`, and the R21b projection in `experiments/faustus_r21b/factored.py` and its runner. Confirm whether paths participate in acceptance hashes or descriptors.
- **D:** Asymmetry is confirmed if marker states copy and retain paths during recognition, while the BFS does not, and R21b drops paths before hashing and descriptor generation.
- **C:** Path provenance is a meaningful output for other FAUSTUS applications and can be necessary to explain inferences. Its cost is not intrinsically wasteful in a task requiring proof paths; this audit concerns only R21b's registered output contract.
- **U:** Static source analysis only. No new timings, allocation counts, graph generation, or performance correction was run. The magnitude and whether it changes any degree-stratum decision are unknown.

## Findings

`propagate_with_stats` puts a path tuple in each queued marker state and forms `path + (target,)` for every recognized transition. Accepted records retain that tuple. The R21b `method` then calls `accepted_set`, which projects each row to `(marker, concept, property)`, discarding the path before hashing and before `descriptors` are built. In contrast, `query_search` queues only `(node, pattern_position)` and writes an empty path placeholder for accepted states. Its R21b projection discards that placeholder as well.

Therefore the two timed paths are output-equivalent for the registered target records, but the marker path pays path-copy and path-storage costs that the BFS path avoids. This does not negate the empirical result for those exact implementations; it weakens attribution of runtime differences to marker propagation versus equivalent search as the abstract algorithms. The cost is likely larger on paths/states traversed at high degree, but this has not been measured and is not asserted as an explanation of the observed crossover.

The R21b report should be read as an implementation comparison with this newly identified limitation. Existing archived values, protocol, raw data, and hashes remain unchanged. A follow-up must be registered before measuring: either compare path-free executors for the current output contract or make both methods produce and retain equivalent provenance. A path-free marker implementation needs a mechanics parity check against current accepted-set and descriptor outputs before timing.
