# R10 next-cycle candidate audit after R9

Reviewed: 2026-12-04. Status: **No new confirmatory experiment registered yet.** This audit uses only already archived Task 19 / HotpotQA findings and primary-paper literature. It does not access a new data split, call an external model, or download model weights.

## Research state and next question

R9 Task 17 has a positive learned-representation effect against an exact canonical cue parser on one generated paraphrase family (+17.03 pp, 95% CI +13.27 to +20.83), but B is only 0.6503 and fails the frozen adequacy floor; compiled C is 0.631 and fails H2's one-point equivalence condition. Its test is closed. The result shows representation sensitivity for this benchmark setup; it is not evidence that the representation is sufficient or that a historical architecture was limited by representation.

The best new research route is not another text-relation extraction run with the same teacher family. R7/R7b rejected FLAN-T5-small prompt outputs (0/20 valid) and REBEL's frozen mapping/teacher gate (precision 0.7957, recall 0.8627, answer accuracy 0.680). R8's WebNLG+ DistilBERT screen predicted no positive relations at its frozen threshold. These are bounded candidate failures. HotpotQA is licensed CC BY-SA 4.0, but the FLAN pretraining mixture lacks an example-level exclusion manifest; its prior viewed distractor validation split is also unavailable as blind confirmation.

Instead, use the already established Task 19 mechanism result as a bridge to an H1/H2 task that isolates *knowledge-graph construction/encoding* from graph execution. The source bAbI Task 19 train/validation members are licensed CC BY 3.0. Existing Task 19 graph parser and marker/BFS execution paths are fixed, and H3 against R-GCN already passed a narrow test-set gate (marker, BFS and R-GCN each 100%; marker/R-GCN 20.20× end-to-end on that host). That test is closed; any next split must be grouped from train material or generated afresh and preregistered, and claims must remain separate from the Task 19 H3 test outcome.

## Candidate: relation-specific ReLiK teacher — CONDITIONAL, not selected

Primary source: Orlando et al. (2024), “ReLiK: Retrieve and Link, Fast and Accurate Entity Linking and Relation Extraction on an Academic Budget,” arXiv:2408.00103v3, https://arxiv.org/abs/2408.00103; DOI 10.48550/arXiv.2408.00103. Relevant sections: §3 (retriever-reader), §5.1.1–5.1.2 (RE datasets/setup), §5.2 (results), and Appendix A.3–A.4 (efficiency). The paper's reader embeds text and retrieved relation descriptions in one DeBERTa-v3 forward pass; the retriever is E5-base with a relation-description candidate index. That full route has runtime encoders and a knowledge index. It may serve as an offline teacher only, never be counted as the lightweight deployment path.

For its RE task, paper §5.1.1 lists NYT (24 relation types; 60K train, 5K validation, 5K test) and CoNLL04 (5 types; 922 train, 231 validation, 288 test). Table 2 reports strict micro-F1: pretrained ReLiK is 75.4 CoNLL04 and 92.0 NYT; without its REBEL pretraining these are 71.2 and 91.8. Appendix/Table 3 gives five-seed CoNLL04/NYT statistics. The small benchmark fit and closed relation ontology suit a knowledge-to-graph task, but this teacher is not established as adequate for bAbI's four directional relations. Do not map entity-centric RE labels to spatial edges without a source/annotation-grounded contract.

License and full deployment footprint remain unresolved. The inspected ReLiK pipeline card is Apache-2.0, but it references reader/retriever child checkpoints with no separately verified license notices and requires a relation index. Paper §4.1.4 states its entity-linking retriever was pre-trained on BLINK and fine-tuned on AIDA; §5.1.2 says the RE Reader initializes on REBEL pretraining. The main text specifies 183M-parameter ReLiK-B reader / 434M ReLiK-L reader; its reported 289M total for B includes more than the reader. A complete operational teacher is therefore not assumed licensed, small, or clean from benchmark overlap. Do not download it until component-level licensing, task mapping and size are checked. It is likely unnecessary for a synthetic nonce/template H1 if a simpler frozen encoder or train-only extraction method suffices.

## Mechanism/task candidate: bAbI Task 19 grouped representation-transfer H1/H2 — PRIORITY TO DESIGN, not registered

This is a possible follow-on, not an extension of or retuning against the closed Task 19 test. The proposal in the original R10 audit to derive a fresh partition from `qa19_train` was invalid: this repository's previous feasibility and model studies already read and used that entire member, so no subset is independent of prior model exposure. Instead, use a **new project-generated synthetic corpus** from a frozen implementation guided by the source task/generator, with disjoint generator seeds and held-out surface templates. Keep this explicitly synthetic and do not use any existing bAbI Task19 train, validation, or test records for fitting, tuning, evaluation, or selection. First inspect original task semantics/generator at the primary-source level, then fix exact relation encoding and target-answer conversion. If the fresh generator cannot produce an independently auditable split, stop before model fitting and record `BLOCKED_SPLIT_DESIGN`.

