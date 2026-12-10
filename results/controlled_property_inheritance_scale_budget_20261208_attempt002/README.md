# Controlled property-inheritance scale budget profile — attempt 002

**Result: `UNCERTAIN_UNMEASURED_PATHS`.** The measured CPU subtotal fits under the cap with margin, but several complete-path components remain unmeasured. No registered data, labels, task accuracy, predictions, or generated answer text were retained or inspected.

## H / T / D / C / U

- **H:** The Amendment 003 five-seed design might fit the 21,600 process-CPU-second cap after one-pass H1 feature caching and grouped H2 direct calls.
- **T:** Hash-verify pinned models; run MiniLM batch/fit profiles, synthetic H3 MLP fit, grouped FLAN direct calls for Q=1/4/16, and one-story extraction. Keep only timing/count/hash data.
- **D:** A complete resource pass requires every material path plus 1.5× CPU margin ≤21,600 seconds and peak RSS <12 GiB. Missing paths produce UNCERTAIN.
- **C:** Batch timings used repeated tiny-fixture sentences; grouped FLAN output length and latency varied substantially. Synthetic optimizer inputs do not represent answer quality or graph diversity.
- **U:** No teacher adequacy, extraction fidelity, H1/H2/H3, energy, complete end-to-end efficiency, or historical cause was measured.

## Outcome

- Profile wall time: 360.241 s; parent CPU: 0.635 s; worker CPU: 423.589 s.
- Maximum isolated worker RSS: 769,484 KiB; parent peak RSS: 37,072 KiB.
- H1 MiniLM encoder projection (one cached train pass plus all development and confirmation fact inputs, five seeds): 7,834.941 CPU-s.
- H1 synthetic BIO-head fit: 61.326 CPU-s; H3 synthetic MLP fits: 267.211 CPU-s.
- H2 direct: 1,050 grouped calls, 1,518.547 CPU-s projected. H2 complete-story extraction: 350 calls, 388.148 CPU-s projected.
- Measured-component subtotal: 10,070.173 CPU-s; with the 1.5× margin: 15,105.260 CPU-s. The remaining 6,494.740 CPU-s cannot yet be treated as available budget because generator/auditor, marker/executor, strict decoder, complete H3 inference, and independent replay/statistics remain unmeasured.
- Estimated one-seed float16 H1 train feature cache: 1,128,192,000 bytes; train caches are sequential and deleted after fit.

FLAN direct output counts in the data-free prompt were 3 tokens for Q=1, 18 for Q=4, and 4 for Q=16 (five-repeat median CPU 0.735, 2.572, and 1.032 seconds respectively). Output text was discarded and no correctness/line-count judgment was made. In particular, Q=16's four-token output does not show that the request was fulfilled; the compute projection may understate a complete Q response. These five-repeat measurements are noisy and are not stable tail-latency estimates.

## Next step

Before any registered generation, register and execute a separate worst-case decode resource probe that forces the frozen direct path to generate the output-token cap (`8×Q`) and the extraction path to generate a preregistered per-fact line allowance, without storing or reading output text. In parallel, measure generator/oracle, marker/executor, strict decoder, H3 batch-one inference, and replay on data-free fixtures, then include conservative upper bounds. Only clear the data gate if the combined projection with 1.5× CPU margin stays within 21,600 seconds and peak RSS below 12 GiB.
