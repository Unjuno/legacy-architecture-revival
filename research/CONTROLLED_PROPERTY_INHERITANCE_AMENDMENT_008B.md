# Controlled property-inheritance Amendment 008B: explicit replay input groups

Registered 2026-12-08 before registered evaluation. This narrows the input contract for Amendment 008A's independent replay; estimands, thresholds, model recipes and sample sizes are unchanged.

## Finding and correction

Source audit found that deriving the H2 C/D sample from whichever small worlds happened to be passed cannot detect an entirely omitted seed/partition group. Per-group row counts detect partial files only when at least one row from that group remains. The replay CLI now requires `--expected-h2-groups` for C/D routes, with the exact comma-separated `seed:partition` inventory bound in the run manifest. The verifier compares this declared inventory with the groups actually present before selecting the frozen five worlds from each 100-world development or 250-world confirmation small-graph group. It rejects missing, extra, malformed, wrong-partition and wrong-count groups.

For all routes, the world JSONL must be the complete, independently audited input scope for the declared run partition(s); its exact hash and corresponding audit report hash must be recorded in the run manifest. H2 groups are explicit because their expected sample schedule otherwise depends on an input inventory that cannot reveal an entirely absent group. This interface does not authorize data access.

## H / T / D / C / U

- **H:** Explicitly declaring H2 seed/partition groups lets independent replay detect an omitted entire sample frame as well as missing sampled predictions.
- **T:** Run the data-free mechanics suite including C/D with a declared H2 group absent from the supplied world inventory.
- **D:** Replay must fail with a named group-inventory error; existing multi-route and overlapping-Q mechanics must continue to pass.
- **C:** The declared expected group list and complete-input claim still depend on a frozen run manifest and passing independent dataset audit; a verifier cannot prove that a caller supplied every file.
- **U:** No task outcomes, statistical intervals, efficiency or historical-cause claim follows. H1/H2/H3 remain NOT_RUN.

## Status

Implementation and mechanics evidence are archived under `results/controlled_property_prediction_replay_mechanics_20261208_r3/`. Registered data remain gated on integrated execution, statistical adjudication and source review.
