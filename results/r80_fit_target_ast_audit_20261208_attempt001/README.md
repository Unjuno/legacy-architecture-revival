# R80 fit target AST audit attempt 001

The ProbLog parser accepted the 583 fit rows, but the first inventory traversal did not descend through list-valued `AnnotatedDisjunction.heads` and treated nested `Or` nodes as AD groups. Aggregate counts in this attempt are incomplete/misclassified and are superseded by attempt005. Preserve as a failed analysis implementation record; do not cite its counts.
