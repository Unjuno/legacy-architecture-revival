# R107 exhaustive witness-pair length mechanics

Status: **`PASS_ALL_WITNESS_PAIR_LENGTHS`; mechanics only.** The runner uses pure path-emission fixtures only. It does not call `generate_record`, sample RNG, use graph identities, insert noise, or create a dataset row.

## H / T / D / C / U

- **H:** For every supported `{0,1,2}` D* length assignment across each of the five Table-3 witness pairings, the path emitter produces the independently hand-emitted edge list, both recognizers agree on all accepted property halves, and every required Table-3 candidate output is present.
- **T:** Exhaustively enumerate each two-path pairing's D* slots. Place both paths in an 80-node role layout with distinct origins/interiors and a shared designated target. Compare the production pure path-emitter helper with a separate direct edge-construction routine, then compare the closure auditor with the regex-position oracle.
- **D:** All 171 assignments pass: Elaboration+Elaboration 81; Elaboration+Ref 27; Ref+Ref 9; Constraint+View 27; Elaboration+Filler 27. The maximum simultaneous interior-node requirement in a pair is 12. No mismatches or missing planted proposals occurred.
- **C:** This tests each pairing in isolation without distractor/noise edges. The implementations and fixture share the written source-derived property and class specification. A shared transcription error is not detected; no acceptance/agenda semantics are tested.
- **U:** This does not run full record generation, test noise interaction, verify manifests/RNG/permutation, establish large-collection duplicate behavior, or measure any model/performance outcome. The 80-node layout is only a fixture, not an R107 observation.

## Reproduction

From repository root run:

```bash
python scripts/check_r107_witness_pair_space.py
```

Full per-pair counts, code hashes, and target commit are in `witness_pair_space.json`. The core generator, auditor, and oracle hashes match the exact-commit review inventory in [packet 002](../../research/R107_SOURCE_REVIEW_PACKET_002.md); this runner is a supplemental mechanics audit added after that frozen review target.

Overall goal remains **ACTIVE / NOT COMPLETE**; R107 remains unregistered and generation remains disabled.
