# R170 · Repeated latency — PASS within 15% overhead

[Protocol and code](../../research/R170.md) frozen at 13843c2. Synthetic development, 768 distinct languages, R169 policy (12 fixed and 16 adaptive calls, 5% independent flips). B uses byte arrays, P NumPy unpacking and F fused packed column updates. All 13824 timed routes yielded identical decisions within each task. The runner checked repeat equality before retaining one trace per arm. Independent dense replay verified these traces and all stored outputs. Exact recovery 677/768. All 68 native update tests passed.

|Seed|Exact|Mean elapsed µs B / P / F|Elapsed F/B [paired 95%]|CPU F/B [paired 95%]|
|---|---|---|---|---|
|17001|220|2119 / 2244 / 2204|1.040 [0.998,1.085]|1.042 [1.000,1.085]|
|17002|238|2148 / 2251 / 2177|1.013 [0.972,1.056]|1.015 [0.974,1.057]|
|17003|219|2138 / 2297 / 2241|1.048 [1.004,1.095]|1.049 [1.005,1.095]|

The elapsed upper limits clear the registered 1.15 gate. F cost 1.3–4.8% more on average than B. F/P point ratios were 0.967–0.982 with every interval spanning parity. There is no clear gain attributable to fusion over P. CPU and elapsed ratios are similar. These measures cannot isolate cache, scheduling or frequency effects.

## Sensitivity and recommendation

[Post hoc](sensitivity.json), resampling 16 contiguous groups of 16 tasks per block, every six-repeat F/B upper limit stayed below 1.10. Using only first occurrences gave upper limits 1.092, 1.061 and 1.162. This last comparison would be inconclusive. First occurrences share a loaded process and do not measure cold startup. Repeated identical inputs may favor cached data.

Use F when memory is constrained and this overhead is acceptable. [R169](../r169/README.md) separately measured about 26% lower isolated peak RSS versus B. R170 only confirms latency under repetition. No evidence of faster deployed inference follows because all arms use the same final DFA. Next compare that deployed machine with a strong lightweight predictor on identical unseen inputs, accounting for construction separately and charging both models for encoding.

## Accounting and replay

Xeon Platinum 8573C, uncontrolled clock, Python 3.12.14, NumPy 2.3.5, GCC 14.2.0, integer CPU one thread. Each timed route covers simulation, construction, validation and one batch of 64 strings of length 64. One task at a time, all six arm permutations shuffled per task. Samples store build wall, execution wall and total thread CPU in ns in occurrence order. The audit uses task means, with task medians secondary. Wall ranges list min, median and max over repetitions. Sensitivity wall minus CPU rows give 50th, 95th, 99th percentiles and max in µs for B and F. Thread clock surrounds both elapsed clock calls.

Shared dense data and panel codes 2.241 s, additional packing 0.022 s, archived question selection 0.301 s. Combined load 0.055 s, lookup initialization 4982 ns. Preparation peak 248272 KiB and paired process peak 193560 KiB include both layouts. No arm-specific memory or power measurement. Include all prior inputs through R169.

```sh
tmp=$(mktemp -d)
bash scripts/run_r170.sh "$tmp/run"
python scripts/r170_sensitivity.py "$tmp/run" > "$tmp/sensitivity.json"
```
