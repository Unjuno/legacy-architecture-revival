# SHRUTI bounded bank/switch mechanics screen

**Status: UNCERTAIN / INCOMPLETE_ARCHIVE.** The independent verifier validates 576 predictions, aggregate overflow/duplicate/join counts, full-capacity closure, bounded lower-k semantics, and all archive hashes. However, this archive saves only ignored-activation counts, not the ordered ignored activation identities required by the registered gate. The full registered event-set criterion is therefore not verifiable from this run. Preserve it unchanged; a corrected rerun will use a new archive. No speed, efficiency, full SHRUTI fidelity or H1/H2/H3 claim.

## Protocol

See [registered plan](../../research/R3_SHRUTI_BANK_SWITCH_PLAN.md), frozen runner commit `f89ece5d046390b32505f3b43b709e13caa8d69a`, and [runner instructions](../../experiments/shruti_cm5/bank_switch_README.md). This project-authored finite model has 3 seeds, 6 entities, 8 unary predicates, 30 positive two-premise rules, exhaustive 48-atom queries, and k banks per predicate for k∈{1,2,4,8}. A documented insertion-order policy collapses duplicates and ignores new distinct activations after k banks. The oracle is a full-capacity set-based least fixed point.

Reproduce the original run from a clean checkout at the registered commit:

```bash
python experiments/shruti_cm5/bank_switch.py \
  --run results/shruti_bank_switch_YYYYMMDD_r1 \
  f89ece5d046390b32505f3b43b709e13caa8d69a
```

Partially audit this archived run (full event-set gate is not met):

```bash
python scripts/verify_shruti_bank_switch.py
```

## Results

| Capacity k | Exact query answers | Ignored activation events | Active atoms summed across seeds |
|---:|---:|---:|---:|
| 1 | 34 / 144 | 15 | 22 |
| 2 | 56 / 144 | 12 | 44 |
| 4 | 100 / 144 | 6 | 88 |
| 8 | 144 / 144 | 0 | 132 |

At k=8 (more banks than the six entities available to each predicate), every query matches the full closure for all three seeds. At smaller k, FIFO overflow changes which atoms remain active and exact agreement falls. This is a property of the registered bounded policy and synthetic rules, not a general SHRUTI accuracy curve. Query labels are dependent observations from only three small theories; do not treat the 144 query denominator as 144 independent samples.

Observed full process wall time was 0.058 s and peak RSS 33,840 KiB in Python 3.12.14 on Linux, AMD EPYC 9V74 virtualized environment (5 logical CPUs; runner CPU-name field was empty). These tiny-run end-to-end figures include serialization and are descriptive only; no timing gate was registered and there is no matched baseline timing or hardware replication.

## Interpretation and limitations

The 1992 paper motivates k predicate banks, duplicate collapse, bounded overflow and multi-antecedent matching. This screen models only finite unary atom storage plus two-premise joins. It does not simulate oscillators, temporal synchrony, the actual k-ensemble switch circuit, typed-variable compression, argument binding, SPMD messages, or CM-5 hardware. Its O(k^m) or O(k²) source complexity statements are not tested by this experiment. This is not evidence for why historical systems did or did not perform well. H1, H2, H3 and historical causation are NOT_RUN.

All raw theories, predictions, summary, environment and checksums are preserved here. From this directory, `sha256sum -c SHA256SUMS` validates all four data files.


The next run must be archived under a new directory with a complete event ledger; this archive remains immutable and incomplete.
