# Preserved R70 lifecycle analysis attempt r1

Status: **SUPERSEDED / INVALID UNITS**. This attempt is preserved because it first revealed the missing extraction-time field. Its calculation used the R70 p50 latency, whose unit is one complete graph-cluster request containing Q queries, but labeled the break-even output as individual queries. Do not cite the r1 query counts as valid results.

The corrected r2 analysis explicitly reports graph-cluster workload requests and separately multiplies those counts by Q to show equivalent individual query answers. See the [authoritative r2 result](../r70_lifecycle_amortization_20261206_r2/README.md). No R70 inputs were changed or rescored as a result of this analysis correction.
