# R435 · Reuse returns when early rate and price share keys

[Registration](../../research/R435.md) 2380d58 · Collection d3feeca
· [Host](meta.json) · [Timings](runs.jsonl) · [Results](summary.json)
· [Decimal checks](decimal.json)

**Local H09 half-step H passes quality and construction speed.**
For continuous draws, R434 K alone never reused a solution.
H reduced exact solves to 9256–9336 per 20000 broad requests.
Quarter-step F used 15720–15737 solves and missed the 20%
time saving in two blocks (quality PASS, speed UNCERTAIN).

|Broad seed|Exact A ms|K ms|H ms|F ms|H savings vs A|
|---|---:|---:|---:|---:|---:|
|43501|276.07|280.55|147.07|238.09|46.73%|
|43502|285.15|288.25|139.99|230.07|50.91%|
|43503|294.70|296.49|142.10|226.62|51.78%|

A uses exact DP. K retains exact inputs through 3% early rate.
Otherwise it maps late percentages to 2, 9 and 26 with boundaries
4 and 17, incrementing on equality with the original early rate.
H and F keep the exact fallback. After K projection they round early
percentage and price index to steps 0.5 and 0.25 respectively,
ties up. Price index is ten times round charge. The exceptional
late values 10 and 27 bypass caching. Each pass starts empty.
H allocates 1817790 bytes, F 7154082 for policy rows alone.
This trades memory for construction time. A needs no policy cache.

## Tail and modeled operating cost

Both H and F recorded zero violations of the 1% relative excess
threshold on 60000 broad and 15000 stress draws. H maximum excess
was 0.497% broad and 0.693% stress. F reached 0.475% and 0.661%.
One-sided 95% exact upper bounds on violation probability are
0.004993% broad and 0.019970% stress for each arm separately.
No universal bound follows. All three stress blocks used just
210 H keys per 5000 requests. These intentionally narrow inputs
do not represent general traffic.

At 80 µs per expected probe equivalent, including the common
observation baseline reduces H savings vs A to 0.337–0.399% broad
and 0.185–0.203% stress. The scenario uses the original real rates
and prices. Actual external service and schedule execution were
not timed. Broad construction speedups of 1.88–2.07× concern
only schedule construction against DP. No neural teacher, peak
memory or H1/H2/H3 result.

## Reproduction

Run `bash scripts/replay_r435.sh /tmp/new-r435` and then
`python scripts/check_r435.py /tmp/new-r435`. Same [R434](../r434/README.md)
dependencies and sampling laws, independent PCG64 seeds 43501–3.
The [repeat](repeat_summary.json) preserved all arrays and verdicts.
H broad savings were 52.17–56.21%. The historical R434 summary
reproduced unchanged. Each run checked 1500000 timed schedules
bytewise against independent uncached construction at the same
keys. Python reconstructed projected keys, unique counts, exact
Bellman values and original-rate regret. A 45-digit Decimal audit
checked 18 worst or closest cases to 1e-12.

Raw rows give seed, count, pass, arm, elapsed ns and solve count.
NPZ fields follow R434 with arms A/K/H/F. Median of five shuffled
passes, single Xeon 8573C core 0, uncontrolled 2300 MHz snapshot,
GCC 14.2 -O3 -mavx2, double DP. Scalar requests, cache allocation,
projection, lookup, miss construction, copy and validation included.
Shared output buffer allocation, input preparation, audit and
energy excluded. Timing ranges are descriptive. Next test cold
short sessions to locate where cache costs outweigh reuse.
