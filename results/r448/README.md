# R448 · Testing the hybrid at 40 µs

[Registration](../../research/R448.md) d8491e1 · [Collection](meta.json)
f041bf5 · [Analysis](summary.json) 08684bc · [Trials](runs.jsonl)
**Local H09 expected PASS, realized UNCERTAIN.** On 960000 new
requests all stopping decisions were certified. H beat P on both
cost measures in 15/15 timing pairs. Against T it won 12/15 in
expectation and 11/15 on realized work. Every realized interval
against T includes zero. Retain CART alone when simplicity and
service latency matter. Median service per 320000 requests was
121–131 ms T, 134–152 ms H and 467–511 ms P.

Savings in ms per 320000 requests with simultaneous conditional
intervals. Positive favors the hybrid.

|First seed|Control|Expected saving|Realized saving|
|---|---|---:|---:|
|44801|P|80.91 [74.93, 86.88]|79.88 [22.55, 137.20]|
|44801|T|25.54 [22.62, 28.47]|13.98 [−85.99, 113.95]|
|44805|P|44.96 [38.86, 51.06]|102.28 [43.33, 161.24]|
|44805|T|8.20 [5.30, 11.11]|−8.12 [−108.14, 91.90]|
|44809|P|117.58 [111.36, 123.79]|87.10 [27.55, 146.66]|
|44809|T|37.54 [34.64, 40.43]|43.08 [−57.40, 143.55]|

Median expected fractional savings vs T were only 0.0028–0.0126%.
Timing variation alone moved expected savings vs T between
−193.41 and +63.69 ms. The conditional PASS cannot establish
reliable deployment savings. Next test whether a smaller CART
trained only for the low-rate region can remove the second full
asset cost, holding routing and downstream execution fixed.


## Method and replay

Run `bash scripts/replay_r448.sh /tmp/new-r448` or verify archived
results with `python scripts/check_r446.py results/r448 --hybrid`.
Same dependencies and native flags as R447. One Xeon 8573C core 0,
uncontrolled 2300 MHz snapshot, GCC 14.2 C++17 -O3 -mavx2,
NumPy 2.3.5, Python 3.12.14. Double rates, byte schedules,
scalar execution with transport blocks of 250. A [failed launch](../r448-preflight/)
omitted compilation and recorded zero timings. No thresholds changed.

R440 continuous synthetic streams 44801–44812 in consecutive groups
of four per frozen R419 fit. Each NPZ is named by first seed.
Use the R444 log schema. H reads both binaries and uses CART T
for early rates at most 3%, otherwise R443 compressed DP P.
H arrays are represented by this mask and the P/T arrays after
exact comparison of all schedule bytes and execution traces across
five shuffled passes. P was checked against direct quantized DP
and T against Python traversal. Check stopping certificates on
observed prefixes independently. No generator in trace execution.

For each arm add build, restore, processing and release ns to
40000 ns times total probe equivalents. H pays both builds,
including historical CART training. R431 expected cost uses the
input probabilities. Realized work sums observed probe counts plus
rounds times the third input coordinate divided by ten. Both use
an assumed price, with no physical external wait. Exclude launch,
pipes, common input creation, reference checks and energy. The
hybrid needs both assets, about 589 kB. R445 peak caveat applies.

Summary values use ns except fractions and counts. Positive savings
favor H. Median paired time differences condition on five measured
pairs. Intervals cover iid request variation using paired sample
standard deviations and normal critical value at 1 − 0.05/24,
simultaneous across both metrics, three groups and two controls.
Timing variation is shown separately. No extrapolation to new
fits, different price laws, hardware or global H1–3.
