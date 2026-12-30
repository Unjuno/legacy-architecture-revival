# R297 · Reopening one loss tier raises the ceiling

**H06, H02 and H10 UNCERTAIN** at +5 pp in every block. On L,
replaying the same answers with more candidates recovered six extra
languages. Adapting minimum-only splits gained one more on net.
Giving the second tier a vote in question choice then fixed 29 and
broke one. This last gain exceeded five points in each block as a
point estimate, but none of the 99% lower bounds reached five.

|Pool and policy|Exact at 1/4/8 new answers|Word % at 8|Mean query ms at 8|
|---|---|---:|---:|
|E minima D|163/184/191|91.27|1.62|
|E fixed F|163/188/197|92.07|0.92|
|E adaptive M|163/188/198|92.26|2.26|
|E weighted W|162/200/221|93.43|2.42|
|L minima D|173/199/204|91.94|1.40|
|L fixed F|173/203/210|92.71|0.98|
|L adaptive M|173/203/211|92.93|2.30|
|L weighted W|170/216/239|94.34|2.18|

W lost ground after one question. At eight, L versus E under W
changed exact recovery by +7.03, +8.59 and −1.56 pp. The learned
prior is upstream only. Keep the classical weighting rule as a
candidate for independent comparison with the existing full catalogue
at exactly 48 answers. The [R282 result](../r282_retry/README.md)
used 48–56 answers and different tasks. This replay does not establish
a competitive advantage against that method.

## Remaining room

The expanded E and L pools contained respectively 229 and 250 exact
targets, up from 198 and 213. L W missed 11 available targets and
134 were absent. With privileged test labels the best single table
per task could attain 95.28% E and 96.08% L versus the earlier
92.34% and 93.02%. The 95% word threshold is now possible on these
finite pools. Neither practical selector reached it. The diagnostic
uses all test labels after decisions and is excluded from inference.

## Reproduction and boundaries

Run `bash scripts/replay_r297.sh /tmp/new297` in the R295 environment.
[Registration](../../research/R297.md), meta.json and the replay
script identify seeds, revision, versions and host. Single pinned CPU,
uncontrolled clock, batch one, uint8 votes and native integer margins.
Each pool stores 11-byte rows in hex, first n minima followed by rows
one error worse. Steps use zero-based indices. The audit independently
rebuilt 768 pools, all 24576 choices and 9216 prediction vectors.
D matched R296 throughout. Oracle rows list pool size, exact membership
and best correct count out of 128. Summary time arrays give mean,
minimum, median and maximum ms. Raw phase times are ns.

Query times include vote preparation, asking, synthetic answers and
updates. F reuses D's question decisions and excludes their cost.
D also prepares singleton predictions here. Expanded extraction from
R294 averaged 6.94 ms E and 6.85 ms L, separate from query cost.
Original beam creation, training, deployment and logging are excluded.
No full cost, peak, energy, semantic, H1–3 or fresh confirmation test.
