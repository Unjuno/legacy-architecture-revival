# R414 · When reference checks pay for themselves

[Protocol](../../research/R414.md) · [Environment and words](meta.json)
· [Probe replies](checks.jsonl) · [Integrated results](summary.json)
· [Task inputs](../r413/audit.jsonl)

Run `bash scripts/replay_r414.sh /tmp/new-r414` from a full checkout.
Registration 1c988be, collection a52693a. Synthetic R413 replay,
768 tasks in six 128-task blocks. Keep the initial 48 observations
fixed. C stops there. G asks 105 extra questions over the panel.
Before each block the switch sends eight short and two long parity
checks with known answers through the same simulated channel. Two
or more mismatches select C, otherwise use G. No target labels
or current rates enter the decision. No new model training.

## Results

|Flip % short/long|Stop probability|Extra requests incl. 60 checks|G exact|Switch exact|Minimum tasks per block to save requests|
|---|---:|---:|---:|---:|---:|
|1/9|2.30%|162.59|713.03|712.66|3183|
|5/20|18.43%|145.64|709.15|706.91|397|
|20/5|52.98%|109.37|703.60|700.10|139|
|30/30|85.07%|75.68|694.30|696.60|86|

C recovers 697/768 with no further requests. Expected values
integrate independent probe errors and last replies, with one shared
decision per block. The initial 36,864 responses are common. Savings
refer only to additional requests.

**H06 local PASS** under the registered asymmetric criteria.
At 30/30 the switch saves 27.93% [12.78,38.56]% vs G including
probes. Recovery vs C changes by −0.052 pp [−0.202,+0.103].
At 1/9 recovery vs G changes by −0.048 pp [−0.076,−0.022].
Central 98.4% paired intervals from 10000 within-seed draws of
16-task cohorts concern expected values conditional on rates.
They exclude realized block-level variability. See the summary
for three realized check streams (41401–3) and conditional outcomes.

## Limits and decision

At nominal rates, checks increase request count by 54.84% and
slightly reduce accuracy. At known 30% noise, use C directly.
At a fixed rate, suppressing whole blocks randomly with the same
probability matches expected accuracy and saves all 60 probes.
The switch can be useful only if checks track an unknown change.
When checks stay nominal but task replies flip at 30%, it spends
162.59 extra requests for 694.36 recoveries. No general deployment
advantage follows from the local PASS.

For stop probability p, block size n tasks and G density d = 105/768
requests per task, expected extra requests per block are
10 + (1 − p)nd. Savings require pnd > 10. The table extrapolates
constant density and stationarity, with equal cost per request.
Post hoc, if a fraction f of blocks has 30/30 noise and the rest
1/9, independently of task mix, linear interpolation gives request
break-even vs G at f = (162.5869 − 105)/(162.5869 − 75.6774)
or 66.26%. Expected accuracy crosses G at 13.82% using the same
mixture. These are scenario estimates. Test sequential checks
against fixed suppression on mixed blocks before adoption.

## Verification and costs

Enumerated 1024 response patterns for each channel and matched
integer probability totals against independent binomial sums.
Rejected malformed probes, replayed 72 sampled decisions and
reproduced all non-timing outputs in a fresh directory. CPython
3.12.14, Xeon Platinum 8573C core 0, uncontrolled 2300 MHz snapshot,
one thread, integer parity, float64 analysis. Median decision time
2.53 µs [2.28,110.18] across 72 ten-reply batches. This excludes
communication, probe production, inherited construction and serving,
power and memory. No online speed inference or H1/H2/H3 decision.
