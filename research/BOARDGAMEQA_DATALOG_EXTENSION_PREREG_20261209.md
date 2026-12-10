# BoardgameQA c1–c8 extension preregistration — 2026-12-09

Status: **PRE-EXECUTION; DATA-FREE AUTHORED FIXTURES.** This follows the hierarchical c1–c8 cross-check in attempt002. No benchmark rows or generator artifacts will be read.

## H / T / D / C / U

- **H:** The direct finite-ground closure routine and the c1–c8 metaprogram executed by clingo agree on two additional defeater boundary cases: an applicable superior pro-rule defeats a defeater, and an opposing rule with no λ-supported body cannot challenge.
- **T:** Add the cases below, run both the direct oracle and the specialized c1–c8 ground program under clingo, and record all three closure sets, query labels, stable-model count, and ground-program stratification. This is a deterministic mechanics check, not an ML experiment; seeds do not apply.
- **D:** Pass only if each generated program is stratified, has exactly one stable model, its `Δ`, `λ`, and `∂||` closures match the hand-calculated sets and direct implementation, and both q / ¬q labels match. Any mismatch is preserved as FAIL or INCONCLUSIVE; do not alter expectations after execution.
- **C:** Direct code and fixture expectations may share a reading error; the c1–c8 specialization is hand-authored. The formal paper is the governing reference, but no independent reviewer has adjudicated these exact fixtures.
- **U:** Two small finite-ground hierarchical theories only; no variable semantics, cyclic/non-hierarchical case, dataset label adapter, performance, H1/H2/H3, or benchmark claim.

## Frozen fixture expectations

### F9 — superior pro-rule defeats an applicable defeater

Facts: `a(x)`, `b(x)`. Rules: `r1: a(x) => q(x)`; `d1: b(x) ~> ¬q(x)`. Superiority: `r1 > d1`.

- `Δ = {a(x), b(x)}`
- `λ = {a(x), b(x), q(x)}`
- `∂|| = {a(x), b(x), q(x)}`
- Labels: `q(x)=PROVED`, `¬q(x)=DISPROVED`.

### F10 — unsupported opposing body cannot overrule

Facts: `a(x)`. Rules: `r1: a(x) => q(x)`; `r2: b(x) => ¬q(x)`. No rule or fact supports `b(x)`.

- `Δ = {a(x)}`
- `λ = {a(x), q(x)}`
- `∂|| = {a(x), q(x)}`
- Labels: `q(x)=PROVED`, `¬q(x)=DISPROVED`.

After execution, archive raw outputs, exact environment and source commit in a new immutable attempt; report the two cases separately from attempt002 and do not characterize them as benchmark evidence.
