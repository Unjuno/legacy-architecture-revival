# R75 preregistration amendment 003 — candidate-collision endpoint

Registered 2026-12-06 before creating or evaluating a new R75 candidate text and before generating any R75 data or model outputs. Status: **PREREGISTERED / PRE-DATA**. This amendment clarifies the interpretation of the already-registered endpoint using Norvig (1989); it does not change hypotheses, source relation types, sample totals, models, seeds, thresholds, bootstrap, split allocation, or cost boundary in Amendments 001/002.

## H / T / D / C / U

- **H1:** Unchanged: with the path recognizer and query/evaluation mechanism fixed, a learned text-to-edge representation may improve held-out-lineage target accuracy over the frozen source-derived parser A. The claim is limited to the registered synthetic task.
- **T:** The scored target is a **Table 3 candidate-collision target**. A positive requires both independently validated path halves, Elaboration `I D* S C D*` and Filler `F^- S^- I D*`, to reach the same designated concept from two distinct registered origins. A negative includes a missing half, a path with an incorrect primitive/direction, or valid halves that terminate at different concepts, according to the frozen query stratum. The independent relational oracle computes this label separately from the text renderer and marker-state implementation.
- **D:** All numerical gates in Amendments 001/002 remain unchanged. Wherever those amendments say “Concretion target accuracy,” interpret the endpoint as exact candidate-collision target accuracy under the definition above. O=100% means the fixed recognizer/collision proposer matches the independent oracle on this endpoint. This does not score whether a proposed inference should be accepted.
- **C:** An explicit collision can still be implausible, contradicted, redundant, or lower-ranked than another suggestion. Primitive-edge annotations can also be semantically wrong even when the path computation is correct. The benchmark is synthetic and project-authored.
- **U:** The study does not test Norvig's suggestion ranking/evaluation agenda, plausibility, conflict resolution, anti-promiscuity policy, successful construction of accepted inferences, open-domain story understanding, or full FAUSTUS/KODIAK. No historical-cause or broad reasoning claim follows.

## Source basis and endpoint boundary

Norvig (1989), §2, printed pp. 574–575, separates finding direct connections and suggesting inferences from evaluating the suggestions for plausibility and contradiction. Section 8.2, p. 601, describes the finite-state marker recognizer and useful path collisions. Section 8.3, pp. 601–603, describes antipromiscuity restrictions. Section 9, beginning p. 603, describes agenda suggestions that can succeed, fail, or defer. See the [source-scope audit](R75_SOURCE_SCOPE_AUDIT_20261206.md) and primary source crosswalk.

The R75 runtime is the repository's partial path recognizer and candidate-collision proposer. It is not the full agenda evaluator. Table 3 lists both Concretion and Relation Concretion for the same Elaboration/Filler path pair, and the registered target-membership metric does not distinguish or rank those suggestions. The fixed query suffix “as Concretion?” is legacy shorthand for this shared path-pair candidate target; it is not a classification of which suggestion class is correct. Public result text must say candidate-collision target accuracy; it must not call these accepted-inference accuracy or Concretion quality.

## Data and status boundary

No R75 corpus rows, model outputs, or evaluation data existed at registration. The v1 and v2–v7 registries and all their wording diagnostics remain historical design artifacts; they are not to be reused as held-out confirmation material for a future candidate. A new candidate must be built and reviewed under this amendment before any data generation. H2 and H3 remain `NOT_RUN`; the overall Legacy Architecture Revival objective remains **ACTIVE**.
