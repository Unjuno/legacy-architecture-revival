# R69 confirmation data

All 12 preregistered program × query-count splits were generated from the independent confirmation PCG64 seeds (`program_seed * 100 + 93`) and independently audited before any route was scored. Each split contains 600 fresh clusters, fixed 62 entities and 132 directed base edges, and exactly Q/8 positive and Q/8 negative queries for each derived relation. Every audit reports PASS with zero errors; each positive pool had at least 32 candidates even at Q=256. The confirmation graphs use IDs distinct from development and R68 data.

Data and audit hashes are in `CONFIRMATION_DATA_SHA256SUMS.txt`. No confirmation predictions, timing, bootstrap or memory measurements existed when this data archive was committed. The R68 tables/checkpoints remain hash-pinned and unfitted.
