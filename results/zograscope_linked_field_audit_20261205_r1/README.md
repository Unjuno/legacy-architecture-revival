# R27 train-only gold-linked input field audit r1

Status: **DESCRIPTIVE PROFILE; independent verifier not yet implemented**. Only the pinned official train CSV was read; no validation/test/length split or graph dump was accessed. No raw examples are included.

## Findings

- `nl_gold_linked` is nonempty for all 2,905 rows and has 2,903 unique strings; two duplicate groups have support 2.
- The train file has 1,213 unique exact `mr` query strings.
- The bounded Cypher AST parser finds 4,140 equality conditions in 2,813 rows; there are 4,099 distinct literal values.
- A simple case-insensitive exact-substring screen finds every one of those 4,099 unique literal values somewhere in the `nl_gold_linked` field across the corresponding rows (4,099/4,099). This is only aggregate substring presence; it does not verify one-to-one span alignment, ambiguity, escaping, or correctness of a linked-slot parser.
- A first attempt to parse the `entities` column as JSON accepted 92 rows only. This is likely a format-assumption problem; no mapping claim is made. `entities` is not part of the current candidate input.

## H/T/D/C/U disposition

- **H:** The publisher's linked input visibly exposes exact query literal strings often enough to enable deterministic value copying.
- **T:** Train-only aggregate field count and literal substring coverage using the frozen bounded parser; no model fit or output predictions.
- **D:** Candidate remains viable for a structured linked-slot parser, but this audit is not a semantic parsing or mapping result.
- **C:** Simple substring inclusion can overcount ambiguous/repeated literals, and parsing target queries with a project grammar does not establish matching NL spans.
- **U:** Already inspected train data; counts are unverified by an independently implemented scanner and no official split is accessed. The 4,099/4,099 ratio is descriptive only.

Next: independently parse the public documented `nl_gold_linked` syntax, verify per-row literal-span alignment and ambiguity counts, then freeze a distinct task protocol if feasible.
