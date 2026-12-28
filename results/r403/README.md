# R403 · Replace the last question under a 48-reply budget

[Registration](../../research/R403.md) · [Environment](meta.json) · [Raw](tasks.jsonl)
· [Per-task audit](audit.jsonl) · [Intervals](summary.json)

Run `bash scripts/replay_r403.sh /tmp/new-r403` from a full checkout.
Collection 626a25a. Synthetic R400 replay, seeds 40001–3 ×128.
Keep the first 47 replies. B uses the original last question.
When multiple tables minimize the 47-response weighted cost, T
maximizes R402 reliability-weighted pair separation and R samples
uniformly among 464 unused words. Otherwise retain B. Resolve
globally for each possible reply, including tables outside the tie.
No learned model. The 22 ties here are computed before reply 48,
independently of the R401 ties after reply 48.

## Results

|Policy|Expected exact /384|Original noise stream|Gains / losses vs B|
|---|---:|---:|---:|
|B original|347.43|348|0 / 0|
|T targeted|354.10|354|6 / 0|
|R random mean|347.45|348 each|0 / 0 each|

T changed 21 final questions. On the original stream 378 exact
statuses stayed unchanged. Expectations integrate both final replies
(1% flip through length six, 9% beyond) and condition on the first
47 observed answers. R averages three sampled policies, seeds
40301–3. It does not integrate all possible random questions.
The R400 count 348 is a realized value, not B's expectation.

* T minus B +1.737 pp [0.706, 2.997], UNCERTAIN at +1 pp.
* T minus R +1.732 pp [0.698, 2.990], UNCERTAIN at +1 pp.

Both central 97.5% paired intervals exclude zero but cross the
practical margin. The same panel motivated this intervention.
Replicate on fresh graphs with a matched 5+1 final batch and
measure response latency before replacing the existing policy.

## Verification and cost

The fixed-size R367 solver pads the 47-reply objective with a
zero-weight duplicate. Its initial bank upper bound counts the
duplicate at positive weight, so it can only loosen pruning.
R177 independently counted every prefix minimum and checked all
942 distinct final task/question/answer solutions. Scalar checks
validated canonical reachability, minimality, costs, selected queries,
replayed noise and agreement with the original B models.

Xeon Platinum 8573C CPU 0, uncontrolled 2300 MHz snapshot, Python
3.12.14, NumPy 2.3.5, GCC 14.2 -O3, integer costs, one thread,
batch one. One timing pass. Prefix enumeration took 624 ms across
384 tasks. Joint policy generation including all random draws took
66 ms. Final solves on realized replies summed to 657 ms B and
563 ms T. Shared queries reuse timings. No standalone speed claim.
B could ask the last six questions together and skip prefix solving.
T and R require an extra adaptive round and prefix analysis. Equal
reply counts therefore do not imply equal wall time. Earlier
acquisition, actual external waits, serving, audit, peak memory and
energy excluded. No teacher or fresh generalization claim.
