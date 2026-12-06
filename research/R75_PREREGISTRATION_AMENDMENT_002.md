# R75 preregistration amendment 002 — lineage counts before template freeze

Registered 2026-12-06 before the R75 template registry, examples, model outputs or evaluation rows were created. It supersedes the template-lineage counts and per-lineage row allocation in amendment 001 and clarifies the primary comparison boundary. All source scope, H1 thresholds, split statement/query totals, model seeds, query grammar, bootstrap and environment criteria remain unchanged.

This amendment also clarifies the already-registered comparison boundary without changing a hypothesis or gate: the primary R75 H1 outcome is text-to-graph construction from the story's relation statements. The fixed query parser is a shared downstream component, its exact-match result is reported separately, and query-parse errors are excluded from the primary H1 answer metric (which conditions on the registered query parse); O remains a gold-structure executor diagnostic. No free-form query parsing claim is made. This avoids conflating story representation with the known trivial query grammar.

## Reason

Amendment 001's 40/20/20 lineages imply 400 distinct label-by-lineage sentence templates. Requiring a complete semantic review of all 400 forms before a small synthetic pilot is unnecessarily large and difficult to audit as one bounded study. No R75 data have been generated, and reducing the number of lineages now does not use observed candidate performance. Keep all registered statement totals and cluster counts while reducing the manually reviewed template set to 28 lineages / 140 relation templates.

## Frozen update

- **Training:** 12 training-only lineages, each with one template for each of `I,D,S,C,F`. Per label, eight templates render 167 training statements and four render 166, totaling exactly 2,000 per label and 10,000 total. All 12 lineages are used as groups in the registered five-fold training-only CV; any fold assignment must keep a whole lineage together.
- **Validation:** 8 held-out lineages. Per label, four templates render 63 validation relation statements and four render 62, totaling exactly 500 per label and 2,500 total. The 1,000 graph queries remain 100 story clusters × 10 queries with the registered 5 positive / 5 negative composition.
- **Confirmation:** 8 fresh lineages disjoint from train/validation. Each template renders 125 relation statements per label, totaling 1,000 per label and 5,000 total. The 2,000 graph queries remain 200 story clusters × 10 with the registered composition.
- The machine registry therefore contains exactly 28 lineages and 140 sentence templates (28×5), before entity substitution. Template variants, split IDs and directed-role semantics must be explicitly stored; no lineage crosses a split.

## Limits and stopping rule

Fewer held-out lineages make the result sensitive to a small set of compositional surface families. Report each lineage separately and include a lineage-cluster sensitivity analysis in addition to the preregistered story-cluster bootstrap. The primary H1 statistic and gate do not change. If the 28-lineage templates cannot meet the registered C/F, I/D, direction, and overlap review requirements, stop before data generation and register a new amendment rather than weakening the semantic or adequacy gates.
