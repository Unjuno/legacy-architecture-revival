# R578–580 · Sharing scan prefixes and compressing duel states

[Previous task](../r575/README.md), [matched reuse](../../research/R578.md),
[compression](../../research/R579.md), [confirmation](../../research/R580.md).
Eight two-field chains, eight words, 90 distinct orders per group.
No order enumeration or neural calls. Each new stream supplies
16 groups. Sixteen streams per experiment exclude previously
used groups under chain renaming. Independent R577 replay passed
for 69,120 transcripts.

## R578 · UNCERTAIN

Use R574's tree engine for both methods. Scan stores the current
live mask, chain heads, scan position and current best. When
resuming a comparison, transitive closure already includes its
answer. The next step reads the updated relation. This preserved
every plain scan question. The duel only retains unresolved
rivals and the relation. All policies ask again for every new
order, even on reused paths.

|Method|Typical ms|Raw mean ms|Calls per decision|Mean retained tree bytes|
|---|---:|---:|---:|---:|
|Scan with closure only|2.410|2.583|14.281|0|
|Scan with prefix tree|2.723|3.417|14.281|355713|
|Duel with prefix tree|2.445|2.822|11.180|151738|

The 5% margin against prefix scan was 0.142 ms [−0.052, 0.337].
Duel saved 3.101 questions [2.798, 3.403]. The simpler scan
was faster at the typical point estimate. Average expanded
nodes were 605 for scan and 357 for duel after 90 decisions.

## R579 · PASS on retained bytes and timing

[Results](../r579/report.json). On first visiting a node, ask
the question and follow its actual answer. Save the survivors
and the closure from before that answer for the other edge.
Pack each of the 16 predecessor sets into a little-endian
unsigned 16-bit slot. Apply the opposite relation when that
edge is first used. The unvisited side never needs an update
if the group is discarded first. This codec is width specific.

Original and packed duel emitted identical transcripts and
node counts. Mean retained tree size fell from 150,181 to
73,677 bytes (50.9%). Typical time fell from 2.552 to 2.171 ms.
The 40% memory margin was 16,432 bytes [15,431, 17,432] and
the 5% slowdown allowance left 0.508 ms [0.448, 0.569].
The closure-only scan took 2.513 ms. This secondary observation
motivated R580.

The initial audit stopped because shared process VmHWM for seed
57904 fell from 84,732 to 84,512 KiB. Cause unknown. All four
files record the same invalid observation. The prior fork-worker
check assumed a monotone per-arm high water mark. The updated
audit flags the invalid shared diagnostic and continues checking
decisions. No process memory inference is valid. The preregistered
retained-byte measure was independently replayed by iterative
object traversal and matched exactly. It excludes static inputs,
code, interpreter, stack and temporary allocations. Zero cache
bytes for plain scan means no persistent prefix tree.

## R580 · PASS against closure-only scan

[Independent results](../r580/report.json). Typical time was
2.084 ms for packed duel versus 2.412 ms for closure-only scan
and 2.661 ms for prefix scan. Raw means were 2.252, 2.549 and
3.073 ms respectively. Against closure-only scan, the 5% margin
was 0.208 ms [0.108, 0.308] and saved questions were 2.879
[2.603, 3.155] per decision (11.127 vs 14.006). This supports
packed duel at 90 uses when a mean of 72,347 retained tree bytes
is acceptable. Closure-only scan avoids that persistent storage.
The maximum packed timing was 45.83 ms, so no tail-latency claim
follows. Test varying reuse on fresh groups before extending the
recommendation to short sessions. No teacher comparison or real
semantic task is implied.

## Reproduction

Run from the repository root with fresh directories. Python
3.12.14, NumPy 2.3.5 and SciPy 1.17.0. Linux, pinned CPU,
batch one group, integer masks and simulated truthful answers.
Five randomly interleaved cold builds, each serving 90 decisions.
Typical time averages per-group medians. All intervals are
paired t intervals over 16 seed means at 97.5% per endpoint.
The 8-seed-method JSON files store ns samples, replies, node
counts at 1, 10 and 90 uses and retained bytes. Each reply
encodes twice the row-major comparison index plus the answer
bit. Summary ns arrays give minimum, median and maximum.
Hardware and revision in each meta.json. R578–580 use a shared
process so before/peak fields are repeated across methods.
The retained measure counts unique objects from the root via
sys.getsizeof, skipping None and integers −5 through 256,
in a separate replay. No energy measurements.

Independent truth and transitive proof checks covered 69,120,
92,160 and 69,120 saved traces respectively. The five repetitions
were checked at collection. The R579 audit prints the invalid
shared VmHWM diagnostic when replaying the archive.

```sh
export OPENBLAS_NUM_THREADS=1
for n in 578 579 580; do
  python scripts/r$n.py /tmp/new$n
  python scripts/r$n.py /tmp/new$n check
done
python scripts/check_r578_bytes.py /tmp/new578 /tmp/new579 /tmp/new580
```
