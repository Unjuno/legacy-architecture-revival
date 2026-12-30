# JustLogic candidate screen (2026-12-10)

Status: **PARK AS NONPRIMARY; NO PAYLOAD ACCESSED; NO H1/H2/H3 RESULT.** This source-only screen evaluates whether JustLogic fills the current rights-cleared, independently auditable semantic-reasoning gap. The overall research objective remains ACTIVE / NOT COMPLETE.

## H / T / D / C / U

- **H (candidate):** JustLogic could supply a new propositional natural-language entailment workload with explicit proof trees and truth-table-checkable labels, useful for testing representation construction separately from a fixed executor.
- **T (screen):** Review the v3 paper, author README/license, repository commit/tree metadata, and first-party GenericsKB source description. Do not fetch or inspect any JustLogic CSV, generated test data, source sentence, or model output. Compare against the project's frozen FLDx2/FAUSTUS evidence and candidate gates.
- **D (decision):** `PARK_AS_NONPRIMARY; NO_PAYLOAD`. The benchmark is a useful method lead but does not currently justify a new experiment. It is propositional only, overlaps the failed FLDx2 coverage line and existing proof-structure studies, has a source-reported 79.6% test-set shortcut, withholds its evaluation split while the current repository tree includes ambiguously named data files, and uses GenericsKB-Best sentences with mixed upstream provenance. Reconsider only with an independently authored/counterbalanced task, explicit label-blind shortcut controls, an unambiguous held-out split, and a rights/attribution determination for every source component.
- **C (counterevidence):** It offers complete nested proof structures, an exhaustive truth-table label audit over the authors' 7,000 generated instances, controllable proof structure, and natural-language expression diversity. These make it a stronger proof-audit resource than a bare label-only dataset and potentially useful as a diagnostic after the task is redesigned.
- **U (uncertainty):** No payload or examples were accessed, no repository code was run, and no data or source row was joined to another corpus. Repository MIT metadata does not establish the licensing status of the embedded third-party sentences. This screen does not establish benchmark leakage in models, prove rights infringement, or make any architecture-performance claim.

## Primary-source findings

Chen, Zhang, Li, and Tao, “JustLogic: A Comprehensive Benchmark for Evaluating Deductive Reasoning in Large Language Models,” arXiv:2501.14851v3 (latest version dated 2026-11-23), DOI `10.48550/arXiv.2501.14851`. Relevant sections: §3.1–3.3 (seven propositional argument forms, generation and labels), §4 (7,000 instances and 15% test), §5 (reported model results), and §7 / Appendix K (limitations and shortcut analysis).

- The task is propositional open-world entailment with True / False / Uncertain answers. The paper expressly excludes first-order and quantified reasoning, relational inference over structured knowledge, defeasible reasoning, discourse inference, and world knowledge (§3).
- Each instance carries a nested proof structure; the authors report exhaustively truth-table-checking all 7,000 examples and checking that premise satisfiability and conclusion status match their construction. This is an author-reported audit, not independently reproduced here.
- “Proof size” counts argument forms in the full proof structure, not longest inference-chain length. The paper reports that 58.8% of instances have a shorter longest chain than proof size; among proof-size-7 instances, only 21 (2.1%) are genuine seven-step chains (§3.1). A future study must not treat proof size as sequential dependency depth.
- The paper explicitly reports a surface shortcut: True/False query propositions occur in the premise paragraph, while Uncertain queries are drawn from outside the argument; expression-template use also differs by class. Appendix K reports a non-reasoning rule reaching **79.6%** on the test set. The authors also say a public generator can be targeted even when a specific held-out test set is regenerated (§7 / Appendix K). This is a substantial baseline/validity threat for an architecture comparison.
- The paper reports 88.8% for GPT-5.5 on the full test set of 1,050, but this is an external paper result and not a project measurement. It is below the project's default “within 1 percentage point of teacher” target, so that target cannot be silently relaxed for a future JustLogic study.

## Release identity, rights, and split boundary

