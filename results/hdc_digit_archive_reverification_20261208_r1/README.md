# R0 HDC archive re-verification, r1

Date: 2026-12-08. This is a fresh read-only verification of already archived R0 digits outputs, not a new model run, data split, or performance measurement.

- `pilot_verifier.txt`: existing pilot bundle verifier; 21 method/seed rows, three seeds, 450 test cases and 9,450 predictions pass schema/consistency checks.
- `exact_reproduction_verifier.txt`: exact historical-to-run_02 comparison; all 21 method/seed rows and 9,450 clean predictions match.
- `run_01_checksum_check.txt`, `run_02_checksum_check.txt`, and `r57_archive_checksum_check.txt`: archived checksum manifests pass.

The fixed split remains 1,347 train / 450 test with seeds 11, 22, 33. The MLP remains more accurate, smaller and faster than the tested HDC routes in this task. The printed latency values are stored historical measurements, not measurements from this verification. No perturbed predictions, energy, or overall architecture advantage can be inferred. This strengthens artifact reproducibility only; it is not independent scientific replication.
