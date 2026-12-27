# R251 | The tasks that benefit from compilation are harder

**Conditional H06 UNCERTAIN** under [457ffcd](../../research/R251.md).
On 60 disputed R250 tasks the grouped teacher took 10.759 µs per 64
ASCII words and the compiled table 3.626 µs (2.967×). But the teacher
scored 94.183%, below the 95% point requirement. No quality-qualified
break-even. This leaves the R250 population H2 failure unchanged.

|Disputed only|Correct /61440|Accuracy|µs per 64|
|---|---:|---:|---:|
|Direct|55552|90.417%|3.544|
|Full vote with certified stopping|57866|94.183%|10.759|
|Compiled|57873|94.194%|3.626|

Compilation helped 22 tasks, hurt 20 and tied 18 versus voting. Mean
R250 conversion cost here was 6.901 ms. The other 708 teacher artifacts
are exactly the direct and compiled table plus a two-byte header. They
cannot justify a voting speedup. Selective conversion already happens
in R250, so this decomposition introduces no new system.

|Seed|Tasks|Teacher % [98.75%]|Compiled / teacher time [98.75%]|
|---|---:|---:|---:|
|24901|22|91.78 [85.63,95.91]|0.363 [0.236,0.540]|
|24902|21|95.08 [91.96,97.70]|0.360 [0.267,0.489]|
|24903|17|96.19 [93.13,98.71]|0.281 [0.198,0.417]|

## Exact diagnostic added after the sampled comparison

For each pair of deterministic five-state tables, start one integer count
at state pair (0,0). At each step add each count to both successors, once
per symbol. After 70 steps the total is 2^70 by doubling. The sum on pairs
with matching acceptance bits divided by 2^70 gives uniform accuracy
exactly for that length. exact.jsonl holds integer numerators. This does
not establish language equivalence or evaluate full votes exactly.

|Fixed tasks|Direct|Compiled|Best stored candidate with gold|
|---|---:|---:|---:|
|708 majority|98.020%|98.020%|98.020%|
|60 disputed|90.450%|94.127%|98.039%|
|All 768|97.428%|97.715%|98.021%|

The disputed student's deficit persists after removing word sampling
noise. The 3.912 pp gap to hindsight selection is attainable only with
extra information or better ranking. The oracle uses the stored tables
after majority collapse. It is diagnostic and has no deployable cost.
Next test whether extra discriminating observations can close the gap
against an equal-budget teacher, tracking how often voting disappears.

## Replay

Run `bash scripts/replay_r251.sh /tmp/new-r251`. Same synthetic structures,
1024 new words each on disputed tasks, four rotations of 16 calls per
batch. Single thread, uncontrolled clock, GCC -O3, byte states and int64
votes. See meta.json for host and identical keys. All native results
matched scalar full votes and tables. Task bootstrap uses 10000 draws
per block. The initial timing completed before the analysis script was
present. Analysis then ran on saved data. A full rerun (repeat/) gave
2.882× and UNCERTAIN with identical non-timing rows and exact numerators.
64 short exhaustive fixtures checked the integer recurrence. H1–3 NOT_RUN.
