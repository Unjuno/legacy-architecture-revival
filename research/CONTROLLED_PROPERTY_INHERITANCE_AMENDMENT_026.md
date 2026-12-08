# Controlled property-inheritance Amendment 026: warm-up record boundary

Registered 2026-12-08 before registered data generation or model outcomes. This is an output-recording clarification for profile-only warm-ups; registered scoring, the warm-up workload, cost accounting, estimands, thresholds, and confirmation rules are unchanged.

## H / T / D / C / U

- **H:** Profile-only warm-ups can be accounted for without retaining their per-query timing records or outputs in route reports.
- **T:** Run the already frozen profile-seed 909091 warm-ups, discard prediction/extraction/timing payloads after measuring them, and retain only per-route/scale aggregate wall time, process CPU time, and discarded row/group counts.
- **D:** Route reports contain the aggregate warm-up fields and integer counts, not arrays of profile-world prediction, extraction, or timing rows. Registered output files remain derived exclusively from registered evaluation worlds.
- **C:** Aggregate warm-up durations are single observations and are descriptive overhead records, not stable latency estimates or scored inference performance.
- **U:** The production runner remains unrun. This change does not establish task performance or efficiency.

## Reason

The first route implementation named per-query warm-up timing arrays `timing_groups_discarded` but retained the arrays in each child `runner_report.json`. Although they never entered the scored combined timing file, preserving the raw records conflicted with the stated discard boundary and made the reports needlessly large. The route runners now retain only duration/CPU aggregates and discarded counts. See [Implementation Audit 023](CONTROLLED_PROPERTY_INHERITANCE_IMPLEMENTATION_AUDIT_023.md).

Overall objective ACTIVE / NOT COMPLETE.
