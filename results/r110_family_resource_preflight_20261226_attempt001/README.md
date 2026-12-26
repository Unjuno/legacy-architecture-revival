# R110 pre-data grammar and resource preflight — attempt001

Status: **PASS_PRE_DATA_RESOURCE_AND_GRAMMAR_PREFLIGHT; NO TASK DATA GENERATED**.

## Checks

The direct experiment runner enumerated the planned four-state DFA grammar: 56,014 canonical minimal structures, with family counts by transition self-loops 0: 8,486; 1: 20,240; 2: 18,056; 3: 7,640; 4: 1,496; 5: 96; 6–8: 0. The acceptance table is 56,014 × 511 = 28,623,154 bytes. Repeated current-code mechanics profile measured catalog construction at 0.659 s and acceptance-table construction at 1.837 s. The independent verifier is syntactically valid and separately enumerates the same catalog.

A synthetic shape-only MLP probe used random binary inputs (4,096 × 1,022) and random outputs (4,096 × 36), with the registered architecture and 80 iterations. It used 7.923 process CPU-s and 141,420 KiB peak RSS on an Intel Xeon Platinum 8573C, Python 3.12.14, one thread. The expected convergence warning was retained because random labels are not a learnable task. This is a resource estimate only.

The registered limits of 1,800 CPU-s and 1 GiB peak RSS per phase are comfortably above this single-seed shape probe, while leaving room for catalogue construction, three seeds, candidate scoring and timing. Actual R110 task runtime remains unmeasured. No task data, R109 test rows, external API, pretrained model or GPU was used.

## Registered next steps

The protocol, runner, requirements and independent audit are committed before R110 train/development data generation. Generate train/development only; preserve the result and development gate. Test data can be generated only if the exact hash-bound gate authorizes it. See [protocol](../../research/R110_DFA_FAMILY_GENERALIZATION_PREREGISTRATION_20261226.md).

Re-run the catalog/resource check through the R110 runner or inspect `preflight.json`; source hashes are saved alongside it.
