# Controlled property-inheritance Amendment 013: independent timing replay and authorization binding

Registered 2026-12-08 before registered data generation or scoring. This amendment implements the already frozen Amendment 010 timing record boundary and hardens Amendment 012's development-to-confirmation authorization link. It changes no hypotheses, task data, sample counts, thresholds, or estimands.

## Timing replay record contract

One JSONL timing row is required for each `(world_id, route, cell)` group present in the independently replayed prediction file. Each row records `answer_count`, positive integer `elapsed_wall_ns` and `elapsed_cpu_ns`, and an exact per-route `components_ns` inventory. The required components are A: raw parse, lexical graph, query, answer decode; B: tokenization, encoder, head decode, graph compile, query, answer decode; C: ingestion, validation/compile, query serving, answer decode; D: tokenization, teacher inference, answer decode; E: graph index, query serving, answer decode; F: tokenization, lightweight encoder, head decode, graph compile, query, answer decode; G: feature build, MLP inference, answer decode; O: oracle graph, query, answer decode. Component sum must equal wall duration. Record coverage and rates are descriptive; the verifier does not remeasure performance or calculate confidence intervals.

The verifier binds world, prediction and timing-file hashes in its report, checks one-to-one group coverage and expected answer counts, then exposes per-world durations and per-route/cell aggregate throughput. Paired seed/world bootstrap remains the responsibility of the independent statistics adjudicator under Amendments 009–010.

## Confirmation authorization integrity

The confirmation manifest's artifact inventory must include the exact same authorization report referenced by its `development_authorization` field. Its bytes and hash are verified through both references. The report itself must bind the full development manifest hash and run ID. This closes the earlier gap where the development manifest was bound but the authorization report could be replaced independently.

The source-audit report is also a mandatory development-manifest artifact. The verifier checks its `PASS` status and exact commit binding; the gate finalizer reads this manifest-bound report instead of accepting a free-standing path.

## H / T / D / C / U

- **H:** Raw timing records can be independently checked for complete prediction-group pairing and faithful component totals; confirmation authorization cannot be detached from its report or development manifest.
- **T:** Temporary E/G records pass; component-sum, missing-row and duplicate-row mutations fail. Confirmation fixtures reject altered authorization while the confirmation manifest binds its updated artifact inventory.
- **D:** All frozen mechanics cases pass; production timing results must later reproduce from raw records, and gate outputs remain lane-specific.
- **C:** A timer can faithfully log the wrong implementation path, and a synthetically fabricated source-audit report can look valid unless reviewed independently. Source audit, raw replay and environment audit remain required.
- **U:** No model, registered world or task outcome was generated. Bootstrap intervals are not computed by this verifier. Integrated end-to-end runner remains unfinished; H1/H2/H3 remain `NOT_RUN`.
