# R466 · Reorder independent probes before learning batch widths

[Registration](../../research/R466.md) 7b69a11 · [Collection](meta.json)
c1c4a22 · [Runs](runs.jsonl) · [Audit and intervals](summary.json)
8c85608 · [Exploratory reuse](reuse.json)

**H06 PASS locally, H09 FAIL for one lifetime in both populations.**
Allow any of the 80 positions to be read at the same price. The
goal remains detecting at least two ones exactly. Higher probability
first cuts mean modeled total by 31.0% and 55.5% respectively.
The latter 2.25× compares two classical orders under a new access
contract. It cannot establish H2 against a strong teacher.

|Policy|Uniform host ms|Uniform total ms|Rare early host ms|Rare early total ms|
|---|---:|---:|---:|---:|
|O original, enumerate|18.94|3937.77|23.68|11665.06|
|S higher first, enumerate|18.50|2718.39|19.70|5193.21|
|F higher first, width 4|3.33|2857.53|5.33|5872.95|
|D direct width|33.08|2739.06|34.10|5231.94|
|H tree top four, rescore|46.63|2747.57|47.92|5225.74|
|R random four, rescore|17.07|2782.56|19.24|5277.83|

Per 4096 requests, mean of 24 seed medians. Add 0.04 ms per
observed probe equivalent, no physical external delay. D and H
include enumeration labels and fitting once each. F minimizes
host time. H beats R on mean modeled total but loses to S. D stays
within 1% of S total yet fails the 2× host gate. Adjusted intervals
for the signed margins in ms (positive favors intervention) follow.

|Contrast|Uniform|Rare early|
|---|---|---|
|0.9 O − S total|802.71 to 848.89|5265.92 to 5340.88|
|1.01 S − D total|3.87 to 9.16|6.58 to 19.59|
|S − 2 D host|−50.27 to −45.36|−51.20 to −46.32|

**Exploratory reuse.** Charge mean median fit 28.04 ms once and
repeat median service plus work without caching descriptors. This
separates medians unlike the registered paired sums. Uniform D saves
7.80 ms per block before fit and first gains in mean at four blocks.
At 16 blocks it saves 96.76 ms [68.53,125.52]. Rare early D loses
197.15 ms [120.00,276.18]. H never recovers on either mean.
Pointwise 95% paired bootstrap on repeated identical workloads.
No new trials. A next test should freeze fits and use fresh blocks
with varying proportions of low early rates and cached classical
comparators. Select S for single use here.

## Mechanism and conditional limit

The synthetic task supplies independent Bernoulli rates for positions
1–64 and 65–80. Sorting may rotate the last 16 to the front. All
policies see both rates and a round charge w in [0.1,3] equivalents.
A descriptor d is an integer 1–16. Read d unseen positions each
round, truncating at 80. Stop after two positives or 79 negatives.
Only d is generated. The acquisition loop is fixed and calls no model.
CART predicts widths once per input batch. It has no access to tapes.
This tests restricted structural prediction, with a runtime model
at descriptor construction. No general system generator was tested.

At prefix length j (integer 0–79), survival probability L(j) is
the probability of fewer than two positives through j, excluding
zero positives at j=79. Expected equivalents sum
L(j) × (min(d,80−j) + w) over multiples of d below 80.
Enumeration optimizes only constant widths. The audit uses a
separate zero/one probability recurrence and recomputes actual
read counts by rounding the first decisive prefix up to a batch
boundary. All 196608 answers per arm matched full tape truth.

For j through 78 a negative certificate is impossible. Among any
adaptive choices of j distinct probes the probability of at least
two successes is maximized by the j highest rates. Induct on the
remaining budget for any remaining success threshold. Conditional
on the first result, both optimal continuations can take the same
highest remaining rates by induction and independence. Replacing
a lower member of this fixed set with a higher one cannot decrease
success probability. Extend early stops with unused probes to apply
the argument. Thus every exact strategy pays in expectation at least
w plus the sum of sorted L(j) from 0 through 78 per request.
This grants one round and ignores any final read after 79.
The maximum S expected work divided by this floor across fits is
1.308 uniform and 1.217 rare early (rounded). Doubling expected
acquisition speed over S is excluded on these inputs. This bound
does not cover correlated probes, group tests, errors or wall time.

## Replay

From repo root on Linux with versions in meta.json, pinned core 0,
unmanaged clock, CPU NumPy float64 and sklearn CART (float32
prediction features). Three randomized timed passes per seed.
Runs store ns including outcome checks, work and expectation in
equivalents. Each NPZ stores all descriptors by arm in request order.
Inputs regenerate from registration seeds. Peak RAM and energy
unmeasured. The same 24 fits serve both distributions.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python scripts/r466.py /tmp/new466
python scripts/report_r466.py /tmp/new466
python scripts/reuse_r466.py /tmp/new466
```
