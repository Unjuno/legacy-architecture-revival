# R491 · Freeing three comparisons with coarse prices

[Protocol](../../research/R491.md) 36ebc00a · [Collection](meta.json)
3ec6ff08 · [Trace](log.json) · [Audit](audit.json)

**UNCERTAIN.** Release the eighth question of R490. Keep the
first seven R481 comparisons, three free adaptive comparisons
and the tie guard. The lowest upper bound after seven proposals
was 61.804% (rounded up). A repeated price vector stopped search.
The maximizing policy achieved 68.726% independent correct but
2.115% error among installed rules. A paired law raised this error
to 6.226%. This witness fails, while the bound alone cannot
exclude feasibility. [R492](../r492/README.md) resolves the gap.

For the same 52 paired channels and objective as R490, maximize
over all suffixes for each price vector. At each of the 128
prefixes enumerate 26 choices of comparison and answer per level
for three levels (2249728 terminal evaluations overall). Choose
an action per terminal history, sum over answers and maximize
over questions. LP proposals use separate local planes per prefix,
rounded down to hundredths. Price denominator 100. Integer scores
divide by 48 × 20^10 × 100. Reproduction below uses the updated
runner which adds an explicit scale field to winner.json.

```sh
g++ -O3 -std=c++17 -Wall -Wextra -Werror scripts/r488.cpp -o /tmp/r491
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python scripts/r491.py /tmp/new491 /tmp/r491
python -S scripts/check_r489.py /tmp/new491 7
```

Requires R481 and R490 archives. GCC 14.2.0, Python 3.12.14,
NumPy 2.3.5, SciPy 1.17.0. Xeon 8573C core 0, reported 2300 MHz
unmanaged. One offline search including two-free parity took
3.208 s excluding compilation, imports, final serialization and
audit. Both the R488 native default and R490 two-free scores
reproduced. The independent scalar audit checked all prefix scores
and all 98304 masks and targets. out.gz uses R489 byte conventions.
No sampling, speed or semantic accuracy claim.
