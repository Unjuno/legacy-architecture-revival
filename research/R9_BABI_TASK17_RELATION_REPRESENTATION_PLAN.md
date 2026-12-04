# R9: bAbI Task 17 relation representation and compiled symbolic runtime

Status: **REGISTERED — NOT_RUN** (2026-12-04). Scope: a controlled synthetic H1/H2 screen. It does not close the overall project or establish a historical failure cause.

## Provenance and prior access

Use Facebook, Inc., bAbI tasks v1.2 English Task 17 (`en/qa17_positional-reasoning_train.txt`, `..._test.txt`) from the archived official-source tarball, SHA-256 and license recorded in `data/third_party/babi_v1.2/README.md`. The embedded source license is CC BY 3.0. Cite Weston et al. (2015), *Towards AI-Complete Question Answering: A Set of Prerequisite Toy Tasks*, arXiv:1502.05698, https://arxiv.org/abs/1502.05698. Preserve attribution and identify generated transformations. The official Task 17 test member has not been opened. Existing Task 19 results/test are unrelated and remain closed.

An exploratory train-only profile on 2026-12-04 found 125 stories, 250 declarative facts, 1,000 yes/no questions (505 yes, 495 no), and four direction relations in canonical phrasing. A few opening English training lines were inspected during candidate triage. Therefore Task 17 train is not treated as an untouched evaluation set; split it by story ID before fitting. No Task 17 official test payload was accessed.

## Scope and question

Task 17's intended positional reasoning is a suitable structural test but its canonical relation lexicon is too easy to hand-code. This protocol makes the representation intervention explicit: preserve entities, subject/object order, question parsing, and the downstream spatial relation closure while applying deterministic, meaning-preserving paraphrases only to fact relation spans. The held-out paraphrase lexicon is fixed here before model fitting. Conclusions are synthetic and limited to this generated paraphrase family.

## Independent hypotheses

- **H1 (representation):** A pretrained DistilBERT encoder fine-tuned on canonical Task 17 relation sentences will recover held-out directional paraphrases better than a frozen exact-cue symbolic parser, improving downstream answer accuracy with the same fixed graph reasoner.
- **H2 (transfer/runtime):** Compile the fitted classifier's labels for the finite, preregistered paraphrase cue inventory into a compact exact phrase table. The table-backed parser plus the same reasoner will retain answer accuracy within 1.0 percentage point of B and use at least 2× less complete-path batch-1 median time and lower runtime model bytes/peak RSS than the B encoder route.
- **H3:** NOT TESTED. A later task must compare against an adequate, equivalently tuned light neural baseline; this protocol does not claim a classical advantage.

## H/T/D/C/U

