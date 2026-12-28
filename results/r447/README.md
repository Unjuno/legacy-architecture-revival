# R447 · A small bypass accounts for most service time lost to CART

[Registration](../../research/R447.md) 5b31729 · [Worker](meta.json)
3afed17 · [Analysis](summary.json) bef5ae6 · [Repeat](repeat/summary.json)

The early rate was at most 3% for 56438 of 960000 R446 requests.
P normally solves these exactly. H substitutes the frozen R419
CART T only there. C clamps those rates to the first packed row
at 3%, bins late rates and rounds prices to half steps.
All other P policies and traces remained identical.

Both replacements **PASS** the gap test and **FAIL** the expected
full cost test at 80 µs per equivalent. Median service in ms
includes restore and release. Last columns show extra expected
full ms over P including construction, positive is worse.

|Seed|P|T|H|C|Gap removed H / C|Extra H|Extra C|
|---|---:|---:|---:|---:|---:|---:|---:|
|44601|449.3|128.4|131.6|125.7|99.0% / 100.8%|105.2|533.1|
|44605|440.6|113.5|132.9|129.8|94.1% / 95.0%|123.1|516.1|
|44609|442.7|111.2|139.5|128.3|91.5% / 94.8%|111.8|521.6|

H incurred 0.221–0.229 extra expected probe equivalents per affected
request, C 0.552–0.560. All paired conditional 95% intervals exclude
zero. Final decisions agreed. Realized work at the same assumed price
also raised full cost by 104–144 ms H and 528–611 ms C. Repeat arrays
matched exactly and both verdicts held. Same draws, no new replication
of the input distribution. The contrast includes routing overhead.

## Exploratory price sensitivity

For each group compare median build plus service ns plus expected
work times price in ns per equivalent. Intersect the strict linear
inequalities favoring H against P, T and C. Across [primary](prices.json)
and [repeat](repeat/prices.json) groups, 36–50 µs lies inside every
interval. H requires both assets (about 589 kB vs 268 kB P and
322 kB T). This post hoc range assumes common linear external cost.
Next freeze 40 µs and test H against both single assets on new
streams, including realized work and the magnitude of full savings.

## Replay

Run `bash scripts/replay_r447.sh /tmp/new-r447` with R446 dependencies.
R447_ROUTE enables H and C for the retained R444 worker. Same Xeon
8573C core 0, uncontrolled 2300 MHz snapshot, GCC 14.2 -O3 -mavx2,
double rates, byte policies, scalar requests in transport blocks of
250. [Log](runs.jsonl) follows R444. Three shuffled passes per fit.
H pays P packing, historical T training and T conversion. Excludes
shared data, process launch, pipes, audit and energy. R445 peak
caveat applies. NPZ holds affected indices, policies, traces and
regrets. Other rows reference R446 P. Compare H to T and C to
direct grid DP, replay traces, and evaluate closed-form R431 costs.
Summary times in ns. No global H1–3 or measured external latency.
