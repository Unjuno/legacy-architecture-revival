# R348 · Does learned answer reliability improve exact recovery?

**Keep the native unweighted selector for now.** Under deliberately
length-dependent noise MLP calibration gained seven exact recoveries
over equal weights, one fewer than smoothed counts. Neither improvement
cleared the registered 0.5-point margin with confidence.

[Protocol](../../research/R348.md) · [Raw banks and predictions](tasks.jsonl.gz)
· [Fit parameters and times](meta.json) · [Summary](summary.json)
· [Follow-up protocol](../../research/R348_native.md) · [Native raw](native.jsonl)
· [Native summary](native.json)

Run from repository root with fresh output, R347 archives and
prerequisites, AVX2/POPCNT Linux, GCC/G++, NumPy, SciPy and scikit-learn.

```sh
bash scripts/replay_r348.sh /tmp/new-r348
bash scripts/r348_native.sh /tmp/new-r348
```

Collection revision 9683df1, follow-up c9a9584. Synthetic five-state
machines, three blocks of 512 (34801–3). U flips each answer with
probability .05. H uses .01 through length six and .09 above.
The channels share tasks and uniforms, with different marginal
noise rates and potentially different adaptive queries. Compare
methods within channels. D acquires 36+12 replies as in R343.
B, C, M and O use the same 1024 candidates and integer scorer.
B counts errors equally. C and M estimate error rates per word
length from 512 simulated calibration flips per length, seeds
34811–3. Calibration uses the known synthetic noise process only.
C adds one pseudo-count per outcome. M uses a 12-unit ReLU MLP.
All six fits reached the fixed 40 epochs with convergence warnings.
No post-test refits. O uses true rates, for diagnosis only.

For length l in 0–8 and estimated flip probability p clipped to
[.002,.4], each mismatch costs round(1000 log((1−p)/p)) integer
units. With independent flips this approximates negative log
likelihood up to a shared offset and scale. One nine-entry int32
table (36 bytes) suffices at construction, and only the selected
11-byte DFA reaches execution. Calibration arrays and MLP weights
and biases are archived in the six NPZ files.

Method | U exact /1536 | H exact /1536 | H long word % | H charged ms
---|---:|---:|---:|---:
D native | 1359 | 1279 | 97.808 | 5.658
B equal | 1359 | 1279 | 97.808 | 11.788
C counts | 1356 | 1287 | 97.908 | 11.804
M MLP | 1356 | 1286 | 97.895 | 12.657
O known rates | 1359 | 1291 | 98.005 | diagnostic

## Paired decisions

* H1 restricted M−B UNCERTAIN under U (8 gains, 11 losses,
  −0.195 points, 99% interval −0.911 to +0.521) and H (21 gains,
  14 losses, +0.456, −0.521 to +1.432).
* H10 local M−C FAIL under H. Zero gains, one loss, 1535 unchanged.
  Interval −0.260 to 0 points excludes the required +0.5. This is
  sparse evidence about the margin, insufficient to claim general
  superiority of counts. C−B UNCERTAIN (+0.521, −0.456 to +1.497).
* H2 and H3 NOT_RUN. These are reliability estimators at construction.
  The experiment does not test a general neural teacher. Unweighted
  retrieval excluded the target on 56 H tasks and 48 U tasks.

## Costs and checks

One pinned Xeon core, unmanaged clock, batch one, randomized path
order, GCC -O3 AVX2 acquisition, float64 MLP, NumPy int32 scoring,
Python scalar execution. One run per task. Raw ns. Charged includes
retrieval, acquisition, validation, 128 length-70 queries and setup
plus applicable calibration, fitting and conversion per 512 tasks.
B/C/M/O each pay the same full mismatch histogram cost. D bypasses it.
Single-task costs and timing ranges in summary. Imports, source
compilation, fixtures, archive output and test scoring excluded.
No peak RAM or energy claim.

Exploratory H09 PASS on saved H inputs. A later C++ scorer stops
when the minimum possible loss from prefix errors reaches the current
winner, preserving stable ties. C visited 232.2 rows on average and
added 0.167 ms, 3.11% of the recorded D mean (99% interval 2.50–3.87%).
M added 0.156 ms. Both reproduced every weighted winner. These are
separate replay timings against a historical base, excluding training.
The full experiment verified six fits, 3072 adaptive policies,
15360 language products and 1966080 labels conditional on stored banks.

Next test using the learned or counted reliability at initial retrieval
against late-only scoring on fresh H tasks. Keep the answer log fixed
to separate inclusion of the true table from changes in later queries.
