# R82 low-compute H1 alternative resource decision

Date: 2026-12-26. Status: **`NOT_RUN_RESOURCE_LIMIT`; no task data generated.** This is the exact resource preflight for the separately registered [two-epoch design](R82_ORDER_INVARIANT_H1_LOW_COMPUTE_PREREGISTRATION_20261226.md). The previously registered five-epoch design and its pre-data stop remain unchanged.

## H / T / D / C / U

- **H:** The two-epoch, three-seed, A/B development screen is executable only if its exact-profile projection with the registered 15% margin is at most 32,000 process CPU-seconds.
- **T:** Run the frozen data-free profile from clean commit `73be1e644c29af8ae274f0d7ac235da620e28bb7`, using the exact pinned public model and eight training steps, followed by eight single-request tokenizer+generation profiles. Project 1,242 fit steps per route, six model/route runs, and 1,024 development QEs per route.
- **D:** Measured training was 25.387 CPU-s for eight steps (3.173 s/step); mean full-path query was 0.6279 CPU-s; model parameter storage 307,844,608 bytes; process peak RSS 2,425,088 KiB. Unmargined total projection: 28,225.6 CPU-s. With the frozen 1.15 multiplier: **32,459.5 CPU-s**, 459.5 above the cap. Classify as `NOT_RUN_RESOURCE_LIMIT`; stop before data generation.
- **C:** The estimate uses a short generic data-free profile and linear extrapolation. Actual task sequence lengths and decode lengths are unknown. The 15% margin and hard cap were fixed before profiling; the profile is not a full-run runtime result.
- **U:** One host and an eight-step profile do not establish model accuracy, H1, H2, H3, architecture efficiency, or historical cause. No actual task fit or evaluation occurred.

The exact CPU/runtime/model details and raw profile output are recorded in [attempt001](../results/r82_order_invariant_h1_low_compute_resource_preflight_20261226_attempt001/README.md). No task rows, labels, predictions, or prior R82 outputs were generated/accessed/repaired. No paid service or external compute was used.

## Next-step boundary

The full-fit two-epoch alternative is not executable under its preregistered cap. Any lower-data or lower-compute variant must be a separate protocol with an exact pre-data resource check; this disposition does not relax the cap or quality gates. Overall objective remains **ACTIVE / NOT COMPLETE**.
