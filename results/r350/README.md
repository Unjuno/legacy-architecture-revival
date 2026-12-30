# R350 · Reliability matters when choosing what to ask

[Protocol](../../research/R350.md) · [Host and fits](meta.json) ·
[Raw tasks](tasks.jsonl.gz) · [Analysis](summary.json)

Run `bash scripts/replay_r350.sh /tmp/new-r350` from repository root
with R349 archives and dependencies, Linux AVX2/POPCNT, GCC/G++,
Python, NumPy, SciPy and scikit-learn. Collection revision c2bb66a.
Fresh synthetic binary five-state graphs, seeds 35001–3. All paths
share the same 36 initial answers and one 1024-table bank. R348 H
flips replies independently with probability .01 through length six
and .09 above. The twelve subsequent questions are selected without
replacement, with noise coupled by position. All paths use the same
R348 count-calibrated final selector. Thus only question choice varies.

L maximizes weighted disagreement. S prefers shorter questions when
tied. C and M multiply disagreement by the squared attenuation of
the binary signal estimated by smoothed counts and MLP respectively.
The frozen calibrations include the R348 fixed-epoch MLP fits with
convergence warnings. The MLP is never called during acquisition or
deployment. A nine-entry integer lookup supplies question factors.

Method | Exact by seed | Total /1536 | Long word % | Short /12 | Charged ms
---|---|---:|---:|---:|---:
L | 436 / 447 / 442 | 1325 | 98.190 | 2.58 | 5.416
S | 451 / 454 / 451 | 1356 | 98.469 | 8.94 | 5.468
C | 473 / 475 / 476 | 1424 | 99.160 | 6.82 | 5.357
M | 474 / 476 / 477 | 1427 | 99.151 | 6.85 | 6.187

H06 PASS. C gained 118 and lost 19 versus L, +6.445 exact points
(99% interval +4.557 to +8.464). Against S, C gained 92 and lost
24, +4.427 points (+2.734 to +6.250). S asked more short questions
than C. A preference for short questions alone did not match C.

H10 UNCERTAIN. M gained eight and lost five versus C (+0.195
points, −0.391 to +0.846). Prefer counts in this channel. H09 local
PASS for the 10% overhead bound. Charged C/L was 0.989 (0.972–1.007).
The interval allows a small slowdown. No twofold claim.

One pinned Xeon core, unmanaged clock, batch one, random path order,
GCC -O3 AVX2, integer scoring, Python scalar execution. Raw ns.
Charge common prefix and retrieval to each arm, plus questions,
validation and 128 length-70 predictions. Setup, conversion and
archived calibration amortized per 512, with calibration data charged
once per method. Excludes imports, test scoring, compilation and
storage. No RSS, power or H1–3 claim. The learned noise schedule
matches the test channel by design. Check fresh tasks, uniform noise
and reversed reliability before generalizing.

All 1536 L traces matched R336. Independent full-bank replay verified
6144 question paths, winners and product comparisons and 786432 labels.
