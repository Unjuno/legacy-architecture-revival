# R101 teacher depth-adequacy pilot 002 — Amendment 010

Registered before task rows, labels, fitting, or scoring. This fixes a deterministic-construction mismatch found during source audit and strengthens the independent PCG64 audit. It does not change hypotheses, data seeds, target semantics, model, metrics, or acceptance gates.

## Seeded graph replay

The independent mechanics auditor now reconstructs each registered graph and probe from its frozen PCG64 seed and draw order, then compares the complete edge list and audit sidecar. Input generation is rejected if the fit/development graph differs from its data seed. The scorer and data-free smoke also audit all 64 ordered-pair probes per program against Amendment 004/005 probe seeds and draw consumption.

## Probe node order correction

Amendment 005 assigns the next three nodes from the seeded permutation directly to the probe path. The prior implementation sorted those node IDs before rebuilding the path, changing the frozen mapping in 159 of the 192 registered in-memory probe fixtures. No task rows, labels, models, or scores had been generated. The probe builder now recovers and preserves the original directed path order from its temporary two-edge component. The data-free smoke uses the registered probe seeds and requires exact independent PCG64 reconstruction for every probe.

This amendment authorizes no task-data generation by itself. The corrected code, protocol, and smoke must be committed, frozen, and independently reviewed on the exact same commit before the review-attestation gate can pass.
