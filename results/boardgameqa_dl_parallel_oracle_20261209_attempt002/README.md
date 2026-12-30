# Ground `DL(∂_{||})` oracle mechanics — attempt 002

Status: **`PASS_MECHANICS_ONLY`; FINITE-GROUND AUTHORED FIXTURES ONLY.** This is not an independently validated semantic oracle or a benchmark result.

## H / T / D / C / U

- **H:** The candidate finite-ground closure implementation reproduces hand-calculated positive `Δ`, `λ`, and `∂_{||}` closures, including the effect of a defeater on opposing defeasible proof.
- **T:** Re-run the project prototype on 11 authored fixture decisions, adding F8 queries for both `q` and `¬q`; compare the three closure sets and three-way labels.
- **D:** Pass if all closures and labels equal the hand-authored expected sets. This mechanics-only gate does not establish formal completeness or benchmark correspondence.
- **C:** The implementation and expected closures may share a misreading of Maher et al. (2020); no independent exact `DL(∂_{||})` engine was available. The related Silkie engine disagreed on F8, which may reflect its variant semantics or an implementation/configuration issue.
- **U:** The disagreement is unresolved. There is no non-ground parser, validated existential policy, negative proof-tag implementation, comprehensive conformance suite, performance measurement, or BoardgameQA data.

## Result

All **11/11** closure triples and query labels matched the authored expectations. F8 has facts `a(x), b(x)`, a rule `a(x) => q(x)`, and defeater `b(x) ~> ¬q(x)` with no superiority. Under the candidate reading, the defeater is applicable and blocks `q` but cannot prove `¬q`, so both query labels are UNKNOWN. The prototype output matches this expectation. By contrast, pinned Silkie attempt 004 returned `q` PROVED and `¬q` DISPROVED. This makes the cross-check materially inconclusive about defeater semantics; it does not authorize changing the expected result to fit the external engine.

The run is not evidence for H1/H2/H3, runtime efficiency, BoardgameQA label fidelity, or historical failure causes.

## Reproduction and provenance

```bash
python scripts/check_boardgameqa_dl_parallel_fixtures.py \
  > /tmp/boardgameqa_dl_parallel_closures.json
```

Python 3.12.14; standard library only. No dataset payload or external inference engine was used. See [closure_report.json](closure_report.json), [SHA256SUMS](SHA256SUMS), [prototype](../../experiments/boardgameqa_dl_parallel/README.md), and the [Silkie disagreement](../boardgameqa_silkie_fixture_crosscheck_20261209_attempt004/README.md).
