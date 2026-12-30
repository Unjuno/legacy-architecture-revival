# R257 | Refreshing before acquisition changes the questions

**H06 UNCERTAIN** under [e67f551](../../research/R257.md). Early refresh
gained 0.599 pp over refreshing only after four more answers. Each block
had a positive estimate but none established the required 0.5 pp gain.
These are the same 60 disputed synthetic tasks as R251, with matched noise.

|When to refresh|Target among 256|Target among final 16|Exact /60|Uniform accuracy|Mean suffix ms|
|---|---:|---:|---:|---:|---:|
|After 52 answers|48|51|34|97.436%|20.844|
|After 48 and 52|57|51|36|98.035%|50.019|

Both policies ask four questions from 511 options using the same balance
rule. The pools shared 188.3 of 256 candidates on average. Forty question
traces and 14 final tables changed. Eleven tasks improved, three worsened
and 46 tied in exact uniform accuracy over length-70 inputs. Both policies
rescan all 3,705,306 candidates after the questions, so the target can
enter the final list even when absent at question time.

Early refresh recovered 24903065, one of nine targets newly available
for question selection. It also recovered 24902103, already present in
both question pools. No exact recovery was lost. Final coverage was
unchanged in aggregate, with one entry and one exit. This supports
testing the effect of changed observations independently of final coverage.

|Seed|Tasks|Early minus late pp [paired 95%]|
|---|---:|---:|
|24901|22|0.217 [−0.633,1.116]|
|24902|21|0.623 [0.008,1.784]|
|24903|17|1.062 [0.000001,2.568]|

## Cost and scope

Preparing the question pool took 30.247 ms early versus 1.109 ms late.
Questioning took 4.411 versus 4.608 ms. Final search and compilation took
15.361 versus 15.126 ms. These are single-run component means excluding
shared initial acquisition, setup, audits and deployment. Late starts with
the existing 1024. Early uses endpoint histograms and a bounded heap
over all valid masks. Keep late for cost-sensitive settings. Next test
a faster exact top-256 refresh by pruning topologies whose minimum loss
cannot match the current cutoff. Require identical traces and artifacts
before comparing timing. H1–3 NOT_RUN.

## Reproduce

Run `bash scripts/replay_r257.sh /tmp/new-r257`. CPU and versions in
meta.json, uncontrolled clock, one thread, g++ -O3 AVX2 and POPCNT.
The time arrays in summary.json list mean, minimum, median and maximum.
Each interval uses 10,000 paired task draws seeded by block. The hex
question pools use 12 bytes per candidate (loss, ten destinations, mask).
Scalar catalogue traversal confirmed the early 256 and both final top
16 lists. Independent integer sums and compilation checked 480 answers
and 120 selections. Late reproduced R255 traces and R256 outputs.
Reanalysis matched summary.json byte for byte. R256 also reproduced
all non-timing rows after the shared audit change.
