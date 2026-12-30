# R401 · Learned selection among global ties loses correct answers

[Protocol](../../research/R401.md) · [Host and loading](meta.json) · [Candidates and runs](tasks.jsonl.gz)
· [Decisions](audit.jsonl) · [Summary](summary.json)

Run `bash scripts/replay_r401.sh /tmp/new-r401` with a full checkout.
Registration 9576d87, collection 563bbd5. Reuse R400 synthetic tasks
40001–3, 128 each. R400 B and H had the same bank and 48 replies.
All selectors see identical data. The R367 variant keeps every
minimal canonical five-state DFA at the lowest weighted loss.
A feasible bank row initializes the exclusive cutoff to loss plus
one. A strictly better leaf clears the list. Ties append in canonical
order. R391 conflicts prune the search. R177 independently enumerated
the global minimum count on every task. Scalar replay checked unique
canonical candidates, minimality, costs, product equivalence and scores.

Only 22/384 tasks had multiple winners. B returns the first. On ties
Q uses R396 slot scoring from weighted bank marginals and L uses the
same score from frozen R400 M40 heads 39701–3. R draws uniformly.
All arms retain the exact weighted objective. The common output is
an 11-byte DFA with zero model calls during deployment.

|Policy|Exact by fit or draw /384|Changed vs B|Selector ms per panel|
|---|---|---|---|
|B canonical|348, 348, 348|0, 0, 0|0.051, 0.047, 0.047|
|Q marginal|347, 347, 347|12, 12, 12|14.73, 14.10, 14.08|
|L learned|348, 347, 347|11, 12, 11|14.71, 14.21, 14.48|
|R uniform|354, 351, 349|16, 18, 15|0.31, 0.31, 0.29|

## Exact limits and decisions

The target belongs to 344 unique optima and 17 tied sets. Ideal
tie selection can reach 361/384, at most 13 more than B. In 23
of B's 36 failures no tie policy can recover the target. A uniform
selector's conditional expected count is 350.33, summing the reciprocal
of tie size when the target is present. The three draws are descriptive.

L recovered 3, 2, 2 failures but lost 400010099, 400020024 and
400030024 in every fit. Preservation FAIL. L minus B was −0.17 pp
[−1.39, +1.04], UNCERTAIN at +1 pp. L minus Q was +0.09 pp
[−0.69, +0.87], FAIL at +1 pp. Central 97.5% paired intervals
condition on three fixed fits and few discordances. Keep B. Next
test one discriminating noisy query against an equally budgeted
random query on ties. Keep this separate from 48-reply comparisons.

## Accounting

Linux Xeon Platinum 8573C CPU 0, uncontrolled 2300 MHz snapshot,
GCC 14.2 -O3, Python 3.12.14, NumPy 2.3.5, integer loss and float64
selection, one thread and task at a time. Shared enumeration including
bank scoring took 659.83 ms summed over tasks in a single run.
Selector totals sum per-task medians of three shuffled repeats.
Each L path invoked the model 22 times per panel and includes feature
construction. Loading is separate. See R400 fits.json for historical
training costs. No measured savings to amortize. Prior acquisition,
serving, audit, peak RAM and power are outside this conditional test.
No fresh generalization, integrated speed or teacher comparison.

Raw runs store fit seed, repeat, policy, chosen index and nanoseconds.
Audit entries store index, exact flag and median nanoseconds per seed.
Candidate tables are contiguous 11-byte records encoded as hex.
