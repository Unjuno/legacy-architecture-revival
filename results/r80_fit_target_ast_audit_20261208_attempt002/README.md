# R80 fit target AST audit attempt 002

This revision traversed list-valued AST children, but counted nested `Or` nodes as top-level annotated-disjunction groups. Its aggregate AD count is inflated and its zero-arity argument values are not separated from predicate signatures. Attempt005 supersedes these counts. Preserve this output as an intermediate implementation audit; do not use its counts.
