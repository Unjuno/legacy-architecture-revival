# R472 · When can an inferred priority be trusted?

[Protocol](../../research/R472.md) f372e37 · [Collection](meta.json)
0127c9b · [Census](census.jsonl) · [Noise](noise.jsonl.gz) ·
[Audit and summary](summary.json) 9b215a0

R471 direct recovery A asks six questions. V adds three targeted
checks and a tie probe. R adds four random distinct nonzero checks
modulo reversal. Entries below count **correct / wrong / held**
per attempted installation. Correctness requires matching all 81
sign patterns in the four-coordinate deployment domain. The fourth
field is ignored by representable targets.

|Regime|A|V|R|V census gate|
|---|---|---|---|---|
|Clean|48 / 0 / 0|48 / 0 / 0|48 / 0 / 0|Prerequisite met|
|One reversal slot|208 / 272 / 0|64 / 0 / 416|16 / 120 / 344|PASS|
|Hidden contrast present|0 / 192 / 0|0 / 0 / 192|0 / 64 / 128|PASS|
|Hidden contrast absent|0 / 192 / 0|0 / 192 / 0|0 / 192 / 0|FAIL|
|Independent 5% reversals|36752 / 12400 / 0|31497 / 563 / 17092|29973 / 4313 / 14866|Separate H06|

The single-slot census crosses 48 orders and ten positions. A ignores
the last four. Flipping a tie has no effect. Held means no descriptor
is installed. Detecting an omitted field does not recover it.

**H06 FAIL.** At equal ten-query cost, V improved correct adoption
by 3.10 pp [2.92,3.28], below the registered five points. It reduced
wrong installations by 7.63 pp [7.36,7.92]. Both denominators include
holds. Of 4313 wrong R decisions, V held 4263 and also missed 50.
V introduced 513 wrong installations on cases R held. V recovered
1524 correct policies from R holds. These are paired comparisons
with identical reversal positions. Intervals resample 32 independent
seed means, 20000 joint draws, central 97.5% each. All 48 targets
repeat in each seed with 32 trials per target.

## Why the boundary exists

Assume a strict signed order on three fields and reliable checks.
The lowest proposed field is probed alone in its proposed favorable
direction. This fixes its sign. In a conflict where the middle
field favors the proposal and the already verified lowest field
opposes it, a positive reply requires both the proposed middle sign
and priority over the lowest. Induct once more for the highest
field. Thus only one grammar member passes all three. The independent
test checks every proposed and actual order pair. With at most one
flip, either construction was correct or all checks are truthful.
This guarantees no wrong installation, with substantial abstention.

A fourth positive coordinate is inserted at each of four priorities.
The all-zero visible probe detects a nonzero hidden contrast at
any rank. If that coordinate stays zero throughout acquisition, all
answers equal the three-field policy for every possible visible
question. Even an adaptive questioner then sees identical transcripts.
At deployment, equal visible fields with a nonzero fourth difference
require different decisions. Additional visible questions alone
cannot resolve the ambiguity. This is conditional on inaccessible
variation and a three-field output grammar. A positive hidden
contrast was fixed during the detection experiment.

## Reproduction and scope

Run at repository root with Python 3.12.14 and R471 dependencies
(sklearn 1.8.0, NumPy 2.3.5).

```sh
python scripts/test_r471.py
python scripts/test_r472.py
OPENBLAS_NUM_THREADS=1 python scripts/r472.py /tmp/new472
python scripts/report_r472.py /tmp/new472
```

Both suites passed. Reanalysis of the two logs reproduced the
summary byte for byte. Census rows contain order index, hidden
rank, acquisition contrast, flip mask and trial. Noise rows contain
seed, order index, trial index, mask and trial. Low bit is the first
answer. Trial arms store checks, acceptance and incremental ns.
Summary letters C, W, H denote correct, wrong and held. Paired
keys concatenate V and R outcomes. Median local acquisition and
binding ns in the noise runs were A 13285, V 19894 and R 18650.5.
Shared recovery charged to each. Excludes mask and random check
sampling, synthetic target construction, deployment, logging and
audit. Batch one, Python integers, Xeon 8573C core 0, unmanaged
reported 2300 MHz, fixed arm order. No timing inference.

Use V for isolated reversals only where holding is affordable.
Next test correction against abstention with matched ten-query
budgets and a separate test for correlated label errors. All
data are synthetic. No language model, real semantic validation,
R75 material or teacher deployment claim.
