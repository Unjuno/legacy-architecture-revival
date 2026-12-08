# Controlled property-inheritance streaming aggregation mechanics, r1

The exact integrated-runner source used here is commit `2848c52`; its SHA-256 is recorded in `runner_source_sha256.txt`. Amendment 027's data-free check compares streaming concatenation with the prior canonical JSONL serialization, checks line counts and malformed final-line rejection, and measures Python-traced allocation for a generated 12 MiB synthetic file. It also checks the separate parent/child high-water RSS fields and the conservative sum formula.

Result: `PASS_MECHANICS_ONLY`. In this run, the synthetic 12 MiB-target fixture was streamed without decoded-row accumulation and used 2,106,582 bytes of traced Python allocations. Exact fixture size, row count, digest, RSS fields, and runtime environment are recorded in `mechanics_report.json`.

The reproduction script reruns the harness on the current source tree; use the recorded commit and source digest to reproduce the exact historical runner version. This is an I/O mechanics result only. It does not run the integrated runner, access registered worlds or model weights, profile full-route resident memory, or establish task quality or H1/H2/H3. The integrated runner still requires an exact-commit independent source audit and a complete temporary resource gate before registered data generation.

Reproduce with:

```sh
./results/controlled_property_streaming_aggregation_mechanics_20261208_r1/reproduce.sh
```
