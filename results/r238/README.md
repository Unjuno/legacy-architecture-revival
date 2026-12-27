# R238 · Grouping helps both sides of the comparison

**H02 and H2 UNCERTAIN** under [a437d53](../../research/R238.md). Identical [R237](../r237/README.md) languages and predictions. Grouped c took 14.4% less time than plain C overall. No block established the 10% saving at its upper endpoint. J was the fastest teacher in every block. Its mean time divided by c time was 1.651× (runs 1.582× and 1.723×). Only the third block excluded 2× even favorably. Quality and teacher gain remain unresolved on these reused tasks. No H1 or H3 decision.

|Route|Mean µs per 64|Accuracy %|Resident bytes|
|---|---:|---:|---:|
|D direct|4.479|95.036|11|
|d grouped direct|3.692|95.036|11|
|G teacher, plain majority|7.214|95.894|306|
|J teacher, grouped majority|6.405|95.894|306|
|C compiled|4.533|95.695|11|
|c grouped compiled|3.879|95.695|11|

|Seed|c/C [95%]|c/J [98.75%]|
|---|---|---|
|23701|0.960 [0.814,1.129]|0.621 [0.493,0.794]|
|23702|0.755 [0.626,0.913]|0.561 [0.451,0.709]|
|23703|0.870 [0.735,1.031]|0.638 [0.508,0.803]|

All single tables in d, c and J's majority path build 40 temporary transition bytes per call, consume one leading symbol then 23 triples, and interleave eight words. J and G share the R237 unresolved vote. Deployment median peaks per 256 models were 632 KiB for c and 704 KiB for both teachers. D and C differ in construction and payload contents, with identical execution code within each layout. Prefer d for exact recovery (522 versus 515) or low reuse. Historical bank construction and compilation add 0.908 and 2.030 ms to the shared 14.203 ms search. At measured means, 2,030 µs divided by 2.526 µs saved per batch implies about 804 batches for c versus J conditional on accepting quality. This excludes common setup and assumes stationary costs.

## Exploratory workload sensitivity

[Mix diagnostic](mix.json) follows R200. The 560 majority tasks gave teacher accuracy 97.58%, J 3.790 µs and c 3.841 µs. The 208 unresolved tasks gave 91.35%, 13.446 µs and 3.984 µs. Let p be the fraction of unresolved batches in [0,1]. For fixed conditional means, any mean x equals (1−p) times its majority mean plus p times its unresolved mean. Applying J time ≥ twice c time requires p ≥ 41.53%. Teacher accuracy ≥95% requires p ≤ 41.42%. Transfer loss stays under one point throughout. These point estimates barely miss overlap. In 4,941 of 10,000 paired task bootstrap draws within the two strata (seed 23800), all three constraints overlapped. This is sensitivity to sampling, not a probability of success. It excludes gain and memory gates. Avoid selecting a workload to force a pass. Next test whether improving accuracy on unresolved cases can shift this tradeoff while holding the population fixed.

## Reproduce

Run `bash scripts/replay_r238.sh "$(mktemp -d)/run"` from root. Linux Xeon Platinum 8573C, uncontrolled clock, GCC 14.2.0 -O3, CPython 3.12.14, one thread, byte transitions and signed int64 votes. ASCII to 64 length-70 labels, six rotated groups of 16 calls in each of two processes. Numbered JSONL files and [repeat](repeat/) hold labels and group ns. Peak files contain three fresh processes per run per arm per block. [Audit](audit.json) uses paired task means across runs and the R237 scores (A is teacher accuracy, C is compiled accuracy). All outputs matched R237. Checks passed for 384 direct comparisons, 2,304 invalid inputs, 11 malformed tables and the R237 vote suite. R237 and R238 analyses reproduced byte for byte.
