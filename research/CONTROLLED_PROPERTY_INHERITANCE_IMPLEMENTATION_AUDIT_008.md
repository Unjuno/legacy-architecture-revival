# Controlled property-inheritance implementation audit 008: timing replay and development gates

Date: 2026-12-08. Scope: implementation and temporary synthetic fixtures only. No registered data or model outcome was opened.

## Timing replay

`scripts/verify_controlled_property_timings.py` independently groups saved predictions by world, route and Q cell and requires exactly one raw timing record for each group. It checks route-specific component inventories, positive durations, declared answer counts, and exact component-to-wall-time sums. It reports per-world rows and descriptive aggregate throughput, binds world/prediction/timing input hashes, and reports route coverage. It explicitly does not remeasure execution or compute paired confidence intervals.

The four-case temporary fixture passes a valid paired E/G timing bundle and rejects component-sum mutation, missing timing and duplicate timing. This is a verifier-mechanics result only.

## Development gate finalizer

`scripts/finalize_controlled_property_gates.py` first requires a passing run manifest, then reads the independently replayed prediction and timing summaries, dataset audit and separate source audit. The source audit is now a required hash-bound manifest artifact, and its `PASS` report must name the same commit as the run. The finalizer computes five-seed B/D development accuracies from prediction-replay strata and applies the existing lane-specific policy. H3 requires its six registered E/G scale-by-Q cells in both prediction and timing replay. The final authorization binds the development manifest digest and run ID, so a confirmation manifest can later verify provenance recursively.

The three mechanics cases verify seed-metric extraction, lane-specific outcomes (an H1 adequacy failure does not prevent eligible H2/H3), and global integrity blocking. These tests exercise policy wiring, not the manifest I/O path on a real run.

## Confirmation link hardening

Source audit of Amendment 012 found that a confirmation manifest referenced an authorization report without including that report in the artifact inventory. Amendment 013 now requires both references to resolve to the same verified path and hash. A synthetic test mutates the authorization's development-manifest digest while keeping the confirmation inventory internally updated and confirms rejection for the intended cross-link mismatch.

## Limits

The registered integrated training/inference runner remains missing. No production timing rows exist; actual runner instrumentation must match the frozen component inventory. Timing rates in the replay report are descriptive and are not gate evidence without the preregistered paired bootstrap in the production adjudicator. The source-audit report is an explicit independent input; this program checks its status and commit identity, not the auditor's identity or independence. No H1/H2/H3 result or architecture-efficiency claim follows.

## H / T / D / C / U

- **H:** Timings and development gate inputs can be bound and checked independently before confirmation access.
- **T:** Temporary mutation and policy fixtures exercise timing replay, seed accuracy extraction, lane independence, global blocks and authorization cross-linking.
- **D:** All current mechanics fixtures pass; real data remain gated until integrated route execution and source audits exist.
- **C:** Correct replay can preserve invalid original measurements or consistently false upstream reports; host/backend validity still needs review.
- **U:** No registered scores or timings exist; bootstrap intervals and end-to-end runner audit are outstanding.
