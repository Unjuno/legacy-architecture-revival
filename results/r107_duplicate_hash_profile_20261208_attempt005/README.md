# R107 duplicate collection profile — attempt 005

**Status:** temporary mechanics profile, not registered data and not a resource pass. It tests a small mixed collection of exact duplicates and changed-label controls.

## H / T / D / C / U

- **H:** The role-colored WL prefilter plus exact VF2 identifies isomorphic records across split labels and rejects changed-label controls.
- **T:** Build 18 80-node sparse records from a hand-authored non-registered mechanics fixture: six base records, six deterministic node-relabelled copies, and six one-label controls. Repeat complete WL hashing and `duplicate_pairs` five times.
- **D:** WL buckets had sizes 12 and 6. The scanner returned 81 exact duplicate pairs, including 36 cross-split pairs. Median WL-only time was 30.742 ms; median complete scan time was 663.233 ms. No threshold was preregistered, so these are descriptive mechanics results only.
- **C:** The fixture family is deliberately repetitive; one-edge label changes may be WL-distinguishable here. Random non-isomorphic records can create different bucket occupancies and VF2 work.
- **U:** Only 18 sparse hand-fixture records, one host/software stack, five repeats, no realistic random topology, no 500-record split, and no dense records. NetworkX 3.7 emits its directed-WL version warning; exact VF2 remains the decision check.

The 153 unfiltered pairs are a combinatorial count; the 81 reported duplicates include within-base/relabelled relationships and cross-split copies. The result does not estimate corpus duplicate prevalence or full runtime. No labels/models/task outcomes were created. Source is snapshotted under `source/` and hash-bound in `SOURCE_SNAPSHOT_SHA256SUMS`.

## Reproduction

```bash
python scripts/profile_r107_duplicate_collection.py --output /tmp/r107-duplicate-profile.json
```

The command refuses to overwrite an existing report. Follow-up work should add fresh non-isomorphic temporary topologies, dense graphs, larger batches, and a complete generation-plus-audit budget before registered data is considered.
