# NatLog provider adapter amendment 005

Date: 2026-12-10. Filed before any WHiC/FraCaS payload access or real-data fit.

## Finding and prospective correction

Source audit found that the draft requested five independently seeded heads while the adapter used scikit-learn `lbfgs`, whose `random_state` is ignored. The existing NatLog synthetic projection used `lbfgs` too, so its five fits do not establish seed variation. This amendment replaces the registered B/C binary head solver with `saga`, which uses `random_state` for its stochastic row ordering. Keep regularization `C=1.0`, `tol=1e-4`, `max_iter=2000`; record iterations, convergence warnings, coefficient/prediction hashes, and seed-specific results. Use seeds 7301–7305. Do not change labels, representation, row eligibility, evaluation gates, or data splits.

Before any data access, rerun authored synthetic adapter checks and execute a 16,000-pair synthetic resource projection at the corrected solver/settings. Require five finite, converged fits within the 3,600-second phase cap. If any head fails to converge, the real-data H1 design remains gated until a new prospectively justified solver amendment; do not raise the iteration cap post hoc.

## H / T / D / C / U

- **H:** Stochastic solver seeds produce distinct but stable-enough coefficient/prediction artifacts on the fixed synthetic profiles, with all five heads converging within the resource cap.
- **T:** On fixed authored synthetic feature/text inputs and deterministic labels only, fit B/C heads at seeds 7301–7305. Independently hash fitted coefficients and predictions; run the selected WordNet cases and shared interface fixtures. No WHiC/FraCaS rows, WordNet examples, or MiniLM weights.
- **D:** `PASS_SEEDED_SYNTHETIC_RESOURCE_GATE` requires all five fits to converge before 2,000 iterations under 3,600s, finite outputs, exact data-free provider contracts, and at least two distinct coefficient hashes per arm. This is a readiness gate, not quality evidence.
- **C:** Optimizer-order variation is only one source of uncertainty and does not represent data sampling, prompt/model variation, or real-label uncertainty. A distinct hash is not necessarily meaningful prediction variance.
- **U:** No real-data convergence, H1, accuracy, calibration, coverage, H2/H3, deployment efficiency or historical-cause evidence.

The earlier `lbfgs` runs remain historical resource projections and are not retroactively described as independent seeds. Overall objective remains **ACTIVE / NOT COMPLETE**.
