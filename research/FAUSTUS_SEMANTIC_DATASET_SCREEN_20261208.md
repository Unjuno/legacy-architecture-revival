# Source-only screen: licensed semantic reasoning and graph targets

Date: 2026-12-08. Status: **candidate screen only; no payload downloaded, opened, or parsed; no benchmark selected or registered.** This source-only review asks whether a task can test language-to-structure acquisition for multi-step semantic reasoning, with defensible text/annotation rights, independent evaluation, and a feasible fixed-executor comparison.

## H / T / D / C / U

- **H:** Some existing natural-language reasoning datasets may offer better construct validity than R107's candidate-collision-only task, but only a candidate with clear rights for both text and annotations and non-leaky source-group evaluation is eligible to advance.
- **T:** Search and inspect primary papers, author/official dataset pages, and official code/repository metadata. Record construct, label provenance, split unit, and separate corpus/annotation/code licensing. Do not fetch any dataset payload.
- **D:** EntailmentBank is the strongest construct match found: its primary paper defines 1,840 multi-step entailment trees and reports 5,881 steps, with expert-authored intermediate conclusions and sentence premises. It is **not data-ready**: the official download page exposes version folders but no data license in the page content reviewed; the paper's arXiv CC BY 4.0 metadata applies to the paper, while the official evaluator repository's Apache-2.0 LICENSE is code licensing. The primary paper says questions come from ARC and facts from WorldTree V2. The official Explanation Bank page says WorldTree V2 is intended to be paired with AI2 Mercury Licensed questions requiring an EULA, but that statement does not prove EntailmentBank's ARC-derived question component is Mercury. The exact rights attaching to each released EntailmentBank component remain unresolved. No files were requested.
- **C:** ESTER supplies a real semantic-relation task with 6,018 questions from 1,887 passages, 1,471 author-validated evaluation questions, passage-based dev/test splits, and reported Fleiss' κ=0.794. However, its target is event-relation question/answer spans rather than a compositional inference graph or accepted proof structure. Its official paper says passages were selected from TempEval-3. The ESTER GitHub README describes the train/dev/test data but displays no dataset license; the TempEval-3 package is mixed-origin, and at least TimeBank 1.2 is distributed under an LDC user agreement. A source-row provenance/licensing audit would be required before any data use. The CIDER metadata lead also describes human-annotated dialogue triplets, but the official page inspected did not establish a rights-cleared text+annotation release, so it is not advanced.
- **U:** Metadata-only inspection cannot establish the license terms embedded in downloadable archives or row-level text provenance. Public splits may also have been exposed in training or benchmark use. Neither candidate has passed source-disjointness, contamination, rights, full-route budget, or independent adjudication checks. No performance evidence or architecture inference follows.

## Candidate comparison

| Candidate | What it measures | Evidence quality | Rights / split status | Decision |
|---|---|---|---|---|
| EntailmentBank | Given a hypothesis and candidate facts, predict multi-step entailment trees; the closest screened match to language-to-structured-proof acquisition | Expert-authored and separately reviewed entailment steps; 1,840 trees / 5,881 steps in the v3 paper | Official download page does not state a data license in the reviewed page; paper and code licenses do not automatically cover corpus; ARC/WorldTree components require exact rights mapping; public fixed splits and possible benchmark exposure | **Promising, blocked before payload** pending written rights clarification/component provenance and a source-disjoint evaluation plan |
| ESTER | Answer natural-language questions about causal, conditional, counterfactual, sub-event, and co-reference relations between text events | 6,018 questions, 70 workers, 1,471 co-author-validated eval rows; κ=0.794; evaluation split by passage | Official repository README has no data-license statement; passages derive from TempEval-3, a mixed corpus with source-specific terms; source rows need mapping | **Do not advance as the primary architecture task**; potentially useful as a narrow semantic-relation subtask only after rights audit |
| CIDER | Dialogue-level commonsense relation triplets and NLI/span tasks | Paper describes human curation and independent validation | The official project page inspected did not establish rights for source dialogues and annotations | **Hold**; no payload access |

## Research consequences