Question: can a learned representation of *surface fact statements* improve a fixed directional graph mechanism on held-out story groups, and can a learned offline encoder's fact outputs be compiled into a compact graph representation with lower complete-path cost than an attention-free lightweight neural relation extractor? This would test H1 and H2 separately. H3 remains NOT_TESTED here; its prior Task 19 result is a separate bounded finding.

Potential groups, subject to a train-only feasibility and adequacy protocol:

| Group | Representation/input | Runtime mechanism |
|---|---|---|
| A | exact Task19 canonical parser | fixed marker propagation |
| B | frozen pretrained text embeddings plus fitted relation head | encoder + extraction + same marker |
| C | B fact labels compiled into directional edge tuples | tuple creation + same marker |
| E | directly learned lightweight character/subword fact encoder | encoder + same marker |
| F/G | attention-free small GRU / distillation baseline, only if validation adequate | full neural prediction |
| O | gold graph | fixed marker diagnostic only |

The prior Task 19 H3 test is unavailable for any threshold/model selection. Report the new split as internal grouped validation unless a genuinely untouched authorized split is documented. Do not create a second claim by silently relabeling it as official test. The bAbI generator has highly templatic surface forms; success may only test lexical cue extraction. The prior R9 four-direction teacher experiment is on Task 17 and closed; Task19's simpler graph mechanism and separate story IDs do not automatically make R9 inputs or outcomes reusable.

## ReLiK/REBEL paper cross-check and limits

REBEL original primary paper is Huguet Cabot & Navigli (2021), “REBEL: Relation Extraction By End-to-end Language generation,” Findings of EMNLP 2021, pp. 2370–2381, DOI 10.18653/v1/2021.findings-emnlp.204, https://aclanthology.org/2021.findings-emnlp.204/. §3 specifies autoregressive BART-large triplet generation (attention at inference); §4.1 and Tables 2–4 report relation extraction on CoNLL04, NYT, DocRED and ADE. The model's output is structured but uses a 406M-parameter BART-large; the authors explicitly call its footprint big and note planned BART-base. It is not suitable as an assumed lightweight extractor. Our R7b result already fails its frozen Task-specific gate. The model card's CC BY-NC-SA 4.0 terms are recorded in [`research/R7_TEACHER_CANDIDATE_AUDIT.md`](R7_TEACHER_CANDIDATE_AUDIT.md); no new use is proposed.

## Next actions, gates, and unresolved questions

1. Read the primary bAbI Task 19 paper/generator semantics and audit whether source facts have multiple paraphrase forms or only canonical templates. Record exact pages, allowed CC BY 3.0 transformation/attribution, and whether derived train-only material may be kept.
2. Construct and hash a story-grouped split using train only. Keep all previously viewed Task19 validation/test and R9 Task17 test closed.
3. Run an inexpensive train-only parser/label distribution and encoder candidate audit. Require teacher/representation adequacy on a separate inner train-only validation before registering H1/H2. Avoid ReLiK/REBEL until licensing, cost, and task fit gates pass.
4. Freeze H/T/D/C/U, matching CPU path and end-to-end measurement before any reserved partition use. Include fresh-input parsing/tokenization, edge extraction, graph construction, graph execution and answer formatting. Preserve offline teacher/extraction cost separately; amortization must declare expected number of future queries per compiled graph.
5. If no fresh split with independent labels can be justified from the source generator, choose a new licensed benchmark rather than weakening the gates.

## Split-exposure correction (2026-12-04)

The suggested reuse of bAbI Task 19 training stories for a new random split is withdrawn. Existing archived studies parsed the full licensed train member and trained baselines on it. A newly sampled subset of those records would not be a clean validation set. The follow-up must use fresh generator seeds and new generated examples; prior official Task 19 test material is not to be loaded. This correction changes only candidate design and makes no new empirical claim.

The resulting fresh-synthetic protocol is now preregistered in [`R10_TASK19_GENERATED_H1_H2_PLAN.md`](R10_TASK19_GENERATED_H1_H2_PLAN.md). It tests canonical-only training followed by held-out paraphrase templates in a multi-edge path-finding task. H1/H2/H3 remain separated; this cycle is NOT_RUN until its generator, runner, and independent verifier are committed.

No empirical claim is added by this audit. Overall objective remains active; H1/H2/H3 and historical-cause claims remain separate.
