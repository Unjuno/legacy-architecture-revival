# R845 | Does learning repay policy construction?

[Protocol](../../research/R845.md) · [Primary summary](regret/summary.json) ·
[Training](regret/meta.json) · [First attempt](summary.json)

At eight hidden edges, learned synthesis passed against exhaustive DP
but failed against weighted influence. Prefer the classical influence
rule here. All compiled policies answered all five requests exactly.

|Hidden|Common prep ms|Fixed|Influence|Learned|Exact DP|
|---|---:|---:|---:|---:|---:|
|4|0.101|2.474 / 0.135|1.871 / 0.155|1.871 / 0.206|1.871 / 0.382|
|6|0.463|4.256 / 0.594|3.070 / 0.664|3.070 / 0.856|3.067 / 4.768|
|8|1.657|6.238 / 2.454|4.353 / 2.861|4.352 / 3.830|4.338 / 62.670|

Cells give posterior mean reads / mean preparation plus construction
ms. R843 mixture, five queries, 320 tasks per size. At eight, learned
used 0.34% more reads than DP (95% interval +0.25 to +0.43%) at
16.36× speed (15.36–17.75). Versus influence it improved 10 contexts,
tied 306 and worsened four. Its read ratio interval was 0.99970–1.00033
and speed ratio 0.718–0.773. Five paired seed clusters limit precision.

Mean label generation 224.94 ms and fit 30.45 ms. With one shared
fit charged in full, divide 255.40 ms by the 58.84 ms mean build saving
versus DP and round up to five tasks for projected build payback.
This excludes retrieval and traversal. There is no build payback versus
influence. Observations cost extra in both methods. The fixed arm also
enumerates worlds to guarantee early stopping, so this comparison
does not cover simply reading everything. Each doubling of completion
count increases the common work. Next avoid full enumeration by testing
only the lower and upper completions of monotone queries.

## Mechanism and audit

At each unresolved node, influence measures posterior mass of worlds
whose output changes when the candidate bit flips. The linear model
minimizes predicted excess expected reads over the best action, using
influence, immediately resolved mass, expected number of flipped hits,
squared influence and the interaction with resolved mass. A recursive
compiler selects actions. Final programs contain only read indices,
branches and five-bit output masks. No model calls during execution.
Training uses four types and evaluation five. A separate checker splits
output byte strings by bit, solves the Bellman recurrence with analytic
posterior masses, verifies DP optimality and traverses every saved tree
on all 107,520 task-world pairs per run. No real language, teacher,
peak memory or energy claim.

The first implementation (7777e0ad, files here) accidentally regressed
absolute continuation costs instead of within-state regret. At eight
it required 6.293 reads versus 4.338 optimal. This off-protocol failure
is preserved. The correction (8cb787c0, regret/), made before aggregate
analysis, subtracts each state's best target. Both jobs briefly shared
the pinned CPU. Timings are host-specific and cross-run timing differences
are not causal. A premature check rejected an incomplete file. Both
completed archives passed verification.

## Replay

Linux AMD EPYC 9V74, CPU 2, uncontrolled clock, CPython 3.12.14,
NumPy 2.3.5, float64 least squares, integer posterior weights, batch
one, one shuffled timing per arm and task. Raw arms contain weighted
read numerator, nested decision tree and build ns. Summary ns gives
min/median/max including preparation in fixed, influence, learned, DP
order. Metadata records seed, coefficients, label ns, fit ns and rows.
Run from repository root with assertions enabled.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
taskset -c 2 python scripts/r845.py "$D"
python scripts/check_r845.py "$D"
~~~

For audit alone copy either runs.jsonl.gz into an empty directory and
run the checker. For the original targets use the runner at 7777e0ad.
