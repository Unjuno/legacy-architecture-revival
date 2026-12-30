# R510 · Exact compilation can expand a small model

**Functional PASS. Resource FAIL.** [Plan](../../research/R510.md)
e716050d · [compiler](../../scripts/r510.py) and [native selector](../../scripts/r510.cpp)
41d56278 · [summary](report.json) · [blocks](blocks.jsonl) · [host](meta.json)

|Selector|Parameter bytes|Peak KiB|Median ns per choice|
|---|---:|---:|---:|
|R509 MLP|2824|1792|1584|
|Ordinal table|53840|1840|1158|
|Frozen switch|0|1780|360|

Median paired online/table ratio 1.305 (rank interval 1.202–1.586).
The table fails all three resource gates. Its 19.1-fold expansion
is specific to this representation. The switch has no learned
parameters. All payloads exclude common code and inputs. Peak process
memory includes runtime overhead. This measures question selection
only. Neither conversion nor MLP beats the switch on this workload.
The MLP and table retain R509's quality for the eight listed sizes.
Use the switch when throughput dominates. If choosing by agreement
alone, the MLP had higher panel averages but missed conclusive
evidence for a full point of improvement.

## Why rank replacement works

For either endpoint, each of the six remaining fields precedes,
follows or is incomparable to it in the transitive closure. Their
joint relations therefore form a multiset of six elements from
nine types. Include both possible directions of the endpoint pair
and the incomparable case. Counts determine every R504 feature.
All acyclic inputs are covered, with impossible combinations also
retained. This yields 2692 distinct keys. Pack the eight integer
features in four bits apiece. Each sorted record uses a 32-bit key
and eight 16-bit ranks, one per size. For a given size, equal rounded
scores receive equal ranks. The first maximum is unchanged. This
guarantee concerns the frozen score convention and finite domain,
not arbitrary floating backends or unseen sizes.

Checked native and Python rank order on 64608 entries across three
fits, and each native selector choice on the R509 graphs. Raw result
IDs 0, 1, 2 correspond to the rows above. Values are total ns, peak
KiB and index sum. Each fresh process checks all choices before
timing 4 passes of 512 graphs × 8 sizes, one request at a time.
21 paired blocks rotate fits. Ratios report min, ranks 6, 11, 16,
max. Host variation and warmed caches limit interpretation. Shared
domain construction took 20.64 ms and per-fit conversion 22.88–28.39 ms
excluding disk writes and validation. Prior training costs in R509.
Next test a smaller domain by enforcing transitivity before export.

Little-endian Linux, GCC 14.2, float64 or integer lookup. Same CPU,
clock and Python stack as R509. Keep assertions enabled.

    g++ -O3 -std=c++17 -Wall -Wextra -Werror scripts/r510.cpp -o /tmp/r510
    OPENBLAS_NUM_THREADS=1 python scripts/r510.py /tmp/new510 /tmp/r510
    OPENBLAS_NUM_THREADS=1 python scripts/audit_r510.py /tmp/new510
