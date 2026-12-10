# WinoGrande dependency coverage failure breakdown

**DESCRIPTIVE; interpretation partly unresolved.** This is an R45 train-only follow-up to explain R44. It preserves R44's FAIL_OR_UNCERTAIN decision and reads no labels, dev, or test.

## Breakdown

- The 9,248 rows contain one blank token each; all have dependency annotations, and every blank connects to its own sentence root (9,248/9,248).
- Global dependency-root counts match sentence counts: 7,241 documents have one sentence/root, 1,933 have two, 73 have three, and 1 has four. Thus R44's 78.30% single-root document gate excluded 2,007 multi-sentence documents even though their blank lies in a connected sentence tree.
- The R43 raw tokenizer finds 17,837 candidate-option occurrences across the two option slots; the flattened spaCy token matcher finds an option occurrence for 18,388 slots, misses 28 raw-present slots, and character-span mapping recovers all 17,837 raw matches.
- R45's path calculation finds both options connected to the blank in 6,826 rows and one option in 406. However, this count is **lower** than R44's 7,167 both-option paths on the 7,241 single-root documents. The scripts use different span-to-token mapping paths; this inequality signals a diagnostic metric inconsistency that must be resolved before interpreting R45's path totals.

## Interpretation

R44's global single-root restriction is too coarse for 21.7% of the corpus: blank-to-local-sentence-root connectivity is complete. That does not by itself create a path from the blank to candidates in other sentence components. Character-offset mapping confirms that R43's raw lexical anchors can be mapped onto parser tokens. But the R44/R45 path-count discrepancy prevents a reliable conclusion about candidate connectivity. R44's frozen result stays failed; R45 is not a corrected result and must not be used to claim a pass.

## Reproduction and boundary

R45 plan and code were committed before the train-only rerun. The runner requests only `train_debiased.jsonl`; it does not request the separate label file or dev/test members. No raw text or IDs are retained. Exact ranges, model digest and aggregate counts are in [`profile.json`](profile.json); environment/source/code identity are in [`metadata.json`](metadata.json).

```bash
.venv-r40/bin/python scripts/audit_winogrande_dependency_breakdown.py --output results/winogrande_dependency_breakdown_20261205_r1/profile.json
(cd results/winogrande_dependency_breakdown_20261205_r1 && sha256sum -c SHA256SUMS)
```

R46 reproduced R44 exactly and isolated the mismatch to different option-span operationalizations. Next: a separately preregistered R47 aggregate-only audit should classify where these span methods diverge. No graph-schema adequacy claim follows from either screen.
