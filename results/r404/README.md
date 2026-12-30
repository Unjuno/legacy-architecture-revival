# R404 · Independent last-question replication

[Protocol](../../research/R404.md) · [Panel](tasks.jsonl.gz) · [Counterfactuals](tasks.jsonl)
· [Trials](times.jsonl.gz) · [Audit](audit.jsonl) · [Statistics](summary.json)

Run `bash scripts/replay_r404.sh /tmp/new-r404` from a full checkout.
Panel 184ce9f, suffix b971936. Synthetic seeds 40401–3 ×128, 91,277
graph exclusions at generation. The search catalogue can contain the
target. Fresh tasks test transfer of the policy within this grammar.
No new training and no generator calls. Each deployed table is 11 bytes.

## Design

Use R395 H to ask 36+6+6 queries. B retains its last question.
T and R use 36+6+5+1, conditioning only on the first 47 replies.
On a tie among global minima T chooses the unused word maximizing
noise-adjusted pair separation. R draws uniformly, three fixed streams.
Otherwise both retain B. All solve globally again after answer 48.
Conditional expectations integrate both last replies at 1% noise
through length six and 9% above. Actual counts use common noise by
position. Intervals resample 16-task calibration cohorts within seed,
10,000 draws, central 97.5%, conditional on sampled random alternatives.
The native panel B/S/H labels describe different solver implementations
of the same original policy. In this report B denotes that policy.

## Accounting

[Panel environment](meta.json) and [suffix environment](suffix_meta.json).
Xeon Platinum 8573C, core 0, uncontrolled clock (2300 MHz snapshot),
Python 3.12.14, NumPy 2.3.5, GCC 14.2 -O3, integer objectives, AVX2
panel, batch one. Each of three totals includes calibration, native H
index setup per seed, retrieval and selection. Native H includes its
own solve and execution. Other estimates append separately timed suffixes
in shuffled order including conversion, optional 47-reply solve and
choice, simulated reply, full solve and Python execution on 128 length-70
words. Native selection already simulates the original final reply.
We charge that small redundant operation to every stitched path and
discard the answer before adaptive selection. No new observation enters
the solver. Wait scenarios add fixed latency per round, without network
measurements. Excludes test generation, process startup, audit, maintenance,
energy and external service costs. Worker peaks exclude Python suffixes.
The faster native path uses different kernels. No architectural speed
inference or H1/H2/H3 decision.

## Results

|Policy|Expected exact /384|Actual|Correct long /49152|Total seconds median [range]|ms/task at 0, 3, 30 ms/round|
|---|---:|---:|---:|---|---|
|Native H|348.94|350|48732|1.181 [1.133,1.184]|3.08, 12.08, 93.08|
|B|348.94|350|48732|2.384 [2.377,2.681]|6.21, 15.21, 96.21|
|T|355.57|356|48832|4.301 [4.179,4.426]|11.20, 23.20, 131.20|
|R1|345.25|346|48714|3.781 [3.773,3.835]|9.85, 21.85, 129.85|
|R2|344.33|345|48727|3.793 [3.535,3.815]|9.88, 21.88, 129.88|
|R3|345.24|345|48697|3.603 [3.577,3.683]|9.38, 21.38, 129.38|

H06 local **UNCERTAIN**. T minus B +1.727 pp [0.461,3.240]
crosses the 1 pp margin again. T minus mean R +2.768 pp
[1.156,4.523] passes alone. T changed 30 questions among 33
ties, gaining seven exact recoveries and losing one (376 unchanged).
The long-word gain is only 100/49152. Keep native H for latency.

R177 enumeration checked all panel banks and winners, 384 prefix
counts and 1,024 final fits. Scalar replay checked all 5,760 timed
suffix outputs. Task 404010122 alone consumed 5.509 s of 10.253 s
summed T suffix time across repeats. It had 831 zero-loss minima.
Neither reply recovered the target under any tested policy. One
binary answer can select at most two outputs for a fixed prefix
and deterministic policy. Distinguishing 831 hypotheses in the
worst case would require at least ten noiseless binary answers
(512 < 831 <= 1024). This counting condition gives no guarantee
that available words can achieve it. Test early ambiguity detection
before committing the final batch, including its cost on unique cases.
