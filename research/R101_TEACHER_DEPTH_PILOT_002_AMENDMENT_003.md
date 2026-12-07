# R101 teacher depth-adequacy pilot 002 — Amendment 003

Registered 2026-12-07 before task rows, labels, model fitting or scoring. This freezes the pseudorandom construction required to make the registered seeds reproducible. It does not change the task, seed values, acceptance criteria, or attempt-004 interpretation.

## Program-generation stream

For each program seed `404`, `505`, `606`, initialize NumPy `Generator(PCG64(seed))`. Draw a permutation of `[0,1,2,3]`; enumerate ordered distinct base pairs in nested order through that permutation; select one pair by `integers(0,12)` for `(B_i,B_j)->D0`. For heads D1, D2, D3 in order, draw one base relation using `choice([0,1,2,3])`, then draw orientation with `integers(0,2)`: zero places the prior derived relation on the left, one places it on the right. No other draws or rule edits are permitted.

## Graph and label streams

For each program and split, initialize an independent NumPy `Generator(PCG64(data_seed))` with the data seed already listed in the preregistration. Consume that stream in increasing graph index, generating each graph's 64-node permutation and then its distractor edge choices. Graph IDs are exactly `p{program_seed}_{split}_{index:05d}`, with zero-based index. Node IDs are the integers 0–63 before the registered seeded permutation. For labels, initialize a separate `Generator(PCG64(data_seed + 1_000_000))` for each program/split and consume it sequentially by graph index; after selecting all 20 queries, shuffle that graph's query records with the same stream, then assign opaque query IDs `q00..q19` in shuffled order. No data-dependent retries, redraws, or cluster removals are allowed; an infeasible selection stops the attempt and is archived.

The separate input generator, labeler, and audit implementations must record NumPy version and their source hashes. This determinism amendment authorizes no task-data generation until all required code is frozen and the independent source review is documented.
