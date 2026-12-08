# R80 ALARM/alarm0 candidate-source posterior replay — attempt 002

**Status:** `EXPLORATORY_CANDIDATE_SOURCE_REPLAY`; conditional exact-source replay fails 4 of 18 official fit answers. Source identity remains unconfirmed. No held-out data or model training.

## Hypothesis and decision

- **H:** If BNMA Alarm record 79 is the exact BN behind QUITE `alarm0`, exact enumeration of its parent-closed seven-node set should reproduce the 18 archived official fit QE labels under QUITE's pinned metric.
- **T:** Use only the downloaded, explicitly licensed BNMA DNE, the hash-bound existing 583-row QUITE fit artifact, and the pinned official `alarm0.json` fit answers. Enumerate all 3×4×2×4×3×2×4 assignments, condition on each target's evidence, and query its event.
- **D:** Conditional candidate-source reproduction would pass at 18/18 using `math.isclose(rel_tol=1e-4, abs_tol=0)` for numeric values and exact `-1` sentinel for inconsistent evidence. Fewer than 18 is a conditional failure. Overall source identity is `UNCERTAIN` absent an authoritative per-subnetwork map.
- **C:** The BNMA network may be a close but different source version; QUITE may have altered CPT entries or manually corrected labels; the candidate source mapping itself could be wrong.
- **U:** The original source-to-subnetwork mapping and construction/answer-generation artifacts remain unavailable. This source candidate shares exact topology and 146/150 CPT cells but differs in four entries.

## Results

- Source candidate: **14/18** fit answers match the official tolerance (0.7778). No invalid-evidence labels occur in this ALARM group.
- The four misses are QE indices 2, 7, 10, and 15. Indices 7, 10, and 15 change with the differing `MINVOLSET` prior; index 2 remains discrepant.
- A clearly post-hoc sensitivity check replacing only the candidate `MINVOLSET` root prior with the already visible fit target prior yields **17/18** matches. This does not validate the candidate identity, establish cause, or modify any archived target. It localizes three answer differences to the prior mismatch under this candidate model.
- The remaining QE2 difference is also present in the independently replayed fit ProbLog route (fit execution 0.246688832 vs official answer 0.2486338). The source candidate's value is 0.246688832. Thus the printed fit target and the candidate source agree for this query output, while the stored gold label remains discrepant; this does not identify why the answer label differs.

This is exploratory and fit-only. The sensitivity operation was chosen after observing the mismatches; it is not a confirmatory causal test. No H1/H2/H3, architecture performance, efficiency, or historical failure-cause result is claimed.

## Reproduction and sources

The result script checks exact SHA-256s for all inputs and writes the complete row-level output:

```bash
python scripts/replay_quite_alarm0_bnma_candidate_qes.py \
  --dne-file /path/to/bnma_alarm79.dne \
  --official-json /path/to/alarm0.json \
  --fit-jsonl results/r80_quite_h1_schema_archive_20261206_r2/train.jsonl \
  --output /tmp/alarm0_candidate_qe_replay.json
```

Sources: BNMA [record 79](https://www.abnms.org/bn/79), explicitly `CC-BY-SA` with CC BY-SA 3.0 link; QUITE official corpus commit `2d5197b867452da937ab9cd44091ec962da8a0b4`, corpus CC BY 4.0. The source asset SHA is in the row-level output and [structural attempt 001](../r80_alarm0_bnma_candidate_20261208_attempt001/source_metadata.json). The raw BNMA DNE and raw QUITE JSON are not redistributed here.

The row-level output includes BNMA-derived probability values under the cited source license; attribution must be retained. QUITE values remain attributable to the official corpus under its CC BY 4.0 terms.

Executed with Python 3.12.14 on x86_64, using IEEE 754 double-precision enumeration. No GPU or external model/API was used; this is not a runtime/efficiency benchmark.
