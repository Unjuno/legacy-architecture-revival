# R101 worklist/BFS mechanics contract (draft)

Date: 2026-12-07. Status: **DATA-FREE SPECIFICATION DRAFT; C/G/O mechanics implementations pass the frozen fixture and both exhaustive tiny-domain checks.** A literal-round script recomputed all five hand-derived fixture closures and 17 query labels ([expected-output audit](../results/r101_mechanics_contract_audit_20261207_r1/README.md)). Separate C/G/O implementations then matched that reference across those fixtures and the initial finite domain ([mechanics attempt 001](../results/r101_mechanics_engines_20261207_r1/README.md)). Preregistered [Amendment 001](R101_MECHANICS_AMENDMENT_001.md) expanded coverage to three relations and two entities; its result is archived as [attempt 002](../results/r101_mechanics_engines_20261207_r2/README.md). These are author-side code-path checks, not second-person review, trained knowledge extraction, a benchmark, or evidence for H1/H2/H3. No model inputs or performance results exist.

## H / T / D / C / U

- **H:** For a finite acyclic binary path-rule program with set semantics, (i) the forward worklist executor and (ii) the independently implemented bottom-up relational-join oracle return the same least closure, while (iii) query-directed BFS returns the same truth value for every ground query over the finite domain.
- **T:** The mechanics check compares separate implementations: C is incremental forward worklist, G is goal-directed BFS, O is bottom-up join fixed point, and the literal-round enumerator is the reference. It covers the fixtures below and exhaustive two- and three-relation domains. No registered task data are included.
- **D:** `MECHANICS_PASS` for each frozen scope requires exact C/O/reference closure equality, G agreement on every ground query including closed-world negatives, exhaustive tiny-domain parity, and the stated invariance/monotonicity checks. Attempt 001 passes: 5 fixtures, 17 explicit queries, 685 fixture ground queries, 768 cases, 6,144 tiny-domain ground queries, and 3,072 monotonicity checks. Preregistered Amendment 001 / attempt 002 passes: 360,448 cases, 4,325,376 ground queries, and 2,162,688 monotonicity checks. Both have zero mismatches. Any mismatch is `MECHANICS_FAIL`; timeout/resource cutoff is `UNRESOLVED`, never a false answer. These passes validate only tested formal mechanics.
- **C:** Shared hidden helpers or a shared semantic bug can make multiple implementations agree incorrectly; hand-derived expected sets may contain author error; exhaustive small-domain agreement does not establish performance or trained-teacher extraction.
- **U:** There is no teacher, dataset, latency result, resource profile, large-scale test, or architecture hypothesis outcome. H1/H2/H3 remain `NOT_RUN`; the semantic/architecture evaluation proposal is not preregistered.

## Common semantics

Entities are opaque constants. An input graph is a finite **set** of ground directed facts `(relation, source, target)`; duplicate rows are semantically idempotent. There are no implicit inverse, symmetry, reflexivity, equality, or transitivity axioms. Closed-world query answers are true exactly when the queried fact is in the least fixed-point closure.

A rule is `R_a(x,y) ∧ R_b(y,z) -> R_c(x,z)`. Each ordered body pair maps to at most one head relation or `NO_RULE`. The predicate dependency graph has an edge from each body relation to the head relation and must be acyclic. A rule can fire only when two facts share the middle entity with the specified order. New facts are set-inserted; repeated derivations do not create duplicate facts.

For a graph with `n` entities and `|P|` relation symbols, at most `|P| n²` distinct ground facts exist. With set insertion, forward iteration terminates after at most that many successful fact insertions, even on cyclic entity graphs. Acyclic predicate dependencies additionally bound rule-derivation depth and rule strata. The implementation must expose counters for iterations, rule-pair joins, candidate facts, newly inserted facts, duplicates suppressed, and maximum worklist/frontier size.

## Evaluator contracts

### C: forward worklist

Seed the fact store with input facts and index facts by relation and endpoint. Place each input fact in a worklist. For each newly asserted fact, join it as the first premise against compatible outgoing second-premise facts and as the second premise against compatible incoming first-premise facts. Apply only registered rules for the ordered relation pair. Insert unseen head facts and enqueue them. Stop when the worklist is empty. Return the complete fact set, including input facts.

### G: query-directed BFS

