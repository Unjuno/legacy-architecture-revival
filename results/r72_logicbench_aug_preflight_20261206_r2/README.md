# R72a LogicBench(Aug) train-only preflight

**Decision: `PASS_TRAIN_PREFLIGHT`; independent aggregate audit: PASS.** This establishes source/schema and per-pattern data volume only. No model was fitted, no prediction was generated, and no H1/H2/H3 hypothesis was tested. The author-described `LogicBench(Eval)` payload remains unopened.

## Frozen source and procedure

The source is `Mihir3009/LogicBench` at commit `c014153303c98de4d5f09d41c3a235cd869be5c8`. The committed R72a protocol and scripts request only the 25 JSON files under `data/LogicBench(Aug)/`. Every source response matches its pinned Git blob SHA-1 and byte length; each file is retained under `source/` with computed SHA-256 in `profile.json` and `SHA256SUMS`. The author's README and MIT `LICENSE` are also preserved. Trailing whitespace was trimmed from the archived README copy; its original fetched-byte SHA-256 and normalized-copy SHA-256 are both in `source_requests.json`. The LICENSE and all Aug JSON files are byte-exact. No HF payload or `LogicBench(Eval)` file was requested.

The first invocation r1 failed on the first file because its JSON uses `data_samples` while the README's conceptual example says `samples`. The one downloaded augmentation file, its hash identity, and explicit failure record are preserved in [r1](../r72_logicbench_aug_preflight_20261206_r1/attempt_failure.json). Amendment 001 changed only this field name; the source, data scope and gate were unchanged. The successful r2 used a new archive and independently audited all rows.

## Aggregate result

| Family group | Patterns | Context samples | BQA pairs | Yes | No |
|---|---:|---:|---:|---:|---:|
| Propositional logic | 8 | 1,202 | 4,808 | 1,202 | 3,606 |
| First-order logic | 9 | 1,350 | 4,800 | 1,350 | 3,450 |
| Non-monotonic logic | 8 | 1,200 | 3,300 | 1,350 | 1,950 |
| **Total** | **25** | **3,752** | **12,908** | **3,902** | **9,006** |

All 25 families meet the frozen feasibility minimum of at least 50 context samples and 100 BQA pairs; every family has 150–151 context samples and 300–604 pairs. All 12,908 pairs parsed under the registered schema, with zero malformed samples or queries. The exact normalized `(context, question)` count shows 95 duplicate input pairs among 12,908; future validation partitions must group duplicate contexts/queries together. These duplicate rows are retained in the source counts, not silently dropped. The 25 raw JSON files total 3,818,760 bytes.

## H/T/D/C/U adjudication

- **H:** Supported at the limited feasibility level: the Aug release has a consistent, parseable schema and enough volume per pattern for a later, grouped train-only adequacy partition.
- **T:** Completed exactly against Aug-only files; 25/25 source identities and JSON parses pass; the independent verifier reproduces sample/query/answer counts and duplicate totals.
- **D:** `PASS_TRAIN_PREFLIGHT` under the frozen gate. This authorizes protocol design and a train-only adequacy split, not an Eval read or benchmark claim.
- **C:** This corpus is synthetic and separated by rule pattern; surface templates and source-context dependencies may leak across random sample splits. Exact duplicate inputs exist. Some patterns have only 150 contexts, which limits per-family estimation.
- **U:** No family/template-disjoint generalization, human Eval behavior, natural-document parsing, formal-proof fidelity, H1/H2/H3, cost advantage, or historical cause was evaluated. Answer values are binary yes/no in this Aug subset; this does not establish three-way NLI coverage.

## Reproduction

With Python 3.12+ standard library only:

```bash
python scripts/profile_logicbench_aug.py --output results/r72_logicbench_aug_preflight_20261206_r3
```

The command fetches the pinned repository tree metadata and the 25 registered Aug payloads, then runs `scripts/verify_logicbench_aug_profile.py`. Choose a fresh output directory; existing attempt archives are immutable. Validate archived files with:

```bash
(cd results/r72_logicbench_aug_preflight_20261206_r2 && sha256sum -c SHA256SUMS)
```

## Next step

Design a separate Aug-only adequacy study grouped by context and exact duplicate input. Before fitting, freeze the split seed, held-out criteria, deterministic formula/logic operationalization, independent solver checks, model baselines, and full-path boundaries. The small and pattern-specific volume may make a broad 25-family claim impractical; any subset must be chosen and justified before its adequacy results. Keep Eval unopened until the representation, runtime, H1/H2/H3 comparators, thresholds, and independent verifier are frozen. Overall program remains **ACTIVE**.
