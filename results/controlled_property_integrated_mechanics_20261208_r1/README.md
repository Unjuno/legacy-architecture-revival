# Integrated controlled-property mechanics bundle r1

Status: `PASS_MECHANICS_ONLY`; registered H1/H2/H3: `NOT_RUN`.

The first shared-input orchestration run connected A/B/C/D/E/G/O and independently replayed their combined artifacts. It used only temporary synthetic train/development worlds and the pinned public MiniLM and FLAN-T5 checkpoints. No confirmation data were generated or opened; no paid API or external compute was used.

## Fixture and coverage

- Seed: 11.
- Fit: one generated train world at each scale (2 total).
- Evaluation: 100 generated 16-entity development worlds plus one 64-entity development world (101 total).
- H2's frozen sampler selects five of the 100 small worlds.
- Routes: A/B, C/D, E/G, and oracle O. F is omitted because Amendment 015 excludes it until its model/input/training path is frozen.
- Bundle output: 9,564 prediction rows, 7,493 raw extraction records, and 939 route/world/cell timing groups.

## Independent replay

Prediction replay: `PASS`, all 9,564 expected route/cell/query rows present and raw D output aligned. Extraction replay: `PASS`; A/B/C/O raw scopes and parse results independently checked. Timing replay: `PASS`, all 939 component sums and route-cell records valid. All reports have empty integrity errors.

Exploratory scores on this undersized mechanics fixture:

| Route | Correct | Total | Notes |
|---|---:|---:|---|
| A | 0 | 1,664 | Train-template parser on held-out paraphrases |
| B | 0 | 1,664 | BIO head fitted from one world / 120 facts |
| C | 0 | 105 | 0/120 extraction triples parsed |
| D | 0 | 105 | All 15 raw output groups malformed under frozen parser |
| E | 2,181 | 2,181 | Exact graph supplied |
| G | 254 | 2,181 | One train world per scale |
| O | 1,664 | 1,664 | Direct gold annotation input; diagnostic upper bound |

These are not H1/H2/H3 outcomes. The poor scores are consistent with the deliberately tiny training fixture, held-out wording, strict output serialization, and model behavior. They establish neither historical cause nor essential architecture limits. Timing values remain archived in `timing_replay.json`, but this one-host run is not an architecture comparison: it has one seed, different compute backends, weak/incommensurate quality, and does not include offline cost for all routes in each serving figure.

## Reproduction

From the repository root, with public pinned checkpoints available through the Hugging Face cache/network:

```bash
python scripts/mechanics_controlled_property_integrated_bundle.py \
  --output-dir results/controlled_property_integrated_mechanics_20261208_r1/reproduction
```

Optional `--minilm-dir` and `--flan-dir` arguments select already downloaded exact snapshots. The harness refuses a nonempty output directory and always passes `--mode mechanics-only`. It stores route stdout/stderr, input worlds, route reports, merged raw artifacts, independent replay reports, and hashes. All `attempt001` files are preserved and covered by `SHA256SUMS`.

See [Implementation Audit 017](../../research/CONTROLLED_PROPERTY_INHERITANCE_IMPLEMENTATION_AUDIT_017.md). The next requirement is a true production runner with complete schema-v2 manifest/audit/statistics/finalizer integration, followed by the complete five-seed temporary budget gate. Overall goal ACTIVE / NOT COMPLETE.
