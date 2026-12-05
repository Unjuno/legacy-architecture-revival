# R36 owner-state bitmap comparison

**Status: FAIL_NARROW_H3; independent audit PASS.** R36 changes only per-worker activation deduplication storage in the R35 project-defined asynchronous unary-Horn runtime. The frozen C++ program compares sequential indexed chaining, the original owner-local hash sets, and a fixed-size per-worker bitmap.

## Registered question and outcome

R36 asked whether a dense 256×256 bitset can reduce the hash-set memory/latency burden while preserving exact reasoning, and whether the bitmap async method meets the registered H3 gate against sequential execution. Ten fresh seed clusters generated 60 theories; 120 cells × 3 methods = 360 runs. All completed without method errors.

- Registered sequential/bitmap complete-path ratio: **0.40565**, 95% seed-cluster CI **[0.38341, 0.43632]**. Bitmap is about **2.46× slower** than sequential; the upper CI is below the required 2× speed threshold.
- Registered bitmap/sequential peak RSS ratio: **3.58034**, 95% CI **[3.52846, 3.62572]**. The memory gate also fails.
- Bitmap versus hash diagnostic: hash/bitmap latency ratio **1.29818** (about 23% lower time for bitmap), while bitmap/hash peak RSS ratio is **0.95760** (about 4.2% lower memory). These implementation improvements do not make bitmap competitive with sequential; the RSS endpoint remains about 3.58× sequential.
- Independent audit regenerated all 60 inputs and checked all **184,320** answer rows, least-fixed-point closures, event counters, owner closure digests and archive hashes. Zero discrepancies.

Balanced-cell latency means (seconds) and peak RSS means (KiB):

| Rules/facts | Depth | Sequential time / RSS | Async hash time / RSS | Async bitmap time / RSS |
|---:|---:|---:|---:|---:|
| 1,000 | 4 | 0.00743 / 21,936 | 0.01045 / 21,936 | 0.00844 / 21,936 |
| 1,000 | 16 | 0.00903 / 21,936 | 0.02267 / 21,936 | 0.01559 / 21,936 |
| 10,000 | 4 | 0.02402 / 21,942 | 0.43730 / 92,342 | 0.39541 / 82,215 |
| 10,000 | 16 | 0.03172 / 21,942 | 1.11538 / 200,484 | 0.93179 / 188,140 |
- H3 decision: **FAIL_NARROW_H3**. H1/H2 and historical causation were not tested.

## Protocol and audit

Frozen source commit: `d72794a470d6886b583ddd228ff0db70edd36b5c`. Both async modes use identical queues, owner assignment, rule placement, routing, event termination, query distribution and counters. Bitmap mode stores 65,536 activation bits per worker (8,192 bytes) and derives the owner's closure directly from those bits. The same binary executes all three methods.

Primary analysis averages the eight balanced cell ratios per seed and uses 20,000 seed-cluster bootstrap draws (`random.Random(20261210)` for speed and `20261211` for RSS; percentile indices 499/19499). Host/compiler/CPU conditions, build log, exact binary/source, all 60 inputs, per-method raw outputs and analysis draws are archived alongside this report. `verification.json` will report the independent regenerated-input and event-replay audit; it is excluded from the checksum manifest to avoid self-referential hashing.

Re-run from repository root:

```bash
python experiments/shruti_cm5/native_runtime_r36.py --run results/shruti_bitmap_state_20261205_r1 d72794a470d6886b583ddd228ff0db70edd36b5c
python scripts/verify_r36_native_runtime.py results/shruti_bitmap_state_20261205_r1
python scripts/analyze_r36_native_runtime.py results/shruti_bitmap_state_20261205_r1
```

Do not rerun into this immutable archive. Use a new path for any repeat.

## Interpretation and limitations

The bitmap improves latency and peak RSS versus the hash-set async variant, but the narrow improvement does not meet the primary speed or memory gates. Remaining async costs include event queue synchronization and message fan-out; this experiment does not isolate or prove which cost dominates. The dense bitmap is bounded and compact as a logical payload, but observed process RSS also includes thread/runtime/queue allocations. This is one native operationalization of a unary-Horn task, not source-faithful SHRUTI, CM-5 hardware, or a general limit on marker propagation.

The overall research goal remains **ACTIVE**. R36 completion is not overall completion; next work should investigate another historical mechanism or a modern representation-transfer task, with H1/H2/H3 kept separate.
