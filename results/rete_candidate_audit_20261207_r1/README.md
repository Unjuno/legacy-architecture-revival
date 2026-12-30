# R97 RETE source audit, r1

Date: 2026-12-07. Status: **DUPLICATE CANDIDATE SCREEN; superseded by R6/R6b. No new experiment.**

Primary source: Forgy (1982), “Rete: A Fast Algorithm for the Many Pattern/Many Object Pattern Match Problem,” *Artificial Intelligence* 19(1), 17–37, DOI 10.1016/0004-3702(82)90020-0. The paper describes retained alpha/beta matching state updated incrementally as working memory changes. Its original target is computing the conflict set of production instances, not full semantic inference. The author says use RETE when patterns are compilable, objects constant, and working memory changes relatively slowly; frequent wholesale changes can make retained-state maintenance inefficient. Section 5's own complexity table is analytic; empirical results are omitted and referred elsewhere. Historical claims are not project measurements.

Decision: `DUPLICATE_OF_R6_RETE_TREAT_STUDIES`. The project already implemented and preregistered RETE/TREAT-style updates, a stronger adaptive join baseline, locality/scale sweeps, independent exact-output verification, and runtime/state/RSS measurements. R6 failed its joint speed-memory criterion; R6b has conditional small-workload passes and large-workload memory failures. No new RETE experiment or model result was created in this R97 screen. See [research memo](../../research/R97_RETE_CANDIDATE_AUDIT.md). Overall objective remains ACTIVE.

R97 was a redundant candidate screen discovered after filing; see the existing [R6 plan](../../research/R6_RETE_TREAT_UPDATE_PLAN.md), [R6b plan](../../research/R6_RETE_TREAT_SWEEP_PLAN.md), and [R6b result](../rete_treat_update_sweep_20261204_r1/README.md).
