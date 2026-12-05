# R27 ZOGRASCOPE semantic parsing candidate

The candidate audit and train-only grammar/label-space audits are archived under `research/` and `results/`. No official validation/test CSV or Pole graph dump has been opened.

The grammar mechanics audit passes for the bounded train Cypher dialect, and the label profile finds 444 full schema-preserving AST labels. An earlier `template_id` validation prescription is amended: 85 official IDs merge multiple schema-specific ASTs. The current protocol draft at [`research/R27_PARSER_FEASIBILITY_PLAN.md`](../../research/R27_PARSER_FEASIBILITY_PLAN.md) scopes the first learning screen to raw-NL prediction of value-stripped AST skeletons, separates H1/H2/H3, and keeps test data closed. This cannot support entity-grounded query or graph-execution claims.

No parser model has yet been fit under this protocol. Pole graph execution remains excluded because graph component reuse terms are unresolved.