1. Keep R107 narrow: it tests supplied-structure candidate collision generation under a transcription of Norvig Tables 2–3, not accepted inference semantics or language parsing. Its additional mechanics checks do not change that construct boundary.
2. R75 remains the nearest FAUSTUS-aligned path in the existing queue, with human semantic, trigger/tag, and overlap decisions still outstanding. Those required decisions cannot be replaced by this agent's own source audit.
3. EntailmentBank should be the next external candidate if its custodians clarify data licensing and a genuinely independent split is defensible. Until then, do not download, sample, or parse its archives.
4. Do not use ESTER as a shortcut to an architecture claim: relation QA would test a different operation and currently lacks verified end-to-end rights for the released text.

## Sources

- Dalvi et al. (2021), “Explaining Answers with Entailment Trees,” EMNLP 2021, DOI [10.18653/v1/2021.emnlp-main.585](https://doi.org/10.18653/v1/2021.emnlp-main.585); arXiv [2104.08661](https://arxiv.org/abs/2104.08661), especially §§3.1–3.3 and §4. The paper describes 1,840 trees, 5,881 entailment steps, ARC questions, WorldTree V2 facts, and expert construction/review. Its arXiv CC BY 4.0 record is a paper license, not evidence of data rights.
- Official EntailmentBank landing page: [allenai.org/data/entailmentbank](https://allenai.org/data/entailmentbank) (version folders listed; no data license statement visible in the page content reviewed).
- Official evaluation repository: [allenai/entailment_bank](https://github.com/allenai/entailment_bank) and its [LICENSE](https://github.com/allenai/entailment_bank/blob/main/LICENSE) (Apache-2.0 for repository code).
- Official Explanation Bank page: [cognitiveai.org/explanationbank](https://cognitiveai.org/explanationbank) (WorldTree V2.1 is described as intended to pair with AI2 Mercury questions requiring an EULA).
- Official WorldTree V1 license notes: [clulab/worldtree-api/README_LICENSES.md](https://github.com/clulab/worldtree-api/blob/master/README_LICENSES.md) (source-specific terms include a non-commercial, non-distribution license for Mercury questions and CC BY-SA for reused Aristo Tablestore material; this is a warning about component provenance, not a determination of EntailmentBank rights).
- Han et al. (2021), “ESTER: A Machine Reading Comprehension Dataset for Reasoning about Event Semantic Relations,” EMNLP 2021, DOI [10.18653/v1/2021.emnlp-main.597](https://doi.org/10.18653/v1/2021.emnlp-main.597); arXiv [2104.08350](https://arxiv.org/abs/2104.08350), especially §§4–5. Reports 6,018 questions, passage-level dev/test split, 1,471 author-validated evaluation examples, and Fleiss' κ=0.794.
- Official ESTER repository: [PlusLabNLP/ESTER](https://github.com/PlusLabNLP/ESTER) (README describes data splits and fields; no dataset license statement was present in the inspected README).
- TempEval-3 data description and licensing record: [Figshare dataset page](https://figshare.com/articles/dataset/TempEval-3_data/9586532) (CC BY 4.0 statement for the hosted package); original TempEval-3 paper [arXiv 1206.5333](https://arxiv.org/abs/1206.5333) describes reused TimeBank/AQUAINT and Gigaword-derived silver sources. Source-specific row provenance is still needed for ESTER.
- Ghosal et al. (2021), “CIDER: Commonsense Inference for Dialogue Explanation and Reasoning,” SIGDIAL 2021, DOI [10.18653/v1/2021.sigdial-1.33](https://doi.org/10.18653/v1/2021.sigdial-1.33); official [project page](https://cider-task.github.io/cider/).

## Search coverage

Source discovery used three angles: multi-step proof datasets, event-semantic relation datasets, and exact license/provenance checks. The Exa searches requested 124 result slots in total; this is search coverage, not 124 individually validated sources. The claims above are grounded in the primary/official sources listed.

Overall objective remains **ACTIVE / NOT COMPLETE**. No dataset was accessed, and no H1/H2/H3 experiment was run.
