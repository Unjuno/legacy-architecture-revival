# R439 · Faster generation, more expensive schedules

[Protocol](../../research/R439.md) 7326028 · Collection b5ad4c9
· Analysis 26ab727 · [Host](meta.json) · [Timings](runs.jsonl)
· [Results](summary.json) · [Repeat](repeat_summary.json)

**H09 local UNCERTAIN for both T and B.** The direct CART generator
won CPU time in every broad block, including its historical creation
charge. Once expected excess work was priced, only one of three
blocks cleared the 5% savings margin against the cheaper classical
control (L). The repeat gave the same decisions. Use L when limiting
large individual errors matters. A remains the exact option.

## Broad sessions of 20000 requests each

All methods receive real-valued early and late percentages, round
price index and the same execution tapes. A computes exact schedules.
L lazily caches R435 half-step representatives. T emits 158 bytes
from the R419 tree in one traversal. B substitutes exact DP when
early probability is at most 3%. A fixed executor runs each output
once without further model calls.

|Arm|Creation ms|Session ms|CPU incl. creation ms|Above 1% out of 60000|
|---|---:|---:|---:|---:|
|A|0|303.30–342.88|303.30–342.88|0|
|L|0|141.53–153.27|141.53–153.27|0|
|T|78.39–93.88|11.87–13.21|91.60–105.92|1001|
|B|78.39–93.88|30.35–34.25|108.75–128.12|738|

Ranges are across paired fit and workload blocks. Zero creation
means all computation occurred in session. Mean relative expected
operating excess was 0.0057–0.0060% L, 0.1122–0.1155% T and
0.0940–0.0973% B. All passed the mean gate. Large individual
errors remained under learned generation.

|Seed|L avoidable ms|T ms|B ms|T saving vs L|B saving vs L|
|---|---:|---:|---:|---:|---:|
|43901|145.00|146.52|147.15|−1.05%|−1.48%|
|43902|154.81|161.19|160.33|−4.12%|−3.56%|
|43903|156.92|142.72|140.97|9.05%|10.17%|

Avoidable cost includes CPU plus 80 µs per expected excess probe
equivalent. Restoring common work gives roughly 37 seconds per
broad block with less than 16 ms separating T or B from L. This
is a serial model. No external service time was measured.

## Concentration and reuse

In each stress session L solved just 210 distinct schedules for
5000 requests. T and B had identical outputs because the stress
draws never triggered B's fallback. L cost 27.66–30.70 ms avoidable
versus 149.67–172.63 ms for T or B.

[Post hoc reuse](reuse.json) divides training by the number of
sessions, holding all other measured stages fixed. At two sessions
T would save 26.20–34.03% vs L on broad inputs. Even free training
did not make T competitive on stress inputs. This assumes L loses
its cache each session. Next test both mechanisms with persistent
state and independent repeat traffic before recommending reuse.

## Reproduction

Run `bash scripts/replay_r439.sh /tmp/new-r439` then
`python scripts/r439_reuse.py /tmp/new-r439/summary.json`. R434
dependencies and sampling laws, PCG64 seeds 43901–3 and fits
41911–3. Tapes sampled independently after both input matrices.
Each standalone session pays R419 labeling, fitting and packing
where used. Session includes warm text loading, initialization,
generation, validation, in-memory execution and state release.
Single Xeon 8573C core 0, uncontrolled 2300 MHz snapshot, GCC 14.2
-O3 -mavx2, double DP, scalar requests. Five shuffled passes,
median inclusive session time. Historical training and current
sessions were measured separately. Shared buffers and inputs,
auditing, process startup, peak RAM and energy excluded.

Raw fields are seed, request count, pass, arm, setup ns, inclusive
session ns and DP solves. NPZ stores grid, packed tape, original
and projected Bellman optima, schedules and traces (observations,
rounds, decision). Each collection checked 1500000 outputs and
traces for repeatability. Independent tree traversal, fallback
masks, projected key counts, original and projected optimality
and prefix-sum execution checks passed. The repeat arrays matched.
Three paired synthetic blocks, descriptive ranges only. No H1/H2/H3
decision or general teacher speed claim.
