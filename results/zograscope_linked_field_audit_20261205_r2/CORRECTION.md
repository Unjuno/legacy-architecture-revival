# Correction to linked-field audit r1

This r2 correction supersedes the interpretation (not the raw artifacts) in r1. The earlier analysis treated every `[...]` occurrence as an entity span and described `nl_gold_linked` as though the brackets marked inline literals. Inspection of the pinned train CSV and the official README field definitions shows three distinct encodings:

- `nl_gold_linked` prefixes lines of the form `[Class] = grounded-value`, then includes the natural-language question.
- `entities` contains lines mapping `xN.Class.property:value = surface-form`.
- `nl_bracketed` embeds the same typed slot syntax inline as `[xN.Class.property:value]`.

A corrected train-only audit checks each query with both the implementation Cypher parser and a separately implemented parser from the existing mechanics verifier. The two ASTs agree on all 2,905 rows. It then parses `entities` and inline `nl_bracketed` slots independently and compares their distinct slot keys with value-bearing Cypher equality slots:

| Metric | Count |
|---|---:|
| Train rows | 2,905 |
| Rows with at least one equality slot | 2,813 |
| Equality-condition occurrences | 4,140 |
| Distinct typed variable/class/property/value slots | 4,099 |
| Repeated condition occurrences beyond distinct slots | 41 |
| `entities` mapping lines | 4,099 |
| Malformed `entities` mapping lines | 0 |
| `entities` slot-set exact matches | 2,905/2,905 (including empty rows) |
| Inline `nl_bracketed` slot-set exact matches | 2,905/2,905 (including empty rows) |
| `nl_gold_linked` prefix mappings | 4,099 |

Thus the literal-substring observation from r1 was true but insufficiently interpreted. The earlier implication that the linked field lacked alignment or that square brackets were one generic entity-span format was incorrect. The corrected report establishes exact train slot coverage only; it does not validate a parser, establish generalization, or authorize graph/test access.

Reproduction: run `scripts/audit_r27_entity_fields.py` against the pinned official train CSV. Its aggregate output is `field_profile.json`; no text or queries are archived. Source SHA-256: `b889c4b6866d0750b89bde4ef13a20cd920cb7da4ba83262106d43a38c62b77d`; Git blob `f126b8ad663ca81c37547650efad99247a4288ce`.

## Reproduction

Run `python scripts/audit_r27_entity_fields.py --input <pinned-train.csv> --out <aggregate.json>`. It compares the project Cypher AST parser with the separately implemented parser in `scripts/verify_r27_zograscope_mechanics.py` for every query. It writes only aggregate counts and source hashes. The archived aggregate is `field_profile.json`; no raw NL, query, or entity map is archived.
