# Controlled Property Inheritance Implementation Audit 017

Date: 2026-12-08
Scope: first shared-input A/B/C/D/E/G/O mechanics bundle with common prediction, extraction, and timing replay; one synthetic seed only.

## H / T / D / C / U

- **H:** The separately implemented H1, H2, H3, and oracle O slices can execute on one shared generated development input, merge into the schema-v2 prediction/extraction/timing interfaces, and pass the three independent replay verifiers without omitted route/cell coverage.
- **T:** Generate one train world per scale for seed 11, 100 development small-scale worlds (the full H2 sample frame), and one large-scale development world; run all supported routes A/B/C/D/E/G/O in mechanics-only mode; independently replay every prediction, extraction, and timing row.
- **D:** `PASS_MECHANICS_ONLY`; 101 evaluation worlds; 9,564 predictions; 7,493 raw extraction records; 939 route/world/cell timing groups. Prediction replay, scoped extraction replay, and timing replay all pass with empty integrity errors.
- **C:** The data volume is intentionally far below registered counts and contains one seed. Poor quality is a diagnostic of the tiny fixture and frozen route behavior, not hypothesis evidence: A and B each score 0/1,664, C and D each 0/105, G scores 254/2,181, E scores 2,181/2,181, and oracle O scores 1,664/1,664. H2 C emits 0/120 parseable triples; D is malformed in all 15 groups; A/B emit no usable triples on held-out templates. G fit sees only one training world per scale. O directly receives gold annotations. No confidence intervals or registered lane decisions are available. Timing is one host run and does not separate architectural advantages from implementation/kernel/hardware effects.
- **U:** This does not pass the schema-v2 registered world inventory, data/source audit, statistical result, or finalizer. It does not run F (still excluded by Amendment 015), confirmation, multiple seeds, or a full registered-resource projection. The immutable route outputs and all replay reports are preserved in the result archive. The next task is to integrate production manifest/audit/statistics/finalization into the shared runner, then pass the complete five-seed temporary bundle/resource gate before registered data.

## Findings

The orchestration helper is deliberately mechanics-only and cannot select registered mode. It uses the pinned model IDs/revisions through the existing route runners. The C route still shares one extraction across Q cells; D preserves raw output; E/G use the exact same structured graph/query; O provides gold triples. Each route's raw files are merged and independently checked against one world file. The shared replay proves interface and coverage mechanics, not semantic adequacy.

The failed quality conditions have different plausible explanations and are not attributed to the historical algorithm: A uses a train-template grammar on held-out surface templates; B was fitted on only 120 train fact rows in this fixture; C/D use the already frozen prompts and strict schema; G saw only two fit worlds total. None of those observations diagnoses an essential architecture limit. No post-result prompt or threshold changes were made.

## Next

Build the production `run_controlled_property_inheritance.py` that integrates generator/auditor provenance, route execution, model and fit artifacts, replay, statistics, source audit and schema-v2 manifest binding. Add the five-seed temporary fixture only after the data-free budget/source gates have been independently checked. Keep F excluded until its executable design is preregistered. Do not treat this mechanics bundle as registered evaluation.
