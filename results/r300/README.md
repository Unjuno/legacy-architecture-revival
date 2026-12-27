# R300 · Fewer answers saved little local time

**H02 PASS, H06 UNCERTAIN, H09 FAIL.** A gap of two saved 3.19
answers on average. Word accuracy changed on two tasks. One gained
one label and one lost ten. Block 30002 had no changes so its
interval degenerated. Do not claim equivalence from the small pooled
difference. Total time fell 1.36% at 100 calls with no extra delay,
short of the registered 5% margin in all three blocks.

|Selection|Mean answers|Exact /384|Word %|Local build ms|Total ms|Total with delay ms|
|---|---:|---:|---:|---:|---:|---:|
|40 direct|40|166|90.09|4.672|10.310|50.310|
|44 direct|44|272|95.71|6.555|12.193|56.193|
|48 direct|48|318|97.73|7.192|12.829|60.829|
|Certified direct|46.79|318|97.73|7.173|12.810|59.602|
|Gap direct|44.81|318|97.71|7.018|12.655|57.463|
|Gap compiled|44.81|324|98.06|7.643|13.281|58.088|
|48 compiled|48|324|98.07|7.812|13.449|61.449|

Totals model 128 tasks per setup and 100 calls of 64 words. Delay
adds a hypothetical 1 ms per answer. Gap direct then saves 5.53%
at pooled means, not a measured external service benefit. The strong
48 direct baseline remains preferable for cheap answers until an
independent quality check resolves sparse differences. For guaranteed
agreement with the final direct table in this fixed bank, each future
binary answer reduces a competitor's deficit by at most one. A gap
strictly exceeding remaining answers certifies the current winner.
This argument does not certify the compiled choice or the true target.

## Reproduction

Run `bash scripts/replay_r300.sh /tmp/new300` in the R298 Linux
environment. [Protocol](../../research/R300.md), meta.json and replay
flags specify the design. Single pinned CPU, uncontrolled clock,
uint8 states, integer likelihoods, resident ASCII input. Setup includes
both library loads and catalogue initialization. Archived metadata
identifies the local measurement commit. Elapsed phase times are ns.
Each prefix stores both 11-byte candidates and the cap-16 teacher.
Independent replay verified 3456 banks, compilations and gaps, 6912
prediction vectors and the adaptive trace. Native checks passed 5616
vote and 26 rejection cases.

Summary local vectors give mean, minimum, median and maximum ms.
Scenario keys are batch count then delay in ms per answer. Each
policy pays setup share, initial acquisition, its own prefix queries,
selection or conversion, and a common measured 3.211 µs per batch.
Adaptive paths also pay intermediate decisions. Logging, later shadow
questions and evaluation are excluded. These are modeled totals from
shared timings, not separately launched end-to-end runs. No peak,
energy or H1–3 test. Next compare independent standalone acquisition
with exact early stopping and 48 direct, accounting for rare decisions
using bounds that remain informative with zero observed differences.
