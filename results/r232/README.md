# R232 · Four active answers retain accuracy but miss twofold transfer

**H2 FAIL** under [dd094fd](../../research/R232.md). The speed gate failed even at the favorable interval endpoint in every block. H1 and H3 were not tested. This is transfer from a truncated classical likelihood ensemble, with no neural teacher claim.

|Resident route|Accuracy on 49,152 words|Exact languages /768|Mean µs per 64|Bytes/model|Median peak KiB per 256 models|
|---|---:|---:|---:|---:|---:|
|D minimum observed errors|96.224%|559|16.259|11|624|
|A adaptive teacher|96.686%|unassessed|19.389|306|696|
|C compiled table|96.655%|547|14.458|11|624|

C lost 15 labels against A (0.031 pp), sped up resident inference 1.34× and required no votes or attention at runtime. It gained 212 labels over D but recovered 12 fewer whole languages. D and C use the same execution kernel. Their measured time difference is not evidence for a different algorithm. Prefer D when exact recovery matters.

|Block|A accuracy %|A minus D pp|C minus A pp|C/A time|
|---|---|---|---|---|
|23201|96.95 [95.76,98.01]|0.33 [−0.46,1.21]|0.04 [−0.18,0.26]|0.760 [0.603,0.952]|
|23202|96.19 [94.88,97.31]|0.38 [−0.25,1.08]|0.01 [−0.21,0.21]|0.725 [0.572,0.923]|
|23203|96.92 [95.76,97.92]|0.67 [−0.09,1.41]|−0.14 [−0.47,0.18]|0.754 [0.612,0.933]|

Paired task intervals are central 98.75% within block. Transfer accuracy, model size and peak passed throughout. A's gain over D was uncertain throughout. The middle block could not establish the 95% quality floor. See [gates](audit.json) and [costs](cost.json).

## Why fewer answers did not suffice

With 40 initial and four active answers, 595/768 tasks had a strict majority table. A can execute that table directly and C is identical. Among 173 unresolved tasks C changed 116 selections. Here A took 37.84 µs and C 13.72 µs, but A scored only 90.75%. This descriptive subgroup fails the quality requirement. The 48-answer [R200](../r200/README.md) had 667 majority tasks on a different sample. A matched prefix sweep is needed for causal conclusions about observation count.

Per-task mean search and active simulation took 11.557 ms, bank construction added 0.791 ms and compilation added 1.519 ms. At 100 batches construction plus serving took 14.29 ms for A versus 15.31 ms for C. At 10,000 batches the projections are 206.24 versus 158.45 ms. Conditional on accepting the sampled quality and constant per-batch means, 1518.54 µs divided by 4.931 µs saved per batch implies about 309 batches for C to recover compilation cost. No qualified global break-even claim given the failed gates. Shared catalogue and index setup (3.610 s), task synthesis and process loading are separate. [Metadata](meta.json) records offline peak and environment.

## Reproduction

From the repository root run `bash scripts/replay_r232.sh "$(mktemp -d)/run"`. Uses the R188 pipeline with an opt-in four-step selector and R200 dispatch. Linux x86 POPCNT, Xeon Platinum 8573C, uncontrolled clock, GCC 14.2, CPython 3.12.14, NumPy 2.3.5. One benchmark thread, 64 ASCII inputs of length 70 through output labels, five rotated groups of 16 calls per task, integer tables and signed 64-bit weights. Three fresh processes per arm and block for peak VmHWM. No energy measurement.

The independent three-worker audit rebuilt all shortlists and teacher weights, checked topology exclusions and probe/test separation, and verified all five routes' predictions. Dispatch passed 248 non-majority and 130 majority cases. R200 regression and R232 reanalysis matched archived audit bytes. Raw files follow [R188](../r188/README.md). T and t are fixed teacher implementations, A dispatches between them.
