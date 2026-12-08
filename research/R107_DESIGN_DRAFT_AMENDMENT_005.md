# R107 design draft amendment 005: candidate-collision label semantics

Status: **internal source-grounded scope clarification; not preregistered; no task data.** This follows direct visual inspection of Norvig (1989), Tables 2–3 on printed pp. 599–600. See the [source audit](R107_PRIMARY_SOURCE_AUDIT_001.md).

R107's six-bit vectors represent **Table-3 candidate collision proposals**: a bit is set when the two queried marker origins have path halves in one of the listed Table-3 pairings at the designated target. The bits do not represent semantically correct or accepted inferences. Norvig calls those collisions suggestions; subsequent agenda and world-model checks may accept, reject, defer, or modify them.

The regex-position BFS and direct Table-3 expansion remain useful as an algorithmically separate implementation, but both encode the same source-derived path/class specification. They are not an independent semantic gold standard. Any R107 result must be named a supplied-structure collision-proposal executor comparison. It cannot establish full FAUSTUS/KODIAK reasoning, semantic answer accuracy, H1/H2, or historical cause.

The inspected source confirms the five Table-2 path shapes, inverse traversal on Filler's F/S and View's C, and the five distinct Table-3 path-pair types producing six named collision classes. R107 remains `NOT_PREREGISTERED`; independent exact-commit source/code review remains a prerequisite. Overall objective stays **ACTIVE / NOT COMPLETE**.
