# R449 · Specialize the small branch of the hybrid

[Protocol](../../research/R449.md) 5061b07 · [Collection](versions.json)
eed956f · [Analysis](summary.json) 3c785ce · [Raw log](runs.jsonl)

**Local H09 PASS for all three gates** on reused R448 requests.
S fits under standalone CART T storage, saves 82–88 ms of creation
vs full hybrid H and reduces expected full cost vs H at an assumed
40 µs per equivalent. T still serves fastest and builds faster than
S. No twofold speedup or peak memory result.

All hybrids use the R443 compressed grid above 3% early probability.
Below or at that threshold, H uses T trained on 2048 integer tasks.
S trains only on 256 continuous low-rate tasks. G draws 256 global
continuous tasks using the same variates as S. All use R419
multi-output CART with minimum two samples per leaf and the same
fixed executor. No model calls after schedule generation.

|First seed|S bytes including grid|S service ms|T service ms|S expected savings vs H ms|vs T ms|vs G ms|
|---|---:|---:|---:|---:|---:|---:|
|44801|309154|142.39|122.97|165.38|173.28|298.63|
|44805|308418|144.87|122.44|132.21|165.73|458.28|
|44809|307682|143.65|123.01|118.58|134.36|237.99|

Medians for 320000 requests per fit, savings use paired differences.
Routed excess probe equivalents per request were 0.126–0.190 S,
0.520–0.774 G and 0.225–0.229 H (rounded). Conditional paired 95%
intervals for S minus G are below zero for all fits. This comparison
isolates sample allocation at fixed training count. S vs H changes
support and count together. At observed tape counts S saved 105–155
ms vs H and 122–170 ms vs T under the same price assumption.

## Reproduction

Run `bash scripts/replay_r449.sh /tmp/fresh-r449` with R448
dependencies and scikit-learn 1.8.0. Single Xeon 8573C core 0,
uncontrolled 2300 MHz snapshot, GCC 14.2 -O3 -mavx2, Python 3.12.14,
NumPy 2.3.5, double rates, byte policies, scalar execution, transport
blocks of 250. Three shuffled passes per fit. Time includes native
label process invocation, fitting, text and binary conversion,
grid construction where used, restore, service and release. Frozen
H input loaded once. Excludes deployment process launch, pipes,
shared data generation, audit and energy. No external latency measured.

Log starts with seed, repeat, arm. Lowercase gives label, fit, text,
native build ns then asset bytes, p is grid only, h also supplies T.
Uppercase follows R444. Summary times in ns. NPZ contains routed
indices, S/G training inputs and labels, routed policies, traces
and gaps. Remaining rows are R448 P. Check every unaffected row
and T against R448, H labels and tree text against R419, S/G against
scikit-learn, replay traces and evaluate R431 work independently.

The [repeat](repeat/summary.json) matched every NPZ array and
all three gates. Expected savings vs H were 117–164 ms. Same
inputs and training seeds, so this only checks repeatability.
Next freeze the specialist and compare to T and P on fresh
requests and new training seeds, including full cost fractions
and realized uncertainty at 40 µs. No independent confirmation yet.
