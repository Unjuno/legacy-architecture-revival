# Remaining-path resource profile — attempt004

**Raw attempt status: `PASS_REMAINING_PATHS_PROFILE_ONLY`; current interpretation: PARTIAL, superseded by the partition-specific bootstrap audit.** See [`INTERPRETATION_ADDENDUM.md`](INTERPRETATION_ADDENDUM.md) and Amendment 007B. The raw report remains unchanged. The frozen CPU resource profile now covers the measured generator/auditor, model inference/fit components, strict parsing, BIO decoding, graph construction, marker execution, H3 query inference shapes, independent integrity replay, and 10,000-draw hierarchical bootstrap with percentile extraction. The overall task-quality gate remains closed; H1/H2/H3 are still `NOT_RUN`.

## H / T / D / C / U

- **H:** The complete amended five-seed study resource workload fits the CPU/RSS cap.
- **T:** Attempt004 ran the Amendment 007/007A profile on profile-only seed 909091, with 700 development/confirmation worlds; it decoded 42,000 facts, sampled 10 small KBs for H2 parsers, ran H3 over 35,700 query-cell rows, independently replayed synthetic route outputs, and computed 10,000 hierarchical paired bootstrap replicates plus percentile bounds for world and KB clusters.
- **D:** Per-seed profile paths pass all expected route/query/replay counts. Total projected process CPU including the 1.5× margin is <21,600 seconds; peak RSS is <12 GiB.
- **C:** The profile seed is one realization; BIO labels are oracle-aligned, valid parser outputs are synthetic, and MLP heads are random/untrained. Prior model timing profiles and 1.5× margin cover CPU/workload variation but do not establish model quality.
- **U:** No model accuracy, teacher adequacy, H1/H2/H3 outcome, production attention removal, energy use, or historical-cause claim.

## Measurements

| Path | Process CPU (one profile seed) |
|---|---:|
| BIO decode, graph/query parse, marker, integrity record generation | 0.552 s |
| Affine BIO head, max 64 tokens × 42,000 sentences, batch 256 | 1.723 s |
| H2 direct/extraction parsers + marker, 10 KBs / 420 route queries | 0.010 s |
| H3 graph/features + marker, 35,700 queries | 0.068 s |
| H3 MLP inference, batch one | 2.366 s |
| H3 MLP inference, Q-batched | 0.506 s |
| Independent replay, 64,120 rows | 0.919 child CPU s |
| 10,000 hierarchical bootstrap draws + percentile extraction | 0.237 s |

All parser/decoder route mechanics passed on synthetic valid-format inputs, replay passed, and both bootstrap paths emitted 10,000 draws and computed 2.5%/97.5% percentile bounds. Numeric intervals are not reported because their inputs were dummy random outcomes. Peak process RSS was 337,768 KiB. Full raw phase details and source hashes are in `profile.json`.

## Budget accounting

Attempt004 measured components on one profile seed project to 33.614 CPU-s over five seeds. Attempt006 generator/audit profile projects to 40.637 CPU-s over five seeds. Attempt002/003 measured components contribute 11577.400 CPU-s. Conservatively reserve the entire earlier pinned-model resource preflight cost, 27.883 CPU-s, once for model load/init and runtime overhead, even though some tiny forward work overlaps.

- Raw projected study subtotal including that reserve: **11679.533 CPU-s**.
- With the shared 1.5× margin: **17519.299 CPU-s**.
- CPU cap: **21,600 CPU-s**; remaining margin-adjusted headroom: **4080.701 CPU-s**.
- Maximum observed/profiled peak RSS: **774,460 KiB**, well below the 12 GiB cap.

This is a **resource-budget pass only**. The actual task runner/scorer still needs independent source review and implementation freeze before registered data can be generated. Synthetic BIO labels, valid outputs, and random MLP weights do not demonstrate quality.

## Reproduction

```sh
python scripts/profile_controlled_property_remaining_paths.py \
  --report results/controlled_property_inheritance_remaining_paths_profile_20261208_attempt004/profile.json
```

The output profile and exact runner/runtime/replay snapshots are checksum-bound. Attempts001 and 002 remain archived as mechanics failures; attempt003 remains archived as a partial profile because its harness omitted percentile extraction.
