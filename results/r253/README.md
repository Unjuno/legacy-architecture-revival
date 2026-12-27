# R253 | Reranking after questioning improved coverage but lost a recovery

**H06 UNCERTAIN** under [4b7a1f0](../../research/R253.md). Keep the original
16 for the R252 active traces. Reranking 1024 before retaining 16 reduced
uniform length-70 accuracy by 0.192 pp. Four tasks improved, three worsened
and 53 tied. The larger set changed seven compiled tables. Every active
choice at 64 was identical to the corresponding 256 and 1024 choices.

|Fixed answers|Prefix|Target retained /60|Exact /60|Uniform accuracy|Mean update + compile ms|
|---|---:|---:|---:|---:|---:|
|Active|16|36|36|97.108%|1.620|
|Active|64|42|35|96.916%|2.108|
|Active|256|44|35|96.916%|2.203|
|Active|1024|44|35|96.916%|2.271|
|Uniform|16|36|12|93.759%|5.666|
|Uniform|64|37|12|93.783%|5.980|
|Uniform|256|38|12|93.783%|5.601|
|Uniform|1024|38|12|93.783%|5.830|

Of the 24 initially missing targets, 11 were absent from the original
1024, five were still outside the final 16 and eight entered but none
won. Four entrants tied for best observed loss and four had one extra
error. All original targets remained available, but task 24903135 lost
its exact recovery. The target and selected table both had five errors
on 52 answers. Uniform questioning gained one exact match and lost one.
These outcomes concern questions chosen before widening the pool.
Next test using the broader bank at question selection time, holding
the same four calls, noise and final 16-candidate budget fixed.

|Seed|Active 1024 minus 16 pp [paired 95%]|
|---|---:|
|24901|−0.298 [−0.893,0.000]|
|24902|+0.661 [0.000,1.531]|
|24903|−1.108 [−3.324,0.126]|

## Reproduce

Run `bash scripts/replay_r253.sh /tmp/new-r253`. Same R249 synthetic
tasks, R252 traces, 256 fixed probes and 11-byte output. Integer product
counts over all length-70 inputs. Paired task bootstrap within each
block, 10000 draws. See meta.json for versions and CPU. Single thread,
uncontrolled clocks, g++ -O3 AVX2 and POPCNT. Mean shared pool reconstruction
6.097 ms from saved observations, separate from the table. Update times
include scoring the four answers, ranking, packing and compiling, excluding
question generation, validation and deployment. One timing per cell per
collection. No H1–3 or timing decision.

Both 16 controls reproduced R252. The first independent checker stopped
on a string versus integer bit type error (check_attempt). After converting
bits to integers the alternate scan and scalar verifier checked all 480
rankings, banks and choices (repeat). All three collections matched
outside timings. Indices in runs.jsonl are zero-based in 48-answer order,
with choice indexing the final retained list.
