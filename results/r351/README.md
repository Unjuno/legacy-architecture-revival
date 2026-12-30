# R351 · A stale reliability table reverses the benefit

[Protocol](../../research/R351.md) · [Metadata](meta.json) ·
[Paired traces](tasks.jsonl.gz) · [Analysis](summary.json) ·
[Original experiment](../r350/README.md)

Run `bash scripts/replay_r351.sh /tmp/new-r351` with R350 archives
and prerequisites, GCC/G++, AVX2/POPCNT Linux, Python, NumPy, SciPy,
scikit-learn. Collection revision e2fdc02. Seeds 35101–3, 256 new
graphs per seed. All three channels use the same 768 synthetic tasks
and uniforms by answer position. Each channel uses one frozen bank
per task, 36 shared initial replies and 12 adaptive questions. The
final selector always uses current smoothed count weights. Only
the question factors change.

L uses disagreement alone. C estimates flip rates anew from 512
simulated calibration outcomes per length and channel, seeds 35111–3.
P retains R348 H question factors. In H the short (length ≤6) and
long (7–8) flip rates are 1% and 9%. V swaps them. U uses 5% for both.
Compare policies within each row.

Channel | Exact L / C / P | C−L points (99% interval) | Charged ms L / C / P
---|---|---|---:
H | 673 / 718 / 710 | +5.86 [3.52, 8.33] | 7.88 / 7.52 / 7.66
V | 713 / 730 / 680 | +2.21 [0.91, 3.65] | 7.39 / 7.39 / 7.51
U | 686 / 686 / 681 | 0.00 [−1.43, 1.43] | 7.44 / 7.65 / 7.62

**H06 PASS on both structured channels.** Against L, C gained
50 and lost five in H. It gained 17 and lost zero in V.
The R350 effect replicated on fresh H graphs and calibrations.
In V, updating question factors gave 51 gains and one loss versus
P (+6.51 points, 4.30 to 8.98). L itself beat P by 4.30 points
(2.34 to 6.51). Both reversal checks PASS. P asked 6.56 short
questions on average in V, C only 1.73. These effects occurred even
with an updated final selector. Under U ten gains and ten losses
leave the one-point noninferiority check UNCERTAIN.

Use a small current count table where response reliability actually
depends on length. With unknown or shifting reliability, L avoids
a demonstrated stale-table failure. The experiment supplies fresh
calibration examples and does not solve shift detection. Next test
whether a held-out calibration check can disable unhelpful weights
without knowing the channel, across smaller calibration budgets.

One pinned Xeon core, unmanaged clock, batch one, path and channel
order randomized. GCC -O3 AVX2 integer scores, Python scalar execution.
Raw ns include one initial retrieval charged per path, acquisition,
validation and 128 length-70 predictions. Setup, calibration and
conversion amortized per 256 tasks, P also pays historical counts.
Imports, compilation, test scoring, fixtures and storage excluded.
Times are descriptive, with no speed, power, RSS, teacher transfer
or historical claim. One 11-byte DFA serves each task.

Full-bank replay verified nine calibrations, 6912 paths and products
and 884736 labels. The shared checker also passed R350 again.
