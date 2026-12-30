# Remaining-path resource profile — attempt005

**Outcome: `PASS_REMAINING_PATHS_PROFILE_ONLY`.** This closes the resource estimate for the frozen synthetic study workload, not its task-quality gate. No registered experiment data, labels, pretrained weights, or teacher outputs were accessed; H1/H2/H3 task outcomes remain `NOT_RUN`.

## H / T / D / C / U

- **H:** The full five-seed workload can fit the 21,600 process-CPU-second / 12-GiB budget after a 1.5× margin.
- **T:** On nonregistered profile seed 909091, execute the amended dev/confirmation-size synthetic workloads. Profile strict BIO decoding and typed graph construction; H1 marker and query parsing; H2 direct/extraction parsing and graph reuse at Q=1/4/16 on the five-KB-per-partition sample; H3 oracle graph/features, marker, and random untrained MLP inference at batch one and Q-batched across 16/64 scales; independent integrity replay; and separate 10,000-draw hierarchical paired bootstraps for development and confirmation, with all fixed endpoints vectorized per resample.
- **D:** All expected counts and output-integrity replay pass, all four bootstrap paths emit 10,000 draws and percentile bounds, and the full projected budget with a shared 1.5× margin stays under 21,600 CPU-seconds with peak RSS <12 GiB.
- **C:** Oracle-aligned BIO tags and valid synthetic parser inputs time code paths, not extraction quality. Random untrained MLPs estimate architecture-shaped inference work, not trained H3 behavior. The nonregistered single seed does not estimate runtime variance across seeds.
- **U:** No task accuracy, teacher adequacy, H1/H2/H3 success, attention-free end-to-end quality/speed advantage, energy, or historical failure cause.

## Measurements

| Path | Process CPU for one profile seed |
|---|---:|
| H1 BIO decode, graph build, query parse and marker | 0.513 s |
| H1 affine head at max length 64, 42,000 facts, batch 256 | 1.809 s |
| H2 strict direct/extraction parse + marker, 10 KBs | 0.011 s |
| H3 oracle graph/features + marker, 35,700 query rows | 0.064 s |
| H3 MLP, batch-one / Q-batched | 2.267 / 0.491 s |
| Independent replay, 64,120 integrity records | 0.846 child CPU s |
| Four partition-specific bootstrap workloads | 1.257 s |

The profile read 700 worlds, decoded 42,000 facts, processed 420 H2 parser/marker query rows, ran 35,700 H3 query-cell rows, and integrity-replayed 64,120 route records. H1/H3 bootstrap had seven paired endpoints per partition; H2 had three Q endpoints per partition. Percentile outputs from random dummy outcomes are checksum-only and have no inferential meaning. Peak RSS was 337,800 KiB. Prior pinned-model profile peak RSS was 774,460 KiB. The H1 float16 token-cache estimate is 1,128,192,000 bytes (about 1.05 GiB/seed); adding it conservatively to the largest isolated model RSS yields about 1.79 GiB, still below 12 GiB. This is an additive estimate, not a simultaneous peak measurement.

## Budget accounting

- Attempt002/003 measured components: 11577.400 CPU-s.
- Five-seed generator/auditor projection: 40.637 CPU-s.
- Five-seed omitted-path profile projection: 37.852 CPU-s.
- Conservative one-time model-preflight reserve: 27.883 CPU-s.
- Projected raw subtotal: **11683.771 CPU-s**.
- With 1.5× margin: **17525.657 CPU-s** (cap 21,600; headroom 4074.343).
- Maximum observed/profiled RSS: **774,460 KiB** (cap 12 GiB).

This is `PASS_PROFILE_ONLY`, a resource-budget finding. The registered-data gate remains closed until complete H1/H2/H3 fit, inference, scoring, and independent replay runners are frozen and source-audited. The small H2 sample is fixed; if eventual confidence intervals cannot decide the gates, H2 must remain `UNCERTAIN` without post-outcome sample expansion.

## Reproduction

```sh
python scripts/profile_controlled_property_remaining_paths.py \
  --report results/controlled_property_inheritance_remaining_paths_profile_20261208_attempt005/profile.json
```

`profile.json` records the exact phase timings and source hashes. Generated synthetic files and route records were temporary and deleted. Attempts001/002 retain harness failures; attempts003/004 retain partial-profile interpretations and were not overwritten.
