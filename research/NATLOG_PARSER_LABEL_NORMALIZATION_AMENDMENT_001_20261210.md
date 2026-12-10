# NatLog parser label normalization amendment 001 — attempt003

Date: 2026-12-10. Status: **PREDECLARED BEFORE ATTEMPT003; NO NEW PARSER OUTPUT.** This amendment follows the fixed attempt002 result (`FAIL`, 10/11 exact-field rows). It proposes a narrow label-vocabulary bridge, not an outcome correction.

## H / T / D / C / U

**H — falsifiable hypothesis.** For the pinned spaCy `en_core_web_sm` 3.8.0 outputs in the unchanged 11-case synthetic set, normalizing only raw `dobj` to the adapter's internal UD-v2 `obj` label will let all cases satisfy their registered target POS, raw parser label, normalized internal label, and polarity expectations. All other raw dependency labels pass through unchanged. The runner retains both `raw_dep` and `adapter_dep` for audit.

**T — minimum test.** First run the data-free label map audit: `dobj → obj`, and identity mappings for `obj`, `nsubj`, `advcl`, and `ROOT`. Then run the exact attempt002 sentences and targets with the same parser wheel and lock. For S11, the expected raw spaCy label is amended to `dobj`; the normalized internal label remains `obj`; expected polarity remains `UNSUPPORTED`. No label other than exact `dobj` is normalized. No corpus, lexicon, model or sentence changes are allowed.

**D — decision.** `PASS_SYNTHETIC_INTERFACE_ONLY` requires all eleven cases to match target token count, target POS, expected raw dependency label (including amended S11), normalized adapter dependency label, and output polarity. Any mismatch is `FAIL`; setup failure is `NOT_RUN`. Attempt002 remains a fixed `FAIL` even if attempt003 passes.

**C — competing explanations.** An exact alias may be appropriate for this pinned model's label vocabulary but may not cover other parsers or enhanced dependency conventions. A perfect result could still reflect selection of simple examples compatible with the adapter. The UD v2 rename documents label nomenclature but does not prove full equivalence of every parser's dependency analysis.

**U — uncertainty.** One parser release, eleven authored sentences, no independent annotator, and no phrase-structure parser comparison. No real-corpus coverage or statistical accuracy is measured. Full path timing still omits edit alignment, lexical retrieval, relation composition, and answer decoding.

## Source basis

- Universal Dependencies v2, [Core Dependents](https://universaldependencies.org/v2/core-dependents.html), section “Rename direct objects”: the v2 proposal renames `dobj` to `obj`.
- Universal Dependencies, [English migration guidelines](https://universaldependencies.org/docs/en/overview/migration-guidelines.html): older English UD material may retain `dobj`.

The alias is confined to the parser-to-internal-schema boundary, is version-specific, and preserves the source label in every audit row. It changes no polarity law or semantic scope rule.
