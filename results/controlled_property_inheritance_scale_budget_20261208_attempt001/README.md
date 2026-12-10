# Controlled property-inheritance scale budget profile — attempt 001

**Result: `MEASURED_SUBTOTAL_UNCERTAIN_FULL_BUDGET_NOT_CLEARED`.** No registered data, labels, accuracy results, or predictions were generated/read. This is a resource-only profile of Amendment 002 and does not establish H1/H2/H3.

## H / T / D / C / U

- **H:** The original 5,000/400/1,000 worlds-per-seed schedule might fit the shared 21,600 process-CPU-second cap when the full H1/H2/H3 path is included.
- **T:** Run the pinned CPU MiniLM/FLAN forwards plus synthetic BIO-head and graph-MLP fits. Record only hidden-state/output-token hashes and timings; use no registered data.
- **D:** Only return an overall resource pass if the full study budget is accounted for and within the CPU/RSS cap; otherwise retain a visible NOT CLEARED / UNCERTAIN result.
- **C:** Median per-batch timings are only five repeats; synthetic fit tensors do not establish learning or task quality. The H1 cache strategy was not fixed until the follow-up design review.
- **U:** No adequacy, quality, architecture efficiency, full-path runtime, or historical-cause claim.

## Measurements

- Profile wall: 816.9995 seconds; parent process CPU: 3.0791 seconds; aggregate child CPU: 875.6799 seconds.
- Maximum isolated worker RSS: 723,020 KiB; parent peak RSS: 299,720 KiB.
- MiniLM batch-256 median process CPU: 2.2520 s at the 16-entity scale and 2.1301 s at the 64-entity scale. (The batch is formed by cycling the tiny fixture's fact strings; this measures tensor/batch load, not unique-corpus throughput.)
- Synthetic BIO-head optimizer: 141.7940 process CPU-seconds for five 300,000-row seeds over three epochs; no accuracy computed.
- Synthetic H3 MLP optimizer: 631.8124 process CPU-seconds for five seeds at the Amendment 002 row counts; no accuracy computed.
- FLAN direct-answer median process CPU: 0.66225 s for one query over 24 facts. Full-story extraction median: 1.18095 s on the same scale. Generated text was discarded; the extraction output was not validated.

The code projected Amendment 002's measured component subtotal at 54,139.2 process CPU-seconds; with 1.5× margin, 81,208.8 seconds. It separately listed generation/audit, executor/decoder/replay and other complete-path costs as unmeasured. The projection is **not a valid final-study estimate** because the pre-run H1 feature cache policy was ambiguous and the next amendment changes the H2 direct-call unit. Therefore preserve the script's `UNCERTAIN_UNMEASURED_PATHS` decision. This does, however, show that Amendment 002 as implemented was not budget-cleared.

## Reproduction and archive

The profile script was frozen in commit `0a5c5f4`; use the then-current `scripts/profile_controlled_property_scale_budget.py` from that commit to reproduce the raw `scale_budget_profile.json`. The original JSON is retained without alteration. The revised protocol is Amendment 003; attempt 002 will test its distinct workload and will not overwrite this directory.

This attempt used CPU-only PyTorch 2.6.0, Transformers 4.46.3, NumPy 2.3.5, Python 3.12.14 and five configured CPU threads; the optimizer worker set torch intra-op threads to one. No energy measurement was taken. No benchmark result or trained checkpoint was produced.
