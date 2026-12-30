# R101 separate mechanics engines — attempt 001

Date: 2026-12-07. Status: **PASS_MECHANICS_FIXTURES_AND_TINY_DOMAIN**. This is a data-free semantics/mechanics check; it is not a model, benchmark, or architecture-efficiency result.

## H / T / D / C / U

- **H:** For the frozen finite acyclic binary-rule fixtures and the declared tiny domain, C's forward worklist and O's all-round relational joins produce the same least closure as a literal all-entity-triples reference; G's goal-directed BFS matches every ground query. Closure behavior is monotone when one input fact is added.
- **T:** Run `python scripts/verify_r101_mechanics_engines.py --output <new-output-path>`. The script compares separate C, G, and O modules against the literal-round reference on five frozen fixtures and an exhaustive two-relation/two-entity domain. The run used the committed code at `70238c9c098e78dba3407b14467c2ab39f503714`.
- **D:** PASS only if all five fixtures, all explicit and enumerated ground queries, all exhaustive closure comparisons, and monotonicity checks have zero mismatches. Result: **5/5 fixtures**, **17/17 explicit queries**, **685 fixture ground queries**, and **768 rule-table/input-graph cases** pass. Of 81 candidate tables, 3 are acyclic under the frozen dependency-graph rule. Across the tiny domain, **6,144 ground queries** and **3,072 monotonicity pairs** pass; zero errors.
- **C:** These implementations and their contract were authored within the same project; agreement is not independent human review. The literal reference shares the formal contract and may share a specification error. The tiny domain has only two relations and two entities; the test does not establish depth-4 scalability, extraction quality, teacher fidelity, or practical utility.
- **U:** H1, H2, and H3 are **NOT_RUN**. No data/model training, accuracy, latency, throughput, memory, energy, or full-path cost was measured. R101 remains an unregistered mechanics/design candidate. No historical failure cause is established.

## Routes and preserved materials

C uses indexed incremental forward chaining. G uses BFS over canonical pending-ground-goal sets. O uses separate relation-pair joins each fixed-point round. A fourth literal enumerator serves as the reference. Exact counters and digests are in [`report.json`](report.json); the executed code and contract are snapshotted here. `environment.json` records the command and runtime. `SHA256SUMS` fingerprints every archive file except itself.

## Decision and next step

The mechanics gate passes for this frozen finite scope. It only supports the next design/preregistration review; it does not authorize or imply performance superiority. Before generating benchmark data, preregister the depth-capable teacher, independent semantic/data source, adequacy gates, controls, and end-to-end cost boundary. Preserve this archive unchanged.
