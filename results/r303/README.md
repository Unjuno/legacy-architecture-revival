# R303 · Streaming wins cold, indexing wins on reuse

**H02 PASS, H09 PASS for one cold five-state shortlist.** All 36
ordered top-1024 outputs matched byte for byte. Streaming used 97.38%
less mean native peak RSS and took 84.48 ms versus 528.98 ms including
setup, a 6.26× cold speedup. Across three blocks the largest upper
99% ratio limits were 0.0269 for memory and 0.1863 for time. These
are construction results. H1–3 and inference speed were not tested.

|Five states, 36 traces|Mean setup ms|Mean scan ms|Mean peak KiB|
|---|---:|---:|---:|
|R223 index and R225 scan|523.72|5.26|84620.7|
|Streaming|0.005|84.48|2214.8|

At unchanged means, one reusable index costs 523.72 + 5.26 times
the number of searches in ms, with the multiplier applied to 5.26
only. Streaming costs 84.48 ms per search. The projected crossover
is 6.61 searches. Prefer streaming for one to six and indexing from
seven when memory permits. This estimate uses first scans, not a
measured repeated workload. Validate it with actual warm sequences.

## What grows with state count?

|States|Reachable topologies|Minimal languages|Projected endpoint bytes|Mean streaming ms|Peak KiB range|
|---:|---:|---:|---:|---:|---:|
|4|5248|56014|2681728|2.38|2040–2120|
|5|160675|3705306|82104925|84.48|2104–2344|
|6|5931540|286717796|3031016940|4073.15|2328–2440|

The projection is 511 one-byte endpoints per reachable canonical
topology, before padding, transitions and mask metadata. No six-state
resident index was allocated. The four- and six-state screens use
three archived five-state observation traces each to exercise search.
They measure neither recovery nor population accuracy at those sizes.

Streaming enumerates BFS transitions, computes distinguishable state
pairs for every acceptance mask in parallel, and evaluates only the
prefixes needed by the 40 observations. At most 1024 rows per error
count are retained in traversal order. Later rows in a full bin cannot
enter the first 1024. This removes persistent endpoint storage but
repeats enumeration. The mask representation supports up to six
states in one 64-bit word. No larger-scale extrapolation is warranted.

## Audit and replay

Run `bash scripts/replay_r303.sh /tmp/new303` on Linux x86 with AVX2,
POPCNT, GCC, Python and NumPy. [Protocol](../../research/R303.md),
meta.json, wrapper and summary identify versions, flags and seeds.
One pinned thread, uncontrolled clock, batch one. Cold timing starts
after trace input and ends before output serialization. RSS is native
process VmHWM before output. Neither includes the Python harness.
Raw ns and KiB. Summary vectors are mean, minimum, median, maximum.
R mode uses zero count placeholders. Row bytes are error count,
two transitions per state then acceptance mask.

Independent checks verified 79872 rows for reachability, minimality,
loss and ordering. The topology count check subtracts smaller reachable
components from all labelled binary machines and divides by the
permutations of noninitial states. Minimal language counts are native
enumeration totals. Only five states had a resident reference.
No peak power or learned proposal comparison in this screen.
