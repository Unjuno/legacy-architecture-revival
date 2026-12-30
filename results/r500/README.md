# R500 · Runtime cost of robustness

**PASS for the registered engineering budget only.** [Protocol](../../research/R500.md)
7605c7bf, [runtime](../../experiments/faustus_minimal/priority_lottery.py)
and [driver](../../scripts/r500.py) 4e8e2ce5. [Blocks](blocks.jsonl),
[summary](summary.json), [environment and build](meta.json),
[compiler checks](checks.txt).

|Acquisition route|Bytes|Conversion ms|Median µs/attempt|Attempts/s|Process peak KiB|
|---|---:|---:|---:|---:|---:|
|R485 l1m1|2047|6.16|4.898|204145|12632|
|R495 compact|3659|46.19|5.582|179161|12648|
|R499 compact|3869|33.63|5.582|179158|12644|
|R499 full trees|39612|35.71|6.230|160510|12644|

R499 compact takes 1.134 times R485 latency by median paired ratio
(interval 1.013–1.232). The ratio of separate medians differs.
The payload fits the 4094-byte ceiling. Peak process RAM includes
Python, imports and the synthetic input list. Compact and full R499
have identical median process peaks despite a 90.2% payload reduction.
The R485 control is faster and smaller but fails concentrated noise
([R486](../r486/README.md)). Use compact R499 for the [R499 band](../r499/README.md)
under uniform targets. These results cannot establish a teacher
speedup, H1/H2/H3, or real semantic performance.

The compiler retains 63 common probes, a format byte, 65 two-byte
offsets and 105 records. Each record has a four-byte cumulative
ticket bound and 31 bytes for the remaining subtree. Hold tickets
consume the remaining callback budget with dummy strict probes and
a guard. Full mode uses a one-byte tree index in place of each local
subtree and stores all 19 trees. Use trusted compiler outputs only.
The runtime takes a random source and a comparison callback. It
makes no neural model calls. The parity test checks all 1024 strict
reply paths at interval boundaries and three guard replies. Hold
tickets without a tree are checked for abstention and query count.

Single-thread CPython 3.12.14, integer batch one, Xeon 8573C CPU 0,
2300 MHz reported, frequency unmanaged. Conversion includes reading
and validating JSON once per arm, excludes binary writes and upstream
search. See [R495](../r495/README.md) and [R499](../r499/README.md)
for separate fitting and verification costs. Complete discovery and
maintenance costs remain unmeasured. Runtime includes callback setup,
11 comparisons with injected noise, ticket draw for lotteries,
decoding and outcome counting. Source input generation, process
startup and loading are excluded. Seeds 50001–50021 generate common
inputs. Add 100000 for private tickets and 200000 for arm ordering.
Each fresh process warms up on 512 attempts then times 8192.
Ranges and seed-level correct and wrong counts are archived.
Ranks 6 and 16 give 97.34% nominal median coverage under independent
continuous blocks. Host variation and time dependence limit it.
The timing sample uses independent 5% flips only. Quality conclusions
come from prior exact finite checks.

## Replay

From repository root on Linux with Python assertions enabled.

    python -S scripts/audit_r500.py results/r500
    python -S scripts/r500.py /tmp/new500
    python -S scripts/audit_r500.py /tmp/new500

Timings and hence the gate can change on replay. Next compare a
matched-quality learned acquisition baseline including offline
construction and downstream order use before drawing system conclusions.
