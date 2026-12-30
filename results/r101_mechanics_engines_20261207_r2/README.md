# R101 expanded mechanics engines — attempt 002

Date: 2026-12-07. Status: **PASS_MECHANICS_FIXTURES_AND_TINY_DOMAIN**. This is a data-free finite mechanics check. It is not a model, benchmark, speed, memory, or architecture-advantage result.

## H / T / D / C / U

- **H:** On every acyclic one-head-or-none binary rule table over three relation symbols, two entities, and every possible input fact subset, separate C worklist and O bottom-up joins match the literal-round reference closure; G proof-BFS matches all ground query answers; adding one absent input fact never removes any closure fact.
- **T:** Execute the frozen [Amendment 001](amendment_snapshot.md) with `python scripts/verify_r101_mechanics_engines_v2.py --output <new-output-path>`. The check covers 262,144 candidate rule tables, retains the 88 acyclic tables, and evaluates all 4,096 input subsets for each. The committed script was run at `9bceb2110310e9e21b709575d1d293c2034a886f` before the result was written.
- **D:** PASS only with complete enumeration and zero closure, query, and monotonicity mismatches. Result: **360,448 table/input cases**, **4,325,376 ground queries**, **2,162,688 monotonicity pairs**, plus 5 frozen fixtures, 17 explicit fixture queries, and 685 fixture ground queries; zero errors. Wall time was approximately 25.8 seconds on the recorded environment. This is mechanics-only evidence.
- **C:** The implementations, reference, and contract were created within one project and share the written formal semantics; this is not independent human review and cannot rule out specification error. Two entities and three relations remain a very small domain. These counts do not indicate architecture efficiency or meaningful semantic coverage.
- **U:** No dataset, learned representation, teacher, model fitting, accuracy, latency comparison, throughput, memory, energy, H1/H2/H3 outcome, or historical-cause claim was evaluated. H1/H2/H3 remain `NOT_RUN`.

## Preserved materials

`report.json` contains full counts, per-fixture outputs, code fingerprints and errors. `environment.json` records the command/runtime. The exact pre-run amendment and contract, verifier, C/G/O modules, and literal reference are included. `SHA256SUMS` fingerprints the archive contents except itself.

## Decision

The expanded bounded mechanics gate passes. This supports only considering the next design review; it does not establish that R101 is useful, fast, more accurate, a faithful FAUSTUS revival, or historically explanatory. Continue with task/source feasibility and a preregistered semantic acquisition design before any model or benchmark data generation.