- Author repository: [`michaelchen-lab/JustLogic`](https://github.com/michaelchen-lab/JustLogic), `main` observed at commit `a8b1be3d6e4821435024665a66d655a5b88ff262` (2026-10-25). Repository metadata reports MIT; root `LICENSE` Git blob is `92d907a2db8f295dc55a5455bf3cebdbec4a40cd`. README blob is `2395c1dc70909fd27952da383302c68a503698b1`.
- The README says the test set is not openly released and can instead be generated or requested from the authors. The metadata-only repository tree has 59 entries. Under `dataset/`, it lists `train_dataset.csv` (17,651,931 bytes), `validate_dataset.csv` (3,790,057 bytes), and `very_hard_dataset.csv` (4,984,517 bytes); the README does not map these names to the declared test split. Do not infer that any is the held-out test. No blobs were fetched.
- The paper uses GenericsKB-Best for proposition sentences and says its one-million-plus entries combine 774,621 GenericsKB items with 246,247 synthesized items (§3.2–3.3 of JustLogic; §3.4 and footnote 5 of Bhakthavatsalam et al., 2020). The first-party [GenericsKB paper/data page](https://allenai.org/data/genericskb) traces its source to the Waterloo corpus, Simple Wikipedia and ARC, and says the Best subset also includes generated items from WordNet, ConceptNet and Aristo TupleKB. The separate [Aristo Tuple KB registry record](https://registry.opendata.aws/allenai-tuple-kb/) declares CC BY-SA. A community Hugging Face card declares GenericsKB CC BY 4.0, but the inspected first-party GenericsKB page does not resolve all upstream rights or explain how the compilation license interacts with those inputs. The JustLogic repository's MIT code license is not treated as sufficient clearance for every sentence.
- The JustLogic paper is distributed under CC BY 4.0 on arXiv; this is paper licensing, not an independent dataset-rights determination.

## Fit against existing evidence

| Question | Assessment |
|---|---|
| H1: representation with fixed mechanism | Conceptually possible, but the task offers few formal connectives with explicit surface templates; a direct parser may be nearly deterministic. The published 79.6% shortcut further confounds baseline adequacy. Any result would be specific to this propositional grammar, not historical FAUSTUS. |
| H2: high-performance representation to lightweight runtime | Not established. A model-assisted parser would still be in the online path unless its knowledge is compiled into an independently validated extractor. No extraction/update amortization is reported by this screen. |
| H3: classical versus lightweight model | Not currently interpretable because a trivial nonreasoning strategy reaches 79.6%, the formal language is propositional, and the exact test split is not identified by current release metadata. |
| Relation to FLDx2 / proof-depth work | The project already screened FLDx2 and ran R59/R60: its bounded propositional slice missed its frozen coverage gate at 5,776 rows; its safe-Horn slice had 613 qualifying train records versus a preregistered 10,000. R96 also parked standalone propositional proof-structure work as duplicative of existing H3 evidence. JustLogic adds natural-language variation and certificates, but its public scale and logical fragment do not clearly resolve those prior constraints. |
| Relation to FAUSTUS | It is an explicit deductive diagnostic, not a marker-passing or abductive text-inference benchmark. Its limitations make it a nonprimary alternative to the gated FAUSTUS/Natural Logic path. |

## Next action

Do not open JustLogic data or use its generator as a confirmatory benchmark under the current protocol. Continue the already selected FAUSTUS-adjacent line only when its independent review and resource gates clear; otherwise keep screening for a rights-clear, source-grouped natural-language inference task with an independent semantic oracle and no known shortcut that overwhelms the intended operation. No conclusion about the essential limits of legacy architectures follows from this candidate screen.

## References

1. Chen, M. K., Zhang, X., Li, Y., & Tao, D. (2026). *JustLogic: A Comprehensive Benchmark for Evaluating Deductive Reasoning in Large Language Models*. arXiv:2501.14851v3. DOI `10.48550/arXiv.2501.14851`; §§3–7, Appendix K.
2. Author release [`michaelchen-lab/JustLogic`](https://github.com/michaelchen-lab/JustLogic), pinned metadata commit `a8b1be3d6e4821435024665a66d655a5b88ff262`; README, root MIT LICENSE, recursive tree metadata only.
3. Bhakthavatsalam, S., Anastasiades, C., & Clark, P. (2020). *GenericsKB: A Knowledge Base of Generic Statements*. arXiv:2005.00660; DOI `10.48550/arXiv.2005.00660`; §3.4 and footnote 5.
4. Allen Institute for AI, [GenericsKB first-party data page](https://allenai.org/data/genericskb); AWS Registry, [Aristo Tuple KB license metadata](https://registry.opendata.aws/allenai-tuple-kb/).

Search discovery count: 38 Exa result slots across four search workstreams (three initial angles with 10 results requested each, plus one provenance follow-up with 8 results requested). Follow-up source-page fetches are not counted as search results.
