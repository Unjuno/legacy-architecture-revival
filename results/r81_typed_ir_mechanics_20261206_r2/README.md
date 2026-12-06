# R81 common-compiler mechanics replay, r2

Status: **INDEPENDENT ORACLE MATCH.** This reruns the same hand-checkable four-query fixture through the actual R81 `common.py` typed-IR compiler after that compiler was implemented. It supersedes r1 for validating the current compiler while preserving r1 unchanged.

## Result

The R81 CPT compiler produced the literal annotated-disjunction rules and the QE compiler produced the evidence/query clauses. The separate verifier does not import `common.py`; it reconstructs the literal program itself and independently replays all four posterior cases in ProbLog 2.3.0:

| Query | Expected | Replayed | Absolute error |
|---|---:|---:|---:|
| `P(road=true | weather=true)` | 0.8 | 0.8 | 0 |
| `P(road=true | weather=false)` | 0.1 | 0.10000000000000002 | 1.39e-17 |
| `P(road=true)` | 0.59 | 0.59 | 0 |
| `P(weather=true)` | 0.7 | 0.7 | 0 |

The fixture hash is `fa9aa8364783608cf9ab4a02e6d263048aedd95c655302697df5d4790ac52a0a`; the manifest records compiler and fixture hashes, and the independent verification records its source-output linkage. This is code mechanics only: it does not validate the multi-network data builder or any learned route.

## Reproduction

```bash
python experiments/r81_typed_ir/mechanics_fixture.py \
  --output /tmp/r81-typed-ir-mechanics-r2
python experiments/r81_typed_ir/verify_mechanics.py \
  --fixture /tmp/r81-typed-ir-mechanics-r2/fixture.json \
  --output /tmp/r81-typed-ir-mechanics-r2/independent_verification.json
```

Raw fixture, manifest, independent replay, and source scripts are retained with r1 in the research repository. No benchmark or historical-cause claim follows.
