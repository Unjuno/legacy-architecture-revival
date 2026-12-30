# R418 · Native exact construction reverses the speed ranking

[Protocol](../../research/R418.md) · [Environment](meta.json) · [Raw](tasks.jsonl.gz)
· [Independent audit](audit.jsonl) · [Summary](summary.json) · [Repeat](repeat/summary.json)

Run `bash scripts/replay_r418.sh /tmp/new-r418` from a full checkout.
Registration ac0f8cc, collection 27fbc7b. New synthetic seeds
41801–3 ×128, disjoint from all 2048 training and 384 prior test
specifications. The short-word error rate exceeds the long-word
rate throughout, as in R416 evaluation. Freeze R417 cost regressors
41611–3. The same binary emits 1024-byte R415 schedules from the
same three integer inputs. Each arm validates and expands 18 slots.

|Builder|Panel µs median [range] across fit blocks|Mean operating excess|
|---|---:|---:|
|D exact|238.01 [234.93,238.20]|0%|
|R direct|316.78 [310.25,361.65]|0.327%|
|K first miss, excluding allocation|244.45 [242.35,246.22]|0%|
|K first miss, plus median setup|277.11 [273.19,279.76]|0%|
|K warm hit|28.06 [27.68,28.26]|0%|

**Local H08/H09 joint FAIL.** D/R construction ratio 0.719
[0.714,0.725] fails the 2× requirement. R's mean relative operating
excess [0.272,0.388]% passes the 1% margin. R matched D's cost on
171, 168 and 187 tasks and the entire table on 47, 69 and 46.
Operating cost counts probes plus priced rounds. Final decisions
are identical. The same-host repeat yielded 0.707× and identical
quality. It is a timing check, not another independent sample.

R417's Python DP vs NumPy result does not transfer to this backend
and new sample. The sample and implementation both changed, so the
difference cannot be assigned solely to backend. R has no per-build
time saving here to repay training, even before charging its
[R417 offline costs](../r417/README.md). Use D for new inputs and
consider K for recurrent inputs if memory permits. Before further
model training, measure real reuse distances and cache budgets or
move to a task with substantially more expensive exact construction.

## Measurement and checks

GCC 14.2 -O3 -mavx2, Xeon Platinum 8573C core 0, uncontrolled
clock (2300 MHz snapshot), single thread, batch one. D uses unsigned
128-bit scaled integers. At most ten batches and 10 probes with
price <=3 give scaled costs <=40 × 10^21. It shares count
probabilities across the two mismatch states. R uses double precision,
99 legal outputs plus one padding column, 54048 resident bytes.
Python checkpoint loading and packing took 0.65–2.81 ms, excluded
from hot timing as are process launch, wire transfer, logging and
prior training. K reserves 661500 bytes for direct-address slots.
Median setup per block was 30.8–33.5 µs, individual allocation
times varied up to 1.59 ms. First miss means empty entry, without
hardware cache flushing. A hit always follows the three shuffled
arms for that task and models short reuse distance only. Hardware
cache, timer overhead and execution order matter at this scale.
No power, peak memory or end-to-end teacher speed claim.

Sum seven-pass per-task medians by fit. Central 97.5% paired
intervals resample tasks within seed 10000 times after averaging
fits, conditional on this host and model set. Raw runs store fit,
pass, position, three shuffled arm IDs (0 D, 1 R, 2 K miss),
then D/R/miss/hit ns. Models store fit, arm, slots and table encoded
as A plus byte value. All 32256 timed calls per collection matched
their saved tables or exact cache reference. Independent integer
reply-tree optimization and Python decoding checked all outputs.
418 distinct schedules passed all 1024 reply patterns each.
