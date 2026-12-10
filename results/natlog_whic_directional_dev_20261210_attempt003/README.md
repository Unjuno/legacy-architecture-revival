# WHiC directional development diagnostic — attempt003

**Status: `POSTHOC_DIRECTIONAL_DEV_DIAGNOSTIC_COMPLETE`; NOT H1.** The run uses only the already-opened WHiC train/dev files, saved five-seed classifiers, cached MiniLM features, and local WordNet 3.0. It reproduces all ten saved forward-decision vectors exactly, then applies the current directional evidence map and a matched strict static route on the same 1,631 noun/noun dev queries. No model was refit, threshold changed, or new corpus row accessed. Test and FraCaS remain unopened.

## Results

| Route | Direct forward binary accuracy | Integrated UP lexical-query accuracy (abstentions wrong) | Coverage | Interpretation |
|---|---:|---:|---:|---|
| A, parsed-noun static fallback | — | 32.99% | 99.14% | 1,617/1,631 answered; 14 abstain |
| B, MiniLM head + reverse query + same fallback | 80.13% | 33.78% | 99.20% | 1,618/1,631 answered; 13 abstain |
| C, TF-IDF head + reverse query + same fallback | 83.32% | 32.99% | 99.14% | same dev decisions as A; 14 abstain |

All five seeds within each learned arm produced identical dev decisions. B's point estimate is 0.80 pp above the matched static route; C matches the static route. Under B, the learned directions supplied evidence on 166/1,631 rows and the static fallback served 1,465. Under C, only two learned directional cases were produced; the static fallback served the remaining 1,629. These are posthoc descriptive counts without confidence intervals. They do not establish an H1 result, and the automatic WordNet-derived dev labels are not independent human semantic gold.

The large difference between stand-alone forward accuracy and the routed result is expected from the operational contract: a classifier's negative in one direction is not itself an answer. It prompts a reverse query, then often a static fallback; unresolved fallback abstains. The outcome suggests that this fitted screen's positive predictions rarely displace the static route. It does not identify a causal training problem or disprove the approach generally.

## Scope and cost boundary

This diagnostic applies relation evidence to a single upward lexical query. It does **not** execute premise/hypothesis sentence parsing, token alignment, scope detection, multi-edit composition or final sentence inference. MiniLM features were loaded from cache, so this run is not an end-to-end cost measurement. WHiC pairs contain independently sampled context sentences; they are not paired inference sentences. No energy, H2/H3, efficiency or historical-cause claim follows.

## Reproduction and attempts

The exact command, source/model/feature/prediction hashes, runner digest, aggregate JSON and captured standard streams are in this directory. The environment was CPU-only; run time was 15.57 seconds with 603,724 KiB peak RSS, excluding the earlier MiniLM feature-extraction run because features were cached. The current script was amended after attempt002 to add a same-policy static comparator and was not hash-frozen in a commit before attempt003. Therefore the entire result is exploratory. Attempt001's import failure and attempt002's initial report are preserved unchanged.

See the [diagnostic plan](../../research/NATLOG_WHIC_DIRECTIONAL_DEV_DIAGNOSTIC_PLAN_20261210.md) and [direction semantics audit](../../research/NATLOG_WHIC_BINARY_LABEL_DIRECTION_AUDIT_20261210.md). Overall research remains ACTIVE / NOT COMPLETE.
