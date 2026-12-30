# R270 · One tie-breaking answer does not establish a cheaper replacement

**Quality PASS, cost UNCERTAIN, H06 UNCERTAIN.** Retain four-answer
compilation as the reference. [Protocol e0da0de](../../research/R270.md)
· [summary](summary.json) · [raw](runs.jsonl) · [environment](meta.json).

|Policy after initial screen|Uniform length-70 accuracy|Exact /384|Extra ms|Shared-setup build ms|
|---|---:|---:|---:|---:|
|Four, compiled (active)|97.343%|244|2.973|27.065|
|Four, direct|96.893%|243|1.640|25.731|
|Targeted fifth, direct|97.227%|257|1.916|26.007|
|Random split fifth, direct|97.304%|255|1.819|25.910|
|Targeted fifth, compiled (matched)|97.411%|260|2.617|26.708|

Only 87 cases tied after four probes. Targeted and random choices
differed on 81. They left 42 and 40 ties respectively. The random
control draws from words splitting current leaders. The targeted
policy also balances the weighted vote. Both use the same noisy
answer channel and the same number of observations.

Targeted direct minus four-answer compilation was −0.115 pp
(98⅓% paired interval −0.469 to +0.247), inside the registered
0.5 pp allowance. It improved 25 tasks and hurt 33, despite 13
additional exact recoveries. Time ratio 0.961 [0.948,0.973] spans
the 0.95 threshold. Against random split direct the difference
was −0.077 pp [−0.294,+0.150], with 8 gains and 19 losses.
No established 0.1 pp gain. On identical targeted evidence,
direct beat compilation once and lost 18 times. This descriptive
comparison motivates testing cheaper compilation on residual ties.

## Cost and reproduction

Run `bash scripts/replay_r270.sh /tmp/new-r270` with assertions enabled.
Screening launched at d74caa3, runner be5fabb. First 128 qualifying
cases per seed from 5,416 attempts. Rejected builds consumed 39.423 s
outside the comparison. Both policies pay 22.542 ms average shared
search plus 594.724 ms index setup divided by 384. Measured time
includes validation, selection and simulated answers. At observed
means, another 4.667 ms per fifth answer would consume all savings
(total paired time saved divided by 87). Even without extra delay,
point savings were below 5%. Cold means are in summary.json.

Single pinned CPU, uncontrolled clock, batch one, GCC -O3 AVX2
POPCNT search, Python and NumPy integer scoring. Independent scalar
checks reproduced selection order and verified all 1,920 builds.
The 200,000-draw stratified summary reproduced byte for byte.
No deployment, energy or per-arm peak memory measurement. H1–3
NOT_RUN. Next compare fewer compilation probes on the original
four-answer evidence before spending more observations.
