# R287 · A common teacher removes the apparent twofold advantage

**Timing diagnostic UNCERTAIN.** Against the fastest teacher across
both question policies, the likelihood-weighted X student reached
1.740× (runs 1.745× and 1.732×). The equal-weight B student reached
1.768×. B grouped voting was fastest in every block. Two blocks
straddled the 0.5 student/teacher time limit for X and one excluded
it. The duplicate control cleared the registered point-ratio check
but its intervals are wide. Do not rank these students by the small
difference in elapsed time.

|Block|X / fastest teacher [98.75%]|Duplicate / X|Median peak X / fastest KiB|
|---|---|---:|---:|
|38701|0.555 [0.475,0.651]|1.034|658 / 736|
|38702|0.571 [0.489,0.686]|0.990|658 / 736|
|38703|0.603 [0.525,0.699]|0.928|660 / 728|

|Code|Route|Mean µs / 64 words|
|---|---|---:|
|G|B scalar teacher|9.610|
|J|B grouped teacher|6.059|
|g|X scalar teacher|10.379|
|j|X grouped teacher|6.486|
|c|B compiled|3.427|
|w|X compiled|3.483|
|z|X identical repeat|3.432|

Even against its own grouped teacher, X reached only 1.862× here.
R286 reported 2.054× in separate deployments. Interleaving, session
noise and reference choice differ. The observed change cannot be
attributed to any one factor. The two students share the same
single238 kernel and 11-byte format. Prefer B pending stronger evidence
for changing acquisition. R286 H2 remains UNCERTAIN. H1/H3 NOT_RUN.

The duplicate interval includes equality in every block. Next measure
the time contribution of Python dispatch versus the native classifier
by moving only the repetition loop into C, retaining both execution
paths, identical requests, all label checks and the duplicate control.
This can test whether common call overhead materially compresses
ratios. A native-only result would apply to that deployment boundary.

## Reproduction

Run `bash scripts/replay_r287.sh /tmp/new-r287` with assertions enabled.
[Protocol 3005cad](../../research/R287.md) · [inputs](inputs.jsonl) ·
[host](meta.json) · [summary](summary.json) · [run 0](run0.jsonl) ·
[run 1](run1.jsonl). Runner fb0fe03. No refit or new quality data.
See [R286](../r286/README.md) for acquisition, compilation and accuracy.
The common teacher is a speed comparator. X did not learn from B.

Three fixed blocks of 768 tasks. One pinned CPU, uncontrolled clock,
GCC -O3 integer kernels. Two processes, seven cyclic positions per
task and 16 calls per position, ASCII inputs through 64 labels on
length-70 words. Each sample is elapsed ns for 16 calls including
Python dispatch. Six fresh VmHWM readings per arm and block with 768
resident models. Energy unmeasured. Paired task bootstrap, 10000 draws
seeded by block, selecting the fastest teacher again per draw. Single
host and repeated hot requests constrain interpretation.

All 5616 native vote and 26 rejection tests passed. Independent scalar
simulation checked both banks, compiled tables and evaluation labels
for all 2304 tasks. The summary reproduced byte for byte.
