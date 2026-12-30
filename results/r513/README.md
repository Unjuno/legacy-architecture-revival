# R513 · Share addresses and store decision levels

**Payload PASS, including directory and checkpoints.** [Plan](../../research/R513.md)
debeac4f · [census](../../scripts/r513.cpp) b4339698 ·
[encoder](../../scripts/r513.py) 91bee23d · [levels](levels.txt) ·
[environment and times](meta.json) · [native parity](../r514/README.md)

|R509 fit|Keys shared across sizes|Nonzero levels|Bytes|With 144-byte binomial coefficients|
|---|---:|---:|---:|---:|
|50901|522|1879|2586|2730|
|50902|458|1807|2451|2595|
|50903|490|1842|2517|2661|

All fit under the 2824-byte float64 selector. The R512 sparse
rank dictionaries occupied 7244–7532 bytes. This result combines
sharing and level reduction. Ratios exclude executable code on
both sides. A smaller neural precision could change the comparison.

## Sufficient distinctions

For each of the 735918 R511 closures, take the highest mandatory
score and the first optional score left after removing as many high
optional scores as the edge budget permits. A candidate attaining at
least their maximum can win. For every such candidate, record every
lower rank present in this closure as a predecessor. This may impose
unnecessary constraints when the lower candidate cannot coexist.
In increasing original rank order give each live rank one plus the
maximum predecessor level, starting at one. A key unable to win
anywhere gets zero. Ties among possible winners retain a common level.

For any actual observed graph, the highest available original score
can win by definition. Each lower available score is strictly below
its level and every original tie at the maximum shares the level.
Thus the first maximum is preserved even though lower rankings can
change. A second pass counted strictly higher competitors as in R512
and asserted both properties independently of the threshold test.
The maximum needed level was 72. Scope is R511's eight fields,
14 directed observations and the eight R509 group sizes only.

## Layout and replay

For incomparable endpoints the six disjoint categories are shared
predecessors and successors and the two exclusive counts on each
side. Swapping endpoints places the larger exclusive predecessor
count first. The balance gap determines whether the exclusive
successor difference has the same sign, with either orientation
equivalent when a difference vanishes. Rank the six counts by
placing six separators among twelve slots (unused fields supply
the slack). Comparable endpoints have nested neighborhoods. Use
the two shared counts and two differences minus two as four base-six
digits after the 924 separator indices. All 693 reachable keys have
distinct addresses. The directory has 35 blocks of 64 bits plus
16-bit prefix counts, then one size mask per live key. A two-byte
header gives the mask count. Every 16 masks share a 16-bit offset.
Nonzero levels minus one use seven bits each and a trailing zero
byte supports two-byte reads. See [R514](../r514/README.md) for
runtime checks. No expanded table is needed.

One pinned Xeon 8573C core, GCC 14.2, Python 3.12.14. Combined
collection and verification took 13.67 s once plus 1.58–2.08 ms
per fit for encoding. Excludes R509 training and R511 enumeration.
Keep assertions enabled on little-endian Linux.

    g++ -O3 -std=c++17 -Wall -Wextra -Werror scripts/r513.cpp -o /tmp/r513
    python -S scripts/r513.py /tmp/new513 /tmp/r513
    cmp /tmp/new513/levels.txt results/r513/levels.txt
    for fit in 50901 50902 50903; do cmp /tmp/new513/$fit.bin results/r513/$fit.bin; done
