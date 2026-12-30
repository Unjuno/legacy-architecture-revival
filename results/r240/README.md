# R240 · Weighting adds little over active questioning on fresh tasks

**H06 UNCERTAIN** under [cb56aa9](../../research/R240.md). Of 768 new five-state languages, 194 had no strict majority at 44 answers. W versus A gained 48 correct predictions on their 12,416 test words (+0.387 pp), below the 0.5 pp target in the aggregate. W improved 36 tasks, hurt 22 and tied 136. All three paired intervals include zero. This does not establish an advantage for weighting.

|Block|Eligible|W minus A pp [95%]|
|---|---:|---:|
|24001|61|0.615 [−0.205,1.588]|
|24002|65|1.202 [−0.072,2.692]|
|24003|68|−0.597 [−1.907,0.551]|

|Question policy|Compiled accuracy on 194|Compiled accuracy overall|Exact /768|Still unresolved|Build ms / task|µs /64|
|---|---:|---:|---:|---:|---:|---:|
|B stop|89.336%|95.544%|533|194|6.965|4.679|
|R uniform|90.593%|95.862%|543|163|6.851|4.180|
|A active|94.314%|96.802%|606|65|5.818|4.091|
|X weighted, separate first two|94.451%|96.836%|606|75|5.849|4.560|
|W weighted, unrestricted|94.700%|96.899%|607|75|5.988|4.525|

All extensions used 776 extra calls with matched flips. The 574 tasks without a tie kept B. A balances 16 candidates among questions separating the top two. X changes only the weights, yielding 17 additional correct words. W then removes the separation constraint, yielding 31 more. These contrasts are descriptive. Prefer A given the weak incremental evidence, lower measured construction time and simpler rule.

## Where the cost went

The gate counts minima before compilation. A unique leader outweighs even 15 competitors one error behind since each has at most 1/19 of its weight. Tied leaders preclude a strict majority. With A the eligible tasks needed 0.224 ms on average for the four native queries and 2.286 ms for final compilation versus 7.072 ms compilation at stop. More strict majorities allow the compiler to copy the first table without probes. This accounts for lower construction time despite extra simulated calls. Any real label acquisition cost must be added. The registered comparison did not equalize wall time.

A's direct table reached 96.572%, its teacher 96.899%, and its compiled table 96.802%. Projected build plus 10,000 batches took 45.50, 51.84 and 46.73 ms respectively. Shared initialization (0.906 s) is separate. All direct and compiled routes use the same 11-byte executor. Scheduling outliers reach 145 µs per batch versus task medians near 1.8 µs, so avoid interpreting small inference differences. H1–3 NOT_RUN. Next compare the value of spending a fixed query budget on uncertain tasks versus revisiting confident errors using an independent criterion.

## Reproduce

Run `bash scripts/replay_r240.sh "$(mktemp -d)/run"` from root. [Raw tasks](runs.jsonl), [analysis](audit.json), [metadata](meta.json). Outer keys denote query policies, inner D/A/C keys count correct labels for direct, teacher and compiled routes. Stage arrays give common acquisition through gate, extension, packing and compilation in ms. Builds account for only the selected route per task. B is measured separately for comparison. No intermediate compiler is needed before extension.

Xeon Platinum 8573C, uncontrolled clock, GCC 14.2.0, AVX2 integer scan, signed 64-bit voting, one thread. Three rotations of 16 calls per route from 64 ASCII length-70 strings to labels. Resident model, shared runner peak only. Probe and test streams use independent R239 offsets. Python replay with scalar mask scoring checked exclusions, queries, weights, compilation, exact identities and all output labels for 768 tasks and 776 extensions. Reanalysis matched byte for byte.
