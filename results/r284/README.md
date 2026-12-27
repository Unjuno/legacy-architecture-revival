# R284 · A narrow candidate at 43 answers

**Joint diagnostic UNCERTAIN. No H2 PASS.** Only 43 answers cleared
both teacher accuracy and actual speed at pooled point estimates.
The faster teacher averaged 5.482 µs per batch versus 2.703 µs compiled.
The 2.029× aggregate conceals runs of 1.868× and 2.206×. The teacher's
95.396% accuracy interval [94.468%, 96.283%] crosses 95%. Its vote
share interval [55.85%, 72.45%] clears 50%. At 44 answers teacher
quality clears the floor but vote share remains uncertain. H1/H3 NOT_RUN.

|Answers|Voting /768|Teacher %|Compiled %|Vote time %|Speedup|Diagnostic|H2|
|---:|---:|---:|---:|---:|---:|---|---|
|40|477|91.545|91.014|85.16|2.821×|FAIL|FAIL|
|41|348|93.191|93.044|78.93|2.481×|FAIL|FAIL|
|42|276|94.281|94.218|68.09|2.171×|UNCERTAIN|UNCERTAIN|
|43|248|95.396|95.117|64.60|2.029×|UNCERTAIN|UNCERTAIN|
|44|199|96.206|95.943|54.68|1.670×|UNCERTAIN|UNCERTAIN|
|45|162|96.849|96.810|50.48|1.777×|UNCERTAIN|UNCERTAIN|
|46|140|97.430|97.310|43.64|1.408×|UNCERTAIN|UNCERTAIN|
|47|138|97.805|97.823|40.80|1.563×|UNCERTAIN|UNCERTAIN|
|48|94|98.348|98.429|32.36|1.403×|FAIL|UNCERTAIN|

## What would justify switching?

At 43, compilation lost 0.279 pp versus voting and gained 0.484 pp
over first minimum. It recovered 480 exact targets versus 488 direct.
The 11-byte table used 640 KiB median process peak per block versus
668–672 KiB and 110.2 mean bytes for voting. Transfer, payload and
peak cleared all blocks. Each speed interval crossed 2×, and only one
block established a teacher advantage over direct. See the
[43-answer analysis](43/summary.json).

Replay at 43 averaged 5.682 ms for the prefix, 0.238 ms packing and
1.728 ms compilation. At the measured mean serving difference, the
compilation stage alone would take about 622 batches to amortize
against the packed teacher. This projection assumes identical shared
costs and stable reuse. Direct and compiled use identical serving code.
Do not infer a durable advantage over direct from their timing gap.

Retain first minimum as default. Freeze 43 for independent replication
on new topologies with fresh timed repetitions and standalone acquisition
costs. The earlier R233 sweep did not clear the same point thresholds.
A favorable choice after nine comparisons needs independent evidence.

All 6912 prefix shortlists and common evaluation labels passed replay
by vectorized word expansion and scalar simulation. This shares the
initial scanner. Native validation passed 5616 vote cases and 26
rejections. R283 and the R284 joint summary reproduced byte for byte.

## How to interpret the two tests

For each block and bootstrap draw choose the scalar or eight-lane
teacher with lower total time. Let T be summed teacher time and V
the portion spent on noncollapsed tasks, both in seconds. If common
calls keep their cost, the student needs at least T − V seconds.
Reaching T/2 requires V/T ≥ 0.5. Equality would leave no time for
the remaining student calls. This is a necessary condition under a
shared-cost assumption. A different executor could change common cost.

The diagnostic uses 10000 paired task draws within blocks (seed 284).
The two-sided intervals cover 99.7222% individually, with Bonferroni
adjustment for nine budgets and two metrics. These are approximate
percentile intervals conditional on one host session. The separate
exploratory H2 gates use R283's per-block intervals and require actual
speed, quality, gain, transfer, payload and peak checks. Repeated
budget tests do not constitute independent confirmation.

## Reproduce

Run `bash scripts/replay_r284.sh /tmp/new-r284` from the repository
root with assertions enabled. [Protocol 9555040](../../research/R284.md)
· [joint results](joint.json) · [host](meta.json). Runner a648dfd.
Each numbered folder contains the packed models and losses in
inputs.jsonl, both raw timing runs, peak logs and summary.json.

R282 retry tasks, three blocks of 256. The first 40 noisy answers
produce a frozen shortlist of 1024. Stable sort by cumulative errors
after each additional recorded response, retaining 16 and applying
the R250 loss window, 19:1 weights and strict majority shortcut.
Probe and evaluation seeds use different offsets from the same task
key. Each budget sees identical evaluation words. Later questions
are hidden from earlier rankings. There is no final catalogue refresh,
so 48 is not the R283 adaptive endpoint.

Prefix timing includes initial scan and incremental loss updates on
archived observations. Conversion includes packing and compilation.
These are replay costs. They exclude asking questions, simulated
responses, shared setup, source compilation and independent checks.
No learning, external model or energy measurement. One pinned CPU,
uncontrolled clock, GCC -O3 integer execution. Two process orders,
ascending then descending budgets, four rotations of 16 hot calls per
arm per task. Calls read 64 ASCII words of length 70 and produce 64
labels. Six isolated VmHWM measurements per arm per block and budget.
