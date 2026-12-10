# R80 fit-only typed AST adapter attempt 002

Date: 2026-12-08. Status: **INVALID_VERIFIER_PASS / PRESERVED_IMPLEMENTATION_FAILURE**.

This attempt followed the discovery that official source queries use `query(Goal, true)`, while ProbLog 2.3.0 returns no bindings for those query/2 terms and returns expected numeric answers for `query(Goal)`. The intended verifier adapter was to remove the trailing benchmark annotation `true` only from query/2 during execution, leaving the stored AST and compiled source untouched.

The adapter implementation incorrectly checked for a `Constant("true")`; ProbLog's AST represents `true` as a zero-arity `Term`/IR `symbol`. Consequently it made zero changes. Its report's `PASS_AST_AND_ADAPTED_POSTERIOR_PARITY` is invalid: the two ASIA rows remained no-binding in both paths. The report and run artifacts are preserved unchanged for audit. No performance or architecture claim follows. Attempt003 corrects the AST type predicate and repeats the full fit-only replay.
