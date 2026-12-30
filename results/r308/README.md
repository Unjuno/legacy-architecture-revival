# R308 · Identical observations still leave a large decoder gap

[Protocol](../../research/R308.md) · [Raw](tasks.jsonl) · [Analysis](summary.json)
· [Environment](meta.json)

Run `bash scripts/replay_r308.sh /tmp/fresh-r308` with results/r181,
r300 and r307 present. Reused synthetic blocks 30001–3 with R181
fits 18101–3 respectively, 128 tasks each. One pinned CPU, batch
one, clock unmanaged, float32 MLP and integer execution. No latency
comparison. This conditional replay uses archived acquisition and
banks. See R307 for costs. Both sources include the shared initial
40 observations plus eight noisy answers. Summary IDs concatenate
source P (adaptive) or D (random) and decoder below.

|Decoder|Adaptive word %|Equivalent /384|Random word %|Equivalent /384|
|---|---:|---:|---:|---:|
|D greedy slots|64.36|0|64.36|0|
|S minimum loss on R300 bank|97.73|318|93.38|207|
|F refit accepting states on D|71.32|0|71.27|0|
|M gold mask on D edges|61.43|0|61.31|0|
|T gold edges with D mask|80.88|119|81.88|115|
|U gold edges with majority labels|99.97|379|99.89|373|

**H08 local FAIL.** On identical adaptive inputs D trailed S by
33.37 points. All three paired 99% upper bounds were below -29
points. S also led under random acquisition. **H06 local FAIL.**
Adaptive queries improved D on 157 tasks, tied 62 and hurt 165,
cancelling exactly in the aggregate. Block upper bounds were
2.04, 2.66 and 3.17 points, below the registered five. S gained
4.35 points descriptively (136 better, 229 tied, 19 worse).

M, T and U require privileged information. BFS state indices do
not guarantee corresponding semantic roles across wrong graphs.
A perfect mask can therefore hurt. Even allowing arbitrary masks,
D's transitions cannot recover these exact languages: the targets
are minimal reachable five-state machines, so an equivalent
five-state machine must be isomorphic, with matching canonical BFS
order under the fixed alphabet. M would then have succeeded.
U shows that most masks can be recovered given the right transitions.
These findings constrain this greedy decoder on these tasks only.
Training used 40 examples, deployment 48. Adaptive questions were
chosen by S. Neither architecture-wide impossibility nor historical
causes follow. H1–3 NOT_RUN.

Independent checks replayed 4608 product comparisons and 589824
word outputs, both R307 diagonal selections and the mask fits.
Next measure the minimum number of transition edits needed and
whether observation loss ranks productive edits above distractors
before spending more compute on search.
