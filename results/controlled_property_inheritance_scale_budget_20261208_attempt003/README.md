# Controlled property-inheritance forced full-decode profile — attempt 003

**Resource outcome for Amendment 004's pre-revision sample: `NOT_RUN_BUDGET_EXCEEDED_LOWER_BOUND`.** This is a forced-length CPU resource profile only. It did not generate registered data, inspect annotations, retain generated text, compute accuracy, or evaluate H1/H2/H3.

## H / T / D / C / U

- **H:** Forced full-length T5 decoding at the registered per-query and per-fact token caps may or may not fit the then-current H2 sample under the shared CPU cap.
- **T:** With the pinned FLAN-T5-small revision, force greedy generation to the max token length for Q=1/4/16 and for all 24 triple lines in one small KB. Record timing, count, and digest only.
- **D:** Pass the H2 resource subtotal only if the full-length observed medians times fixed sample counts plus other measured components fit after the 1.5× margin.
- **C:** Output token counts are resource-only and do not show that the text contains valid answers/triples. Ten repeats on one CPU host do not establish cross-machine rates.
- **U:** No quality, extraction validity, teacher adequacy, H1/H2/H3, energy, full end-to-end benefit, or historical cause.

## Measurements

The pinned weight hash matched `495fa51e204676f1a857a9fc13c4c89f3f5ba9f480b898cebca02add25e6d749`. The pinned tokenizer's exact record serialization maximum was 17 tokens across 3,072 relation/argument strings; one small KB therefore has a 408-token bound (24×17). Maximum value-token length was 3. Each timing used one warmup and ten forced-length repeats.

| Path | Forced generated tokens | Median process CPU | Median wall |
|---|---:|---:|---:|
| Direct Q=1 | 8 | 1.5399 s | 0.3851 s |
| Direct Q=4 | 32 | 4.5612 s | 1.1400 s |
| Direct Q=16 | 128 | 15.4647 s | 3.8726 s |
| Extract 24 triples | 408 | 46.7134 s | 11.6984 s |

Peak worker RSS was 774,460 KiB. The measured CPU values use process CPU across threads; they should not be confused with wall latency.

For the Amendment 003 sample of 350 KBs, the forced-full T5 paths alone project to 23,897.7 CPU-seconds. Adding the attempt 002 measured H1/H3/encoder components gives 32,061.2 CPU-seconds, or 48,091.8 with margin; this exceeds the cap before unmeasured paths. Amendment 005 therefore reduces H2 to 5 dev and 5 confirmation KBs per seed (50 total), a new pre-data design. Under that proposed design, the same forced medians project H2 to 3,413.9 CPU-seconds and all currently measured components to 11,577.4 CPU-seconds (17,366.1 with margin), leaving 4,233.9 seconds of margin-adjusted headroom, equivalent to at most 2,822.6 measured CPU-seconds for unmeasured components if the same 1.5× factor applies. This is a projection only and does not clear the overall data-generation gate.

## Reproduction and limits

Run the exact `scripts/profile_flant5_full_decode.py` from its frozen commit with an empty path under `results/controlled_property_inheritance_scale_budget_20261208_attempt003/`. The JSON stores only observed generated-token counts and SHA-256 digests; no token strings are included. The full raw report and this README are checksum-bound in `SHA256SUMS`.

The 408-token extraction cap derives from the pinned tokenizer and the exact fixed line schema; forced decoding to that cap bounds this particular single-call format. It does not imply the model emits 24 valid lines. Any output structure failures remain for a later, separately gated teacher adequacy check. The proposed smaller H2 sample has only 25 KB clusters per split across the five seeds; if its frozen intervals cannot distinguish the H2 thresholds, the result must stay `UNCERTAIN` and the sample cannot be expanded after outcomes are seen.
