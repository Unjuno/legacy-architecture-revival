# R292 · Topology coverage limits conditional synthesis

**H10 FAIL at +5 pp, H06 UNCERTAIN.** Keep catalogue consensus for
this synthetic passive regime. With learned proposals, even a perfect
selector confined to the proposed transitions could recover at most
5/384 languages. The unrestricted reference recovered 160. This is a
finite pool bound, independent of selection time, specific to these
draws and these canonical minimal five-state targets.

|1024 proposals|Target present|Exact|Word accuracy %|Observed errors /15360|Mean local ms|
|---|---:|---:|---:|---:|---:|
|Empirical sampled ES|0|0|71.83|2664|8.57|
|Empirical joint EJ|2|2|75.47|1750|8.88|
|Learned sampled LS|1|1|73.43|1988|8.64|
|Learned joint LJ|5|1|76.50|1554|8.87|
|Catalogue consensus C (different search budget)|unmeasured|160|89.40|652|5.16|

No sampled prefix through 256 included the target even with joint
mask enumeration. At 1024, LJ missed the topology 379 times. In
post hoc checks on the other five, 29201060, 29202014 and 29203110
selected tables with two errors against three for gold. 29202114
lost a tie at two errors. 29201095 recovered gold. No change of
tie order alone can correct the three strict losses.

The 3.07 pp descriptive word gain from LS to LJ accompanied zero
exact changes, so H06 intervals degenerated. LJ versus EJ fixed one
and broke two. Each block had just one discordance. H10 upper limits
were 3.125, 0 and 0 pp under the registered resampling rule. Sparse
bootstrap coverage is fragile. Avoid claims about all learned search.
Next test joint transition proposals conditioned on observed prefix
compatibility, keeping the same mask solver and topology budget.

## Reproduction

Run `bash scripts/replay_r292.sh /tmp/new292` with the R291 environment
and [protocol](../../research/R292.md). The first invocation at c6e886d
failed on an unimported timer before task creation. Fixed in 9c9e38f.
Pinned Linux CPU, uncontrolled clock, one task per batch, single thread,
float32 MLP, float64 empirical prior, uint8 tables, signed int16 mask
costs (0–40). R181 weight and training artifacts are reused.
For each observation ending at a state, changing its decision from
reject to accept changes errors by +1 for a negative and −1 for a
positive. Sum these changes for accepting states starting from the
positive count. Independent direct counting verified 786432 rows and
4608 prefix decisions. Each pool is row-major hex, ten BFS transition
bytes then one sampled mask. Labels use the low five bits.

Local times include observations, proposal and endpoint computation,
prefix selections and table format checks. C uses native R225 search
and R212 consensus. Each sampler charges the shared stages in full.
Summary times list mean, minimum, median and maximum. Separate setup
ns in meta.json, fit and data costs in [R181](../r181/meta.json).
Local times exclude historical training, setup, audit, serving and
storage. No full-cost or backend-independent speed decision here.
Peak, energy, H1–3 and semantic data generation NOT_RUN.
