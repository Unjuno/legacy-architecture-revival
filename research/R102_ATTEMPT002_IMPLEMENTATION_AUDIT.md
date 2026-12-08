# R102 attempt 002 implementation and pre-data audit

Date: 2026-12-08. Status: **DATA-FREE MECHANICS PASS; STATIC IMPLEMENTATION AUDIT COMPLETED; REVISED SOURCE FREEZE PENDING.** No benchmark data or model was generated for attempt 002 during this audit.

## Registered question and boundary

Attempt 002 asks whether fit-only cumulative prefix supervision improves a fixed 16-unit recurrent GNN's ability to reproduce exact M0 Table-2 path closures, while separately testing whether the learned route is at least twice as fast on the primary cells without exceeding M0 process RSS. E is endpoint-only supervision and P is prefix supervision; both share the same parameters, initialization seeds, final full-closure target, serving route and output. This remains synthetic H3 candidate screening. It does not test raw text/knowledge acquisition (H1), transfer into a classical executor (H2), full FAUSTUS agenda semantics, or why historical systems failed.

## Source and protocol audit

Reviewed the fresh generator, split manifests, sidecar separation, fit-only labeler, independent data verifiers, trainer, route, confirmation runner, memory worker, scorer, and registered seed/cell/statistical definitions. The checks focus on target leakage, exact closure versus auxiliary horizon, pair identity, fit/development/confirmation separation, hash binding, target-free inference, full-route timing, bootstrap clustering, and gate order.

Two preregistration details were clarified before benchmark data existed. Amendment 001 treats K=8 and K=16 as separate candidate depths, selects only a depth that individually clears the registered dev thresholds, and adds cellwise H_aux intervals. The scorer's speed summary and bootstrap use only the four primary cells for H3; OOD cells are separately reported. Amendment 002 records the measured compute projection and updates the aggregate cap from 14,400 to 22,000 seconds before data generation.

A final source-freeze review found that the cap-exhaustion branch still performed post-fit development calibration and timing for the last model. That run path is now changed to save the last-best or initial checkpoint and skip all post-fit development work when time expires. Amendment 003 records the boundary behavior; the first freeze commit is retained and explicitly superseded. The data-free fixture now exercises an already-expired budget and checks that a checkpoint is preserved with no dev timing.

## Data-free evidence

- Prefix labels match an independently implemented regex-position BFS through steps 1–15 for all five Table-2 properties. Full M0 closure agrees on the fixture, including a 21-edge witness beyond the prefix horizon.
- E/P matched initialization and serving logits agree; node permutation and marker-origin ordering checks pass.
- Training and confirmation file-open guards reject prohibited confirmation/target paths in subprocess probes.
- Six generator fixtures satisfy the serving schema, marker/property balance, witness paths, and node-capacity constraints.
- Runtime projection including fit updates, per-epoch development passes, final development checks and repeated full-route development timing is 19,359.77 seconds with a 25% safety factor. The six-condition shape probe peak RSS is 1,460,796 KiB against a 16 GiB cgroup limit.
- Python compilation, archive SHA256 checks, and `git diff --check` pass. These checks do not substitute for executing the real-data runner.

## Remaining gates and risk

The data-free profile is close enough to the amended 22,000-second cap that actual early stopping and measured aggregate wall time must be watched; the trainer preserves partial outputs and refuses confirmation after budget exhaustion. The cgroup showed four-CPU quota and 16 GiB memory; the experiment is configured for deterministic one-thread CPU and consumes no external compute or paid API. The isolated profile-process RSS is not an M0-versus-GNN memory result. Guards are software process checks, not OS sandboxing. Confirmation remains sealed until the completed dev screen and hashes pass the frozen gate.

Next: finalize exact code and protocol hashes, commit a source freeze, verify the frozen commit, then generate and independently audit fresh attempt-002 inputs. If any source changes after freeze, rebuild the freeze before data generation. Overall Legacy Architecture Revival goal remains ACTIVE.
