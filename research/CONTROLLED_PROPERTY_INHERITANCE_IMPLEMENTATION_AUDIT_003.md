# Controlled property-inheritance implementation audit 003

Date: 2026-12-08. Scope: saved-answer route/Q-cell replay interface.

## Source finding

Audit of the first answer replay implementation found a cardinality error: its uniqueness key omitted route and Q cell. This made the preregistered paired design impossible to serialize faithfully because the same world/query appears under several systems, and Q subsets overlap by construction. The old one-route mechanics result remains valid only for that narrow interface and is superseded for the registered multi-route study.

The verifier now keys rows by `(world_id, route, cell, query_id)` and constructs expected row scopes from the explicitly frozen route set. A/B/F/O use all world queries; E/G use the Q cells for the world scale; C/D use the deterministic five-KB-per-seed H2 sample and Q={1,4,16}. It reports separate route/cell/seed/partition/scale accuracy and marks pooled cross-route/cell accuracy as descriptive only. Missing route, query, or Q-cell rows fail the replay; a wrong answer remains a valid model error.

## Mechanics evidence

Amendment 008A's fixture passes: one query is independently scored for both A and B; the 16-entity E/G fixture produces all 42 expected rows over overlapping Q={1,4,16}; wrong-answer, duplicate, missing, unknown-query, wrong-world, and corrupted-gold-proof behaviors are checked. See [r2 result archive](../results/controlled_property_prediction_replay_mechanics_20261208_r2/README.md).

## Limits

The verifier still consumes the independently audited world JSONL and does not establish neural generation quality. The explicit expected-route list and exact input hash must be bound in the frozen run manifest. Statistical inference, gate decisions, timing/capacity measurement, full integrated route execution, and registered task results remain open. No registered data were generated or scored.