Each state is a canonical set of pending ground goals; duplicate goals in a conjunction collapse because facts use set semantics. A goal already present in the input-fact set is discharged. Otherwise, branch over every rule whose head matches that exact relation and every intermediate entity in the finite domain; replace the goal with its two ordered body subgoals. If no rule can expand a missing goal, that branch fails. Track a proof state until all goals are discharged, deduplicating canonical states. A query is true on the first complete proof state and false only after the finite frontier is exhausted. The evaluator must not call C or share its forward join/index-update routine. If G is asked to return the *entire closure*, it must independently query all possible ground atoms or return a separately defined proof set; query-answer parity alone is not closure equality.

### O: independent bottom-up relational-join oracle

Use a separate implementation and data representation to evaluate each rule as a relational join, union all new head facts into the current relation sets, and repeat until the relation sets stop changing. Do not import C's worklist, indexes, rule-application function, or G's search. The expected answer is the least fixed point, not one arbitrary proof.

## Hand-derived fixture programs

### L: linear depth-four chain

Relation symbols are `{R0,R1,R2,R3,R4,R5}`. Rules are:

| Ordered body pair | Head |
|---|---|
| `(R0,R1)` | `R2` |
| `(R2,R0)` | `R3` |
| `(R3,R0)` | `R4` |
| `(R4,R0)` | `R5` |
| all other pairs | `NO_RULE` |

Input facts: `R0(0,1), R1(1,2), R0(2,3), R0(3,4), R0(4,5)`.

Expected derived facts, with proof depth: `R2(0,2)` (1), `R3(0,3)` (2), `R4(0,4)` (3), `R5(0,5)` (4). Expected full closure is exactly those four facts plus the five input facts. Expected queries: `R5(0,5)=TRUE`, `R4(0,4)=TRUE`, `R5(0,4)=FALSE`, `R5(1,5)=FALSE`.

### L-duplicate: set semantics

Use the same L rule table and add duplicate input rows `R0(0,1)` and `R0(2,3)`. Expected closure and answers are identical to L; returned facts have no duplicates and repeat evaluation is idempotent.

### L-cycle: cyclic entity graph, acyclic predicate program

Use the same L rule table. Input facts: `R0(a,b), R1(b,a)`. Expected derived facts are exactly `R2(a,a)` (depth 1) and `R3(a,b)` (depth 2). Expected closure is exactly the two input plus those two derived facts. Expected queries: `R2(a,a)=TRUE`, `R3(a,b)=TRUE`, `R4(a,b)=FALSE`. This catches accidental infinite re-enqueueing and mistaken assumptions that entity cycles imply predicate recursion.

### B: branching and duplicate derivations

Relation symbols are `{A,B,C,D,E,X,Y}`. Rules are `(A,B)->X`, `(A,C)->X`, `(X,D)->Y`, `(X,E)->Y`; all other pairs map to `NO_RULE`. Input facts are:

`A(s,u), B(u,m), A(s,v), C(v,m), D(m,t), E(m,t)`.

Expected closure adds exactly `X(s,m)` and `Y(s,t)` to the six input facts. `X(s,m)` has two proofs; `Y(s,t)` has at least two rule-choice proofs over the deduplicated `X(s,m)` fact. Expected queries: `X(s,m)=TRUE`, `Y(s,t)=TRUE`, `Y(s,m)=FALSE`, `X(s,t)=FALSE`. This fixture checks branch completeness and fact deduplication independently of proof-count behavior.

### N: explicit no-rule pair and distractor

Use L's table and input facts `R1(p,q), R0(q,r)`. Since `(R1,R0)` is `NO_RULE`, expected closure equals the two input facts. Every derived-relation query `R2(p,r)` through `R5(p,r)` is false. This checks relation-pair order and closed-world negative handling.

## Required independent checks before any data generation

1. Hand-calculate and freeze the fixture tables above in a machine-readable manifest; obtain a second-person review or a non-shared code-path recomputation of the expected closures before runner implementation. The first literal-round recomputation is archived; it may be strengthened by an independent reviewer.
2. Implement C, G, and O as separate modules with explicit import-boundary checks. C and O must agree on complete closure; G must agree on all ground query answers, including negatives, and on closure if exhaustive atom querying is enabled.
3. Independently enumerate a tiny finite domain (e.g. two to three relations and entities) across all acyclic one-head-or-none rule tables and all input fact subsets below a frozen cap. Compare C/G/O against a separate literal enumerator; freeze the enumeration domain before running it.
4. Check permutation invariance of fact input order, duplicate idempotence, monotonicity under adding facts, termination counters, empty graph, self-edge/cycle inputs, multiple proof paths, and no-rule pairs.
5. Record commands, interpreter/dependency versions, raw outputs, hashes, and any failed attempts in an immutable mechanics archive. A mechanics pass authorizes only the next design review; it does not authorize teacher training or benchmark-data generation.
