# R69 confirmation data and scored results

All 12 preregistered program × query-count splits were generated from independent confirmation PCG64 seeds (`program_seed * 100 + 93`) and independently audited before any route was scored. Each split contains 600 fresh clusters, fixed 62 entities and 132 directed base edges, and exactly Q/8 positive and Q/8 negative queries for each derived relation. Every audit reports PASS with zero errors; each positive pool had at least 32 candidates at Q=256. The confirmation graphs use IDs distinct from development and R68 data.

The confirmation was then scored once per registered cell. Both routes scored 100% throughout. The paired speed gate fails at Q=8 and Q=32 and passes all nine seed cells at Q=128 and Q=256; the overall R69 family status is `MIXED`, lowest passing Q=128. All prediction replays, bootstrap replays and route memory checks pass. See [`REPORT.md`](../REPORT.md) and [`family_adjudication.json`](family_adjudication.json).

Confirmation data and audit hashes are in `CONFIRMATION_DATA_SHA256SUMS.txt`; all scored outputs and worker measurements are covered by `RESULTS_SHA256SUMS.txt`. The archived data commit predates scoring; no data were regenerated or altered after scoring.
