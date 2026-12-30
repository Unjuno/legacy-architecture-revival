# R385 · Delaying truncation misses the speed target

[Protocol and failed preflight](../../research/R385.md) · [Workers](meta.json)
· [Tasks](tasks.jsonl.gz) · [Audit](audit.json) · [Intervals](summary.json)

Run `bash scripts/replay_r385.sh /tmp/new-r385` with a full checkout.
Collection 5b1b82e. Linux Xeon Platinum 8573C CPU 0, 2300 MHz snapshot,
uncontrolled frequency, GCC 14.2 -O3 AVX2 POPCNT. One thread and one
task at a time, integer transitions and costs, double mass conversion.
Seeds 38501–3 each contribute 128 new minimal five-state targets after
excluding 88,589 transition graphs using the R381 history plus R381
itself. The full retrieval catalogue can still contain every target.

After 36 common observations, select six questions twice. H restricts
only the second round to the first 128 in original bank order. Its
weights use new evidence but membership ignores it. S restricts both.
All arms keep full retrieval and R383 B search bounds.

|First / second|Exact /384|Correct /49152|Gained / lost / unchanged vs B|Selection ms|Build ms|Total s|
|---|---:|---:|---:|---:|---:|---:|
|B 1024 / 1024|353|48693|0 / 0 / 384|402.7|1236.7|2.321|
|H 1024 / 128|344|48569|3 / 12 / 369|377.8|1204.0|2.281|
|S 128 / 128|340|48516|6 / 19 / 359|104.5|1230.8|2.040|

H matched B through observation 42 in every task, then diverged on
228 traces. H regained four net exact languages versus S at 241 ms
extra cost. S again lost 13 net recoveries versus B as in R384.
H retains first-round vote materialization. Its measured selection
saving was only 24.8 ms. Individual round times were not instrumented.

## H versus B, paired central 98.4% intervals

* Exact −2.34 pp [−4.17, −0.78], UNCERTAIN at −1 pp.
* Length-70 accuracy −0.25 pp [−0.635, +0.088], PASS at −1 pp.
* Native savings 1.71% [−4.07, +7.33], FAIL at 10%.

Three randomized repeats, 27 isolated workers. Sum task medians plus
median setup once per seed. Stage medians need not add. Includes
simulated responses, retrieval through 128 predictions and bound
checks. Excludes fixture creation, calibration (recorded separately),
transport, compilation and audit. See summary for replica totals,
worker peaks and task ranges. No power or real response delay data.

The shared scalar audit checks independent product equivalence,
noisy labels, long words, bank minima and repeat consistency.
It checks disjointness against R381 directly. Earlier exclusions
rely on the generator. It does not independently prove search
optimality. Keep B for exact recovery. Next isolate the effect of
reranking by updated loss before truncation. No teacher comparison.
