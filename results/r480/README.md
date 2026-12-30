# R480 · Redesign all nine strict questions

[Registration](../../research/R480.md) 9accc50 · [Terminal scores](leaves.gz)
b9024f3 · [Policy generation](meta.json) b4a270d · [Audit](summary.json)
4fc6e16 · [Selected tree](p1.json)

**Impossibility hypothesis FAIL.** The price-one tree achieves
63.025% correct per attempt and 0.972% wrong among installations
at independent 5% reversals. This meets both margins and refutes
extension of [R479](../r479/README.md) beyond its fixed six-question
prefix. The same tree misses the error cap at adjacent reversals.
See [R481](../r481/README.md) for a separate ordering intervention.

|Price|Correct % independent|Conditional error % independent|Correct % adjacent|Conditional error % adjacent|
|---|---:|---:|---:|---:|
|1|63.025|0.972|75|1.907|
|2|52.521|0.814|62.5|2.755|
|3, 4|42.017|0.661|50|3.226|
|6, 8, 12, 16|42.017|0.661|50|3.128|

## What the optimization bounds

Targets are the 48 equally likely signed priorities from R471.
There are 13 strict comparisons up to sign. Nine responses give
one transcript. The tenth question is a visible tie guard whose
response is unchanged by reversal. If C and E are correct and wrong
mass per attempt, 1% conditional error requires 99E ≤ C. Thus for
any nonnegative price λ the maximum of C + λ(C − 99E) bounds
feasible C from above. At λ = 1 the upper bound is 64.80734%.
This leaves a gap to the achieved 63.025%. Randomized policies
cannot exceed the bound since their expected priced payoff is
a mixture of deterministic payoffs. No optimality claim for C.

Orient each query so its observed response is positive. A transcript
is a multiset of nine signed triples selected from 26. At a leaf a
target with m agreements has integer weight 19^m with common
denominator 48 × 20^9. The product is invariant to ordering under
independent uniform flips. Install the largest-weight target if its
priced payoff is positive, else hold. A parent chooses the comparison
maximizing the sum of the two child scores. The weights already
include path probability. Omitting zero subtrees is exact because
holding is free. All higher prices have positive support contained
in price one's support. The full C++ pass visited 52,451,256
multisets. Only 53,136 had positive price-one value.

Independent checks recomputed every retained mass, then used the
R478 symmetry reduction to count 1107 eligible histories per target.
Two mismatches cannot qualify since even seven matched probes have
minimum error above the price-one cutoff of 2/101. Removing a
mismatch cannot worsen precision. For one mismatch, extend the
eligible eight-match multisets by each possible contradicting query.
The initial checker used the wrong order when negating ternary
patterns. Reversing the indices aligned them with R478's enumeration.
No optimizer or outcome changed. A dense two-target three-probe
control agreed with sparse recursion. All eight exported trees
reproduced the exact objective through the independent interpreter.

## Reproduction

From the repository root, create an empty directory and run

```sh
mkdir /tmp/new480
g++ -std=c++17 -O3 -Wall -Wextra -Werror scripts/r480.cpp -o /tmp/enum480
/tmp/enum480 > /tmp/rows480 2> /tmp/new480/count.txt
gzip -nc /tmp/rows480 > /tmp/new480/leaves.gz
taskset -c 0 python -S scripts/r480.py /tmp/new480
python scripts/check_r480.py /tmp/new480
python -S scripts/report_r480.py /tmp/new480
```

Checker uses archived R478 spectra and NumPy 2.3.5. CPython
3.12.14, GCC 14.2.0, Xeon Platinum 8573C, reported 2300 MHz
unmanaged. Single-thread integer code. Only the Python optimizer
was pinned. One offline run per price, price-one recursion and
tree emission 3.264 s excluding support enumeration, input and
file writes. No speed, energy, memory or neural H2 inference.

Leaves store nine sorted indices into ascending nonzero ternary
triples, winning order ID, correct and rival weights. Each out file
is gzip-compressed bytes in R471 order then ten-bit mask order
(low bit first reply). Zero holds, other bytes encode order ID plus
one. Summary counts are ordered by independent and adjacent law,
then target, then correct, wrong and held weights. Exact R473 census,
no sampling interval. Reanalysis reproduced summary.json byte for byte.
