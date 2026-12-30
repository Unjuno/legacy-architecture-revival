# Controlled property-inheritance Amendment 014: synchronize executable world counts

Registered 2026-12-08 before registered data generation. This amendment does **not** change the operative sample sizes. It reconciles the machine-readable study specification with the already registered count revision in Amendments 003 and 005.

## Audit finding

The preregistration's original `study_spec_001.json` listed 20,000 train, 2,000 development and 5,000 confirmation worlds per seed. Amendment 003 superseded those provisional values with 2,000/200/500; Amendment 005 changed only H2's selected KB sample and retained the revised world counts. However, the generator reads its default counts directly from `study_spec_001.json`. Thus a default invocation would create ten times the registered counts, even though profile-only scripts passed explicit count overrides. No registered partition had been generated, so no existing result or dataset was affected.

## Operative values

The synchronized `study_spec_001.json` now records exactly:

| Partition | Worlds per seed | Per scale |
|---|---:|---:|
| Train | 2,000 | 1,000 |
| Development | 200 | 100 |
| Confirmation | 500 | 250 |

All five seeds and the even scale split remain unchanged. The generator continues to prohibit confirmation output before a separate gate certificate; this amendment does not authorize generation of any registered partition.

## H / T / D / C / U

- **H:** Matching the generator's default counts to the frozen workload prevents accidental tenfold over-generation and budget overrun.
- **T:** Compare machine-readable counts with Amendments 003/005, and verify the generator obtains its default count from that file. Use only temporary mechanics fixtures; do not generate registered partitions.
- **D:** The configuration audit passes only when exact per-seed counts and half-per-scale divisibility match 2,000/200/500.
- **C:** A synchronized count table does not ensure the future runner requests every seed or preserves all rows; manifest-bound full-inventory checks remain required.
- **U:** This is configuration integrity, not H1/H2/H3 evidence, task performance, budget execution, or historical-cause evidence. The integrated model runner and data gate remain incomplete.
