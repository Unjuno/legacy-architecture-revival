# Ground `DL(∂_{||})` reference prototype

Status: **PROTOTYPE FOR AUTHORED FINITE-GROUND FIXTURES ONLY.** This small transparent implementation is based on Maher et al. (2020), Sections 2 and 4. It is not a production reasoner, generic BoardgameQA solver, optimized executor, or validated benchmark oracle.

## Implemented fragment

- Facts and ground literals with explicit classical complement.
- Strict (`->`), defeasible (`=>`), and defeater (`~>`) rule kinds.
- Acyclic binary superiority relation.
- Least fixed point for definite closure `Δ` over facts and strict rules.
- Support closure `λ` over strict/defeasible rules, excluding heads whose complement is in `Δ`.
- Defeasible closure `∂_{||}` using `λ` for potentially applicable opposing rules and a different applicable pro rule for each superiority defeat (team defeat).
- Three-way query classification based on whether the query or its complement is in the `∂_{||}` closure.

Input must already be finite and ground. Existential antecedents are not parsed. The fixture driver manually expands a finite-domain existential into two ground rule instances; that adapter is illustrative only and is not part of the oracle implementation.

## Reproduce mechanics fixture audit

```bash
python scripts/check_boardgameqa_dl_parallel_fixtures.py \
  > /tmp/boardgameqa_dl_parallel_closures.json
```

The run uses Python standard library only. Attempt 001 compared all three computed closure sets with the hand-written closure sets for nine authored fixtures. Attempt 002 adds defeater-specific positive and negative query checks (11 fixture decisions total) and again reports `PASS_MECHANICS_ONLY`. No BoardgameQA rows, labels, or generator artifacts are loaded. This establishes agreement with authored expectations only, not that the source interpretation is complete or that dataset labels use the exact same solver. Attempt 004 of the related Silkie cross-check disagrees on the defeater fixture; see the archived result.

## Source

Maher, Tachmazidis, Antoniou, Wade & Cheng (2020), “Rethinking Defeasible Reasoning: A Scalable Approach,” *Theory and Practice of Logic Programming* 20(4), 552–586, [DOI](https://doi.org/10.1017/S1471068420000010), [arXiv HTML](https://arxiv.org/html/2001.00406). The prototype follows Section 4's positive `+Δ`, `+λ`, and `+∂_{||}` conditions. Negative proof tags are deliberately not computed.
