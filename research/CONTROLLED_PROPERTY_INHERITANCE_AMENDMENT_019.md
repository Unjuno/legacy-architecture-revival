# Controlled property-inheritance Amendment 019: scoped extraction replay for H2

Registered 2026-12-08 before implementing or running an H2 model route and before any registered task scoring. This amendment clarifies the extraction replay's expected route/world scope from the already frozen H2 sample; it does not change prompts, sample sizes, estimands, metrics, thresholds, or route behavior.

## H / T / D / C / U

- **H:** Independent extraction replay can validate route-specific output coverage while C is evaluated only on the preregistered H2 sample of five 16-entity KBs per seed/partition. Other extraction-bearing routes A/B/F/O retain their existing full-world scope; D/E/G do not emit raw fact extraction.
- **T:** Run a data-free mechanics fixture over one generated 100-world seed-11 development group. Supply synthetic graph strings only for the five sampler-selected C worlds; check exact scope acceptance, missing selected record rejection, and out-of-scope record rejection. Also run the schema-v2 manifest mechanics suite.
- **D:** PASS mechanics only if all three scope cases pass, the existing extraction replay mechanics pass, and the schema-v2 manifest fixtures pass with explicit extraction route inventory/hash linkage.
- **C:** The fixture's synthetic gold extraction strings test accounting only. It does not run FLAN, establish model quality, measure H2, or validate the prompt/output behavior.
- **U:** H2 C/D execution runner, registered model outputs, statistics, and development gate remain unimplemented/unrun. H1/H2/H3 remain unadjudicated.

## Frozen scope mapping

The extractor accepts the full evaluation-world file to validate its exact inventory, but C emits and is scored on only the five H2-sampled 16-entity worlds in each declared `seed:partition` group. The sample is computed with the frozen SHA-256/PCG64 rule and requires the full 100-world development or 250-world confirmation small-scale inventory in contiguous `world_index` order. Missing/extra groups, incomplete sample records, duplicate records, and C records for unsampled worlds fail integrity. C quality denominators include only the five selected worlds per seed. Route A/B/F/O outputs continue to cover every supplied evaluation world. Route D has predictions but no fact extractions.

The run manifest binds the full prediction route inventory and exact H2 group list in the extraction replay report, checks the extraction-bearing route inventory against its route list, and binds the replay hash in statistics as before. This fixes a compatibility gap between the Amendment 005 H2 workload and Amendment 016 raw-extraction provenance; it does not introduce a new data subset or permit post-outcome sample changes.
