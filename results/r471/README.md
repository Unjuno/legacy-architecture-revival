# R471 · Six comparisons identify a signed reference priority

[Registration](../../research/R471.md) 54011c6 · [Host](meta.json)
dbad67a · [Census](census.json) · [Replay](runs.jsonl) ·
[Audited summary](summary.json) 26d8298

**H08 PASS within this finite grammar. H06 PASS on R470 replay.**
Six adaptive probes identified 48/48 orders. Exhaustive elimination
on those same probes and greedy balanced elimination also scored
48/48. With six random distinct questions modulo reversal, first
consistent selection recovered 442/1152 and only 128/1152 had one
consistent order. These counts share question sets across targets.
No learned generator was needed or tested.

Three of the 24 [R470](../r470/README.md) transcripts needed one
extra question each. Repaired induction corrected all 44 small
and four wide errors, lost zero correct decisions and left 12240
unchanged. Fresh six-probe recovery from the agenda alone also got
12288/12288 exact groups including tied deferrals. Actual agenda
probes use values 9–11, outside the training range. The replay
keeps all attributes and group identities fixed.

## Why six suffice

A descriptor consists of a permutation of field indices 0,1,2 and
one direction (+1 or −1) per position. Three isolated unit contrasts
establish field directions. To compare two priorities, favor the
first field and disfavor the second with the third tied. Whichever
preference prevails identifies the higher priority. Compare positions
(0,1), (1,2), (0,1), swapping when the second wins. After the first
two comparisons the least important field is last. The third orders
the remaining pair. Each nonzero contrast has only two possible
answers. A zero contrast always ties. Five queries have at most 32
distinct transcripts, below 48, so six are worst-case optimal in this
noiseless grammar. This argument fails with abstentions, context
dependence or omitted fields. The fixed runner binds the validated
descriptor to integer tuple comparison. No query callback in service.

## H09 on supplied records

Median of 24 fit medians, seven shuffled passes. Service includes
reading the fields and returning all statuses for 256 groups of
16 candidates. Build includes agenda labels and binding. The
enumeration arm uses the direct strategy to schedule its questions
then filters all orders. The table build samples 27 probes once
per fit. The known comparator needs no discovery.

|Policy|Build µs|Service ms|
|---|---:|---:|
|Known tuple|—|0.650|
|Six probes, bound tuple|50.32|0.727|
|Same probes plus enumeration|110.35|same executor|
|Greedy elimination|1021.88|same executor|
|Perfect sign table|187.92|7.273|

Mean paired reference minus twice descriptor service time in ms,
with adjusted 97.5% intervals. Table **PASS** +5.660 [5.308,6.048].
Known tuple **FAIL** −0.735 [−0.800,−0.672]. Twofold service gain
depends on the interpreter. Keep the existing explicit tuple rule
where known. For an unknown strict policy, use adaptive identification
only if its grammar and answers can be trusted. Next test an omitted
field or noisy decisions with independent validation and abstention
before binding. No claim about semantic extraction, KODIAK, H2,
memory, or general architecture superiority.

## Replay

Linux, CPU 0 Xeon Platinum 8573C, unmanaged reported 2300 MHz,
CPython 3.12.14 integer operations, single thread. R470 dependencies
and archive required. Synthetic inputs and audit excluded from times.
Resample 24 replay IDs jointly 20000 times, PCG64 47199. One
teacher and repeated query policy, no population of language tasks.
Times in raw files and summary are ns.

```sh
python scripts/verify_faustus_agenda.py
python scripts/test_r471.py
OPENBLAS_NUM_THREADS=1 python scripts/r471.py /tmp/new471
python scripts/report_r471.py /tmp/new471
```

Existing verifier and three tests passed. The independent vector
audit checked all signatures, regenerated random draws, reconstructed
the surviving orders and checked group outcomes. Reanalysis of
census.json and runs.jsonl reproduced summary.json byte for byte.
