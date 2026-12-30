# R86 pre-data mechanics and budget fixture

**Status: PASS for mechanics only; NOT an H3 result.** This artifact was produced before the R86 preregistration/code-lock commit and before any confirmation corpus or route outputs were generated. It must not be reported as marker-vs-GNN confirmation performance.

The deterministic fixture used one 16-node, 31-edge graph (seed 98,600,017) and 256 queries. Independent BFS and fixed-point bitset marker labels matched on every query; an independently reconstructed candidate enumeration/hash ordering selected exactly the same query IDs; Q=1/16/64/256 subsets had the registered stratum counts; frozen GNN PyTorch and NumPy predictions matched exactly.

On this active host, the single-fixture batch-1 GNN timing projected 0.594 h for 7.077 million registered GNN forward calls. Representative full-row JSON parsing, prediction/timing serialization, and a measured 32-MiB disposable-file read/write sample project 0.0082 h of additional work. The resulting **2x conservative extrapolation is 1.204 h**, below the registered 12-hour wall limit. The fixture is not a statistically representative performance study; it is only a budget check. Full run wall time and RSS remain measured per the locked protocol.

The machine snapshot, full fixture JSON, exact source hashes, and file checksums are included. The temporary IO test file was deleted by the fixture script.
