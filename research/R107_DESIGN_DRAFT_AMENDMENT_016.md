# R107 design draft amendment 016: witness-pair path-emitter coverage

Status: **pre-data mechanics audit; no R107 graph records, labels, RNG outputs, or model outputs used.** This extends the previously archived single-path fixtures with exhaustive pairwise witness length assignments at the proposed 80-node layout.

## H / T / D / C / U

- **H:** For every Table-3 witness pairing and every supported D* length combination, the path emitter's fact orientation/endpoint construction agrees with a separate direct edge construction, the two path recognizers agree on accepted halves and candidate bits, and the planted outputs are present.
- **T:** Exhaustively enumerate the D* slots across both paths for all five pairings: 81 + 27 + 9 + 27 + 27 = 171 cases. Use distinct marker origins and interior nodes, one shared designated target, and an 80-node fixture. No noise edges or split identities are used.
- **D:** All 171 cases pass; maximum paired interior allocation is 12 nodes; zero emission, parity, or planted-output mismatches. Result status `PASS_ALL_WITNESS_PAIR_LENGTHS`; see the [raw result](../results/r107_witness_pair_space_20261208_r1/witness_pair_space.json).
- **C:** This is a mechanics-only check against the written contract. Shared path/Table-3 transcription means it cannot detect a source-interpretation mistake or establish accepted semantic inference. It does not include noise, record identity, or production random stream interactions.
- **U:** Full `generate_record` remains disabled and uncalled; no provenance manifest, node permutation, graph duplicate detection, dense/sparse graph output, GNN adequacy, H1/H2/H3, or historical cause was tested.

## Interpretation

This closes a bounded implementation-coverage gap: every supported length combination for each two-path planted witness was checked through the path-emission helper and both recognizers. It is stronger than the 27 single-path fixtures but still does not establish whole-record generator correctness. Keep the registered-data gate closed until independent review and full pre-data protocol freeze.

See the [reproduction script](../scripts/check_r107_witness_pair_space.py), [result report](../results/r107_witness_pair_space_20261208_r1/README.md), and [exact-commit source-review packet 002](R107_SOURCE_REVIEW_PACKET_002.md). Overall objective remains **ACTIVE / NOT COMPLETE**.