- **H:** H1 and H2 as stated above, evaluated independently. H1 uses only training-fold labels and held-out paraphrase cues. H2 compares B and its compiled cue-table transformation C on identical inputs and fixed inference semantics.
- **T:** Parse the official train member only. Split 125 story IDs into 100 train / 25 development using SHA-256 order of `R9-task17-story-v1:<story-id>` (ascending; first 100 train). Derive four relation labels from the canonical train statements. Use the frozen Hugging Face `distilbert/distilbert-base-uncased` revision `12040accade4e8a0f71eabdb258fecc2e7e948be` (Apache-2.0) as a frozen contextual encoder and fit a linear four-class head on its sentence embeddings; cite Sanh et al. (2019), “DistilBERT, a distilled version of BERT: smaller, faster, cheaper and lighter,” arXiv:1910.01108, https://arxiv.org/abs/1910.01108. Train seeds 17, 23 and 41; 100 epochs over the cached train-fold embeddings, batch 32, AdamW 1e-2, no augmentation. Only the small linear head is task-trained; the frozen encoder retains its full runtime cost. Generate paired canonical and paraphrased fact variants for each fixed dev story. Paraphrase cues (cue-only replacement; subject/object/order unchanged): `above`→`higher than`, `below`→`lower than`, `to the left of`→`on the left side of`, `to the right of`→`on the right side of`. The exact mapping is fixed; all four are generated deterministically per fact. Questions retain their original wording. A parses only the four canonical cues, B classifies the relation of the fact sentence, O receives gold relations. Run the same fixed closure: `above` and `below` are inverse vertical predicates, `left` and `right` inverse horizontal predicates; compute transitive closure separately per axis; answer canonical yes/no relation queries from closure, and answer false for unentailed relation atoms (closed-world benchmark convention). No cross-axis composition.
- **D:** Report relation macro-F1, exact downstream query accuracy, per-story paired differences and 95% hierarchical seed/story-bootstrap CIs for canonical and paraphrased conditions (resample the three seeds, then stories within each selected seed; 10,000 draws, fixed bootstrap seed 20261204). H1 PASS only if on paraphrased dev B's query-accuracy gain over A is ≥10 pp, lower 95% CI >0, and B query accuracy ≥0.95; FAIL if the gain CI upper bound ≤0 or B <0.85; otherwise UNCERTAIN. The gold O path must be ≥0.99 or the parser/oracle fixture fails. Do not access the official test unless the implementation, verifier and thresholds are frozen and a fresh test authorization is recorded in the experiment plan; if dev gate fails, official test remains NOT_RUN. H2 PASS only if C's accuracy is within 1.0 pp of B on the paired paraphrase queries, the lower 95% CI for B-minus-C accuracy is above -1.0 pp, complete-path median latency ratio B/C ≥2.0 over 10,000 repeated frozen dev inputs, and C has smaller parser table bytes and lower process peak RSS. Include tokenization, phrase matching, graph build, closure, and answer decode in both paths. H2 FAIL if equivalence or either resource gate fails; otherwise UNCERTAIN.
- **C:** A is a strong task-informed exact canonical cue parser and may be at ceiling on canonical input; that is expected and demonstrates why the paraphrase intervention is required. B uses a pretrained language representation and may have seen generic directional phrases during pretraining. C is a finite-vocabulary compiled mapping, not open-vocabulary generalization. Entity extraction is controlled by the benchmark's fixed entity grammar and is not part of the learned intervention. Same stories may contribute repeated questions, so bootstrap at story level.
- **U:** bAbI is generated synthetic data; only 125 source train stories, four relation labels, four fixed paraphrase transformations and a single small encoder are tested. Pretraining corpus details and generic lexical knowledge are not fully auditable. A fixed paraphrase list does not establish real-text semantic parsing, scalability, robustness to entities/coreference/negation, or energy efficiency. H3 and history remain open. No official test inference or tuning is allowed in this cycle.

## Comparisons and measurement boundary

| Group | Representation | Runtime |
|---|---|---|
| A | Canonical train-cue rules | Fixed symbolic extraction + relation closure |
| B | Fine-tuned DistilBERT relation labels | Encoder + extraction + same closure |
| C | B predictions compiled for the frozen cue inventory | Exact phrase-table extraction + same closure |
| O | Gold directed relations | Same closure; diagnostic only |

Record training seed, story IDs and split hashes, source/checkpoint revision and terms, Python/dependency/backend/hardware/thread counts, complete predictions, raw per-story paired outcomes, training time, offline compilation time, end-to-end batch-1 wall time, serialized runtime bytes and peak RSS. Timing is descriptive and host-specific; use the same process and CPU backend, warm-up and 50 repetitions for every development story in alternating route order (10,000 query answers total), report median and hierarchical seed/story-bootstrap uncertainty. Offline teacher weights and training costs are reported separately. Do not compare a warm table lookup with a cold encoder path.

## Stop rules and next work

If data parsing, oracle, or O checks fail, preserve a NOT_RUN/INVALID record; do not train or access test. If H1 fails, archive the negative result and move to a different representation/task hypothesis. If H1 passes but H2 fails, do not call the result lightweight. If both pass, H3 still needs a new adequate lightweight neural baseline and separate preregistration. Overall goal remains active in every case.

## Reproduction contract

Runner and independent verifier must be committed before any model/data run. They must not share parsing/closure implementation code. The official test member remains untouched. Exact frozen source revision, run command, environment, full raw outcomes, checksums, verifier attempts and all failures must be archived; no run may overwrite an existing result folder.

## Frozen implementation and commands

Dependencies are pinned in `experiments/babi_task17/requirements.txt`. Runner: `experiments/babi_task17/run.py`; independent verifier: `scripts/verify_babi_task17_r9.py`. Commit both before execution, then run `python experiments/babi_task17/run.py --run results/babi_task17_r9_YYYYMMDD_r1 --commit <frozen-commit>` followed by `python scripts/verify_babi_task17_r9.py --run results/babi_task17_r9_YYYYMMDD_r1`. The verifier independently reopens only the train archive member, reconstructs the story split and predictions from the saved linear heads and pinned frozen encoder, and recomputes graph answers, gates and uncertainty. The official test member is not a runner input.
