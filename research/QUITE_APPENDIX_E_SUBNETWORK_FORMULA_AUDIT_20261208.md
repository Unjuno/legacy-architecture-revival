# QUITE Appendix E subnetwork formula audit (2026-12-08)

## Status

`EXPLORATORY_PRIMARY_SOURCE_MATH_CHECK`. The paper contains an apparent factorization inconsistency in its illustrative subnetworking derivation. Whether this is a typesetting error or reflects the authors' actual data-generation procedure is unknown. No R80 labels or source-network assets were used in this check.

## Source and observation

Schrader et al. (2024), *QUITE: Quantifying Uncertainty in Natural Language Text in Bayesian Reasoning Scenarios*, EMNLP, DOI [10.18653/v1/2024.emnlp-main.153](https://doi.org/10.18653/v1/2024.emnlp-main.153), Appendix E, printed page 2650 (PDF page 17). Retrieved PDF: `https://aclanthology.org/2024.emnlp-main.153.pdf`, SHA-256 `e7b7d986982ae02b8bc8f7c87d7944fe26ea699aac89119abfb5829d0dff93f1`. Figure 5 shows root nodes A and B both pointing to C, with C pointing to D and E. The text says A and B are marginalized when making the red-box subnetwork self-contained. The displayed equations state:

```text
P(C) = sum_{A,B} P(C,A,B)
     = sum_{A,B} P(C|A) · P(C|B) · P(A) · P(B)
```

For the pictured DAG with independent roots A and B, the ordinary Bayesian-network factorization is instead:

```text
P(C) = sum_{A,B} P(C|A,B) · P(A) · P(B)
```

The printed factors `P(C|A)` and `P(C|B)` are ordinary conditional marginals, not the local CPD `P(C|A,B)`. Their product is not generally normalized and does not generally preserve the distribution of C.

## Minimal counterexample

Let A and B be independent fair binary roots and C = A XOR B. The correct marginal is `P(C=0)=P(C=1)=0.5`. Under the printed product, `P(C=c|A)=P(C=c|B)=0.5` for both values c, so the resulting mass is `0.25` for each C value and sums to `0.5`, not `1`. The script [check_quite_appendix_e_factorization.py](../experiments/r80_typed_records/check_quite_appendix_e_factorization.py) reproduces this arithmetic using no external data.

## H / T / D / C / U

- **H:** The Appendix E product, read literally as ordinary conditional probabilities, is not a generally valid marginalization identity for the depicted DAG.
- **T:** Evaluate its literal factors on a small valid BN with a two-parent child and compare normalization and marginal probabilities with the standard BN factorization.
- **D:** `PASS` for the counterexample if the printed expression yields a different marginal or non-unit total mass; `FAIL` if it matches the standard result on the specified counterexample. This is a falsification of general validity only, not an audit of implementation.
- **C:** The expression may be a typesetting/editorial error, may use an unstated specialized representation, or may describe a procedure not applied literally in corpus generation.
- **U:** No underlying asset-to-subnetwork mapping, derivation code, or answer-generation code has been recovered. It remains unknown whether any released QUITE subnetworks or labels are affected.

## Result and interpretation

The executable counterexample returns standard marginal `{0: 0.5, 1: 0.5}` and literal printed-expression masses `{0: 0.25, 1: 0.25}` (total `0.5`), so the displayed identity is not generally valid. This is a **paper-level math inconsistency**, not evidence of a corpus defect, label error, historical failure cause, or result for H1/H2/H3. The older asset-provenance status remains unresolved: family-level candidates exist, but exact source mapping and asset-specific reuse terms have not been established.

## Pinned repository cross-check

At official repository commit `2d5197b867452da937ab9cd44091ec962da8a0b4`, the tracked tree contains `data/quite.py`, `src/utils/preprocess_dataset.py`, model/evaluation code, and the released corpus, but no identified BN-subnetwork constructor or numerical label-generation program. `data/quite.py` reads stored JSON and ProbLog files, aligns premise/evidence/query text, and copies each stored QE `answer`; `preprocess_dataset.py` formats loaded answers as model targets. A metadata-only recursive tree audit and source review of these paths found no implementation of the Appendix E formula. This narrows the provenance gap but cannot establish what private/manual scripts were used.

## Version cross-check

The arXiv API for `2410.10449` reports only v1 (submitted 2024-10-14; accepted EMNLP 2024). Its PDF (`https://arxiv.org/pdf/2410.10449v1`, SHA-256 `bbbe23d079b9e323d940e9ff6fa4261fc815361cfc0f85530aaf5942563aa5c3`) contains the same Appendix E product. This rules out an obvious correction between that arXiv version and the ACL Anthology paper; it does not resolve whether the displayed equation is a shared typo or implemented procedure.

## Data-generation description and R80 fit-only prioritization

Appendix H, printed p. 2651, says every CPT entry is verbalized with Mixtral, evidence/query nodes are randomly sampled and verbalized, and an equivalent ProbLog representation for each BN is used to generate ground-truth answers. It does not describe how the source BN is cut into a subnetwork, how the new root CPD is computed, or whether the Appendix E equation was used. The pinned code contains the released corpus loader but no located code for these construction steps. Thus the stated answer-generation backend is ProbLog over an equivalent representation, while the construction and provenance of that representation remain open.

Figure 13 (printed p. 2652) visually separates three paths: BN-to-ProbLog translation feeding the ground-truth answer; CPT/template verbalization through Mixtral; and sampling evidence/query nodes from the BN followed by Mixtral verbalization. Neither the diagram nor its caption inserts an explicit subnetwork-marginalization step into those paths. Read together with Appendix E, the likely audit boundary is the undocumented BN subsetting/CPD creation and BN-to-ProbLog translation—not the later natural-language verbalizer alone. This is a pipeline-localization hypothesis, not an observed failure attribution.

The fit-only BNMA ALARM candidate comparison subsequently found `alarm0` to be a seven-node parent-closed candidate: all selected-node parents remain in the subset. If this candidate mapping is correct, Appendix E's marginalization formula is not needed for `alarm0`; its four CPT differences are in three source-root prior cells and one source-table cell, not a removed-parent marginal. See the [source comparison](R80_BN_ASSET_PROVENANCE_AUDIT_20261208.md#follow-up-bnma-alarm-structural-candidate-comparison). This rules out treating the printed equation as an explanation for the observed ALARM fit mismatches without further evidence.

The existing fit-only audit makes ALARM a useful integrity-check priority: one official `alarm0` sentence says `pressure(zero)` occurs in 5/100 cases, while its aligned ProbLog target assigns 0.5 and the annotated-disjunction mass sums to 1.45. The row is source-hash verified, but this proves a text/target inconsistency only; it does not identify whether its source network, subnetworking, verbalization, or transcription caused it. Other fit audits found CHILD/child2 entity mismatch and four remaining answer discrepancies. These are warning signals motivating a source-bound comparison, not evidence that the Appendix E formula caused any of them. See the [fit label anomaly audit](R80_FIT_LABEL_ANOMALY_AUDIT_20261208.md) and [fit answer audit attempt 002](../results/r80_fit_gold_answer_audit_20261208_attempt002/README.md).

## Next step

Seek author/source clarification or an authoritative data-construction implementation, and independently reconstruct a licensed source network only after binding exact identity and subnetwork boundaries. Then verify whether released ProbLog targets implement correct marginalization and whether saved fit answers match those targets. Keep this check exploratory; do not use it to modify labels or evaluation thresholds.
