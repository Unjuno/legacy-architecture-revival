# Controlled property-inheritance study — Amendment 001

Registered 2026-12-08 before generator freeze and before any data generation, model load, or scoring.

## Correction

The preregistration's initial resource/count paragraph said “four questions per world,” while the later fixed graph scales and generator manifest specify one query per entity (16 or 64 queries per world), with Q={1,4,16} or Q={1,16,64} cells drawn as unique subsets. This inconsistency was detected during data-free implementation review.

The operative design is **one query per entity in each world**. Query-count cells are subsets sampled without replacement from that world's complete entity query list using the separately seeded query-order permutation. Thus the initial counts are 20,000 train, 2,000 development and 5,000 confirmation worlds per seed, balanced across graph scales; they do not mean four total query rows per world. H2 uses Q={1,4,16} on 16-entity worlds. H3 uses Q={1,4,16} on 16-entity worlds and Q={1,16,64} on 64-entity worlds.

## Reason and consequences

The larger query inventory is required to evaluate query-density amortization and scale-specific H3 cells. It increases estimated teacher/MLP inference work relative to the initial count paragraph; it does not change hypotheses or quality/speed thresholds. No train, development, or confirmation data were generated, so this change is pre-outcome. The exact sample sizes remain provisional until the registered data-free budget profile; any reduction must be recorded here or in a later pre-data amendment before registered data generation.

The generator, oracle, and any later analysis must use this corrected interpretation. The frozen base preregistration remains preserved; no historical file was rewritten.
