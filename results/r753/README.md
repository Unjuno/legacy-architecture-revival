# R753–757 | Exactly 16 probes with one arbitrary error

Same finite R743 grammar as [R747–752](../r747/README.md). A probe is a bag of five labels. Its truthful answer is whether the unknown triple is a submultiset. Repetition and immediate feedback are allowed. There are five labels, 35 triples and 126 possible bags. One answer at most may be inverted. The rule ID is the only output. No external knowledge, model or optimizer is needed after construction.

## Independent lower certificate

Follow negative answers, padding early stops with arbitrary probes. Let h be the integer count of positive truthful answers for one key on this path. With three questions left the number of required distinct padded transcripts for that key is 4 if h=0 (no error or one of three first differences), 1 if h=1, and 0 otherwise. Different keys must have disjoint transcripts for guaranteed identification.

For R754, among the 25 keys with repetition, lower bounds on this demand are 3−2h for pure triples and 2−h for exactly two equal labels. Each probe reduces their summed bound by at most four. After eleven negatives the demand is at least 55−44=11, exceeding eight.

R755 strengthens this using all keys. Each row gives a lower bound on **four times** the demand, valid even when negative.

Key class | Count | Bound
---|---:|---:
AAA |5|12−8h
AAB |20|8−4h
ABC |10|2−h

The initial sum is 240. Enumerating all bags by triples of positions gives a maximum decrease of 17 per question. Thus after twelve negatives demand is at least (240−12×17)/4 = 9. The path remains possible and three binary answers offer only eight transcripts. This excludes every depth-15 policy, including ones synthesized by a learned generator with the same information. The independent checker uses position subsets instead of the builder's Counter masks. No optimizer result is needed for the bound.

## Upper certificate and trade-off

Method | Worst probes | Mean clean probes, uniform keys | Replayed correct / total | Compact tree JSON bytes
---|---:|---:|---:|---:
R752 triplicate, suffix 11111 |27|771/35|945/945 flip slots plus clean|not measured
R753 greedy |17|252/35|630/630|2160
R757 cover and search |16|322/35|595/595|2625

R757 cuts worst-case questions by 11/27 (40.7%) against repetition. Greedy saves two questions per clean case on average compared with R757. Repetition can batch votes, so these are query counts, not wall-clock speedups. The new totals include clean and every padded flip position separately. Padding after a leaf repeats the clean outcome. No sampling uncertainty or assumed physical noise probability. Persistent errors, broader rules, H1–H3 and teacher efficiency remain untested here.

## Search log

See research/R753.md through R757.md and each corresponding results directory. States track clean and spent keys. Matching answers retain the error count, mismatches move clean keys to spent and discard spent keys. At d remaining probes each clean key needs d+1 transcripts and each spent key needs one. Try smallest worst-child demand first. The executable tree is [probe, negative, positive] or an integer leaf, with the R752 indexing convention. The checker records depths by key, clean first then zero-based flip slots.

* R753 PASS for improvement. Greedy first succeeded at 17. Backtracking hit the 200000-state cap at depths 11–16 (UNCERTAIN), then returned the same policy at 17. Cumulative measured build seconds were 0.024 and 97.728 respectively.
* R754 and R755 lower bounds PASS. The weighted prune rejects 15 immediately, while unrestricted depth 16 search still hit the cap (2.865 s combined). An exploratory mixed-integer relaxation suggested checking weighted coverage. Only the integer proof above supports the claim.
* R755 fixed 13-probe negative paths covering each key once and at least 27 twice. All 20 proposals failed (7.925 s). R756 kept only their first eleven probes. All 20 restricted searches still failed (0.055 s extra). Restricted misses do not establish global infeasibility.
* R757 PASS. Require 14 proposed probes covering every key once and at least 31 twice, preserve the first 13 on the negative path and let search choose the rest. Seed 4 succeeded after four failures (2.651 s including all five proposals and searches). The final [tree](../r757/search.jsonl) plus lower certificate settle the minimum. Different budgets and adaptive redesign preclude causal claims about the proposal algorithm.

Build times are single exploratory wall readings summed across attempts, excluding imports, file I/O and independent checks. Runs overlapped. No training, deployment latency, monetary, power or peak memory comparison. AMD EPYC 9V74, clock uncontrolled, CPU integer Python search, one tree at a time. Proposal generation used float64 SciPy MILP pinned to CPU 2. Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0. Solver proposals can vary across installations. R753 generated at c8e9eb5a with builder committed as b869bedb. Later optional pruning and path arguments default off.

## Reproduction from root

First block verifies the committed witnesses with the standard library. Run without Python optimization so assertions remain enabled.

```sh
D=$(mktemp -d)
python scripts/check_r755.py results "$D/replay.json"
cmp "$D/replay.json" results/r757/replay.json
```

Full synthesis with fresh outputs in Bash

```sh
export OPENBLAS_NUM_THREADS=1
mkdir "$D"/r{753..757}
python scripts/r753.py "$D/r753"
python scripts/r754.py "$D/r754"
taskset -c 2 python scripts/r755.py "$D/r755"
python scripts/r756.py "$D"
taskset -c 2 python scripts/r757.py "$D/r757"
python scripts/check_r755.py "$D" "$D/rebuilt.json"
cmp "$D/rebuilt.json" results/r757/replay.json
```

Next compare learned ordering against greedy and cover search under a common cap with worst depth fixed at 16. Optimize clean expected depth separately from robustness.
