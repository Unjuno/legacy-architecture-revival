# R259 · Explicit AVX2 for the first refresh

[Protocol](../../research/R259.md) · [paired measurements](runs.jsonl) ·
[summary](summary.json) · [downstream replay](checks.jsonl)

Only the algorithm constructing the ordered 256-candidate pool changes. The new kernel
uses 16 endpoint IDs per vector, compares each lane to five state IDs
and adds the signed weight only on matching lanes. The same relaxed
mask bound as [R258](../r258/README.md) discards uncompetitive graphs.
See R258 for the proof and edge cases. No generator or retraining is
needed to perform this search.

|Implementation vs concurrent R257|Baseline ms|Candidate ms|Speed ratio|
|---|---:|---:|---:|
|R258 conditional|34.061|95.888|0.355|
|R259 explicit|39.435|7.838|5.032|

Each row measures 60 disputed tasks × four passes, with paired order
reversal. The baseline varies across runs. Compare within rows.
Descriptive ratios by task block 24901/24902/24903 were 4.97/4.81/5.39
for R259. The two experimental arms ran separately, so this does not
quantify the independent effect of vectorization or pruning.

Reproduce with `bash scripts/replay_r259.sh /tmp/new-r259` from the
repository root. See meta.json for compiler, CPU and versions. Same
affinity policy, timing units, flags, data and analysis as R258.
The shared analysis checks 60 unique IDs, balanced ordering and every
non-timing field against archived R257. The replay includes independent
scalar ranking and a second compilation check. Memory, energy and
teacher comparisons remain unmeasured in this diagnostic.

**Local PASS** with 95% paired interval 4.706–5.409. All 240 ordered
pool pairs and 60 downstream replays matched. The separate accelerated
suffix averaged 33.4385 ms including four questions and final construction.
It excludes shared index setup and the first 48 answers. No paired
end-to-end ratio was measured. H1/H2/H3 NOT_RUN. R257's uncertain
quality effect is unchanged. Next compare the complete construction
paths including setup amortization against late refresh on fresh tasks.
