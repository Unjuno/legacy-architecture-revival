# R69 development data

Development generation is complete for all three registered program seeds and Q ∈ {8, 32, 128, 256}. Each cell contains 300 fresh 62-entity, 132-edge graphs. The independent structural/semantic auditor reports PASS with zero errors for all 12 cells. Query pools have exactly Q/8 TRUE and Q/8 FALSE items per derived relation. Minimum positive-pool counts per cell are recorded in each `audit.json`; all exceed the Q=256 requirement of 32.

The two setup failures are retained under `attempt_001/` and `attempt_002/`; neither emitted data. Data and audit SHA256 values are listed in `DEVELOPMENT_SHA256SUMS.txt`. No route has been scored yet. Confirmation data remain ungenerated pending frozen development adequacy gates.
