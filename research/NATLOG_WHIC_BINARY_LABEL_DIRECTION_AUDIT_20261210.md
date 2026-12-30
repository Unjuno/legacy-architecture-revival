# WHiC binary labels and NatLog direction contract (2026-12-10)

Status: **SOURCE-AND-CODE AUDIT ONLY; NO NEW RUN; WHiC TEST SEALED.** This audit resolves how the binary WHiC supervision can and cannot be used by the project's five-relation Natural Logic provider interface. The train/dev label-origin proxy is prior exploratory evidence, not an itemwise annotation audit.

## H / T / D / C / U

- **H:** A WHiC binary label is insufficient by itself to identify a five-way Natural Logic relation, but the registered provider can avoid that invalid collapse by issuing forward and reverse binary decisions and using a shared static fallback when neither direction is supported.
- **T:** Compare the primary task definition/generation description in Vyas & Carpuat (2017) §2.1 and §2.3, the prior train/dev negative-origin proxy report, `DirectionalHead`'s two-direction prediction path, and the common executor's fallback/abstention policy. Inspect no new payload and run no model.
- **D:** Accept the contract only if (i) `label=0` is never equated directly with NatLog `#` or `|`; (ii) forward-only positive evidence maps to `LEFT_ENTAILS_RIGHT`; (iii) reverse-only positive evidence maps to `RIGHT_ENTAILS_LEFT`; (iv) both-positive evidence abstains as ambiguous; and (v) neither-positive requests the same static fallback rather than inferring independence/exclusivity. **Result: contract supported by source and code inspection.** This is not evidence that real provider predictions or lexical senses are accurate.
- **C:** A direction classifier may be poorly calibrated, context-pair examples may not transfer to paired sentence inference, and the WordNet all-senses fallback may itself be ambiguous or wrong for an example-selected sense. Identical implementation does not establish equal execution cost across adapters.
- **U:** No new fixture or corpus run occurred. No held-out/test result, five-label ground truth, human semantic validation, full NatLog task score, H1/H2/H3, efficiency claim, or historical-cause result follows.

## Source distinction

WHiC §2.1 defines a positive as contextual `w_l ⇒ w_r`. Section 2.3 describes positives built from WordNet hypernym links and usage examples, then two negative-construction operations: context/example permutations and exact direction flips. The released TSV contains only a binary label and no negative-origin field. The earlier source-proxy audit found every eligible train/dev positive had an exact reversed negative counterpart, but the remaining negatives are a mixture and were not certified as semantically unrelated. Therefore binary zero means only “not annotated as this forward entailment”; it does not mean reverse entailment, independence, or exclusivity.

## Conservative operational mapping already implemented

The same fitted binary provider is queried on the ordered pair and on the exact reversed pair:

| Forward `w_l ⇒ w_r` prediction | Reverse `w_r ⇒ w_l` prediction | Provider evidence | Executor action |
|---|---|---|---|
| positive | negative | `LEFT_ENTAILS_RIGHT` | Apply fixed polarity map and composition |
| negative | positive | `RIGHT_ENTAILS_LEFT` | Apply fixed polarity map and composition |
| positive | positive | `AMBIGUOUS` | Abstain; do not force a relation |
| negative | negative | `FALLBACK_REQUIRED` | Call the common static lexical provider |

The relevant implementation is `experiments/natlog_h1/whic_provider_adapters.py` (`DirectionalHead.__call__` and `_directional_evidence`) and `experiments/natlog_h1/provider_interface_mechanics.py` (`from_bidirectional_predictions` and `execute_pair`). The executor converts only the three explicit directional/equivalence evidence values; ambiguity, OOV, unresolved relation and failed fallback abstain. `NO_RELATION` and `EXCLUSIVE` are not inferred from a WHiC negative.

The shared-engine mechanics attempt003 covered stubbed versions of these four evidence patterns, fallback, polarity and final mapping. Adapter attempts004–005 covered WordNet probes and synthetic classifier mechanics. Neither exercised the saved real model weights on WHiC/FraCaS through the entire parser→alignment→provider→composition→answer route. The A/B/C train/dev fit result also scored a direct WHiC binary task and is exploratory; it did not establish this integrated contract's accuracy.

## Decision and next gate

Do not reinterpret WHiC zeros as `#`/`|`, and do not make a five-way accuracy claim from the binary corpus. The conservative two-direction/fallback adapter is a defensible candidate mechanism, but it remains an implementation hypothesis. Before any WHiC test or FraCaS payload is opened, freeze a prospective evaluation amendment specifying the supported inference scope, real-provider full-path tests, paired direction calibration/abstention metrics, exact split leakage handling, and separate claims for lexical-provider quality versus Natural Logic execution. WHiC contexts are independently sampled examples rather than premise/hypothesis pairs, so a WHiC score alone cannot validate the sentence-level route. Overall goal remains **ACTIVE / NOT COMPLETE**.

## References

1. Vyas, Y. & Carpuat, M. (2017). “Detecting Asymmetric Semantic Relations in Context: A Case-Study on Hypernymy Detection.” *Proceedings of EACL*. DOI [10.18653/v1/S17-1004](https://doi.org/10.18653/v1/S17-1004), §2.1, §2.3.
2. Natural Logic composition source and mapping limitations are recorded in [`FRACAS_WHiC_H1_PREREGISTRATION_DRAFT_20261210.md`](FRACAS_WHiC_H1_PREREGISTRATION_DRAFT_20261210.md) and the [five-relation source audit](NATLOG_PROVIDER_INTERFACE_AMENDMENT_001_20261210.md).
