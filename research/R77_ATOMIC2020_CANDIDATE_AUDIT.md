# R77 ATOMIC 2020 candidate audit

Reviewed 2026-12-06. Status: **CONDITIONAL ADVANCE TO A NEW, NARROW TASK DESIGN; NO DATA PAYLOAD OPENED.** This is metadata/literature screening only. It is neither an H1/H2/H3 result nor a revival claim.

## Sources and rights

Hwang et al. (2021), “(COMET-) ATOMIC 2020: On Symbolic and Neural Commonsense Knowledge Graphs,” AAAI 2021, [arXiv:2010.05953](https://arxiv.org/abs/2010.05953), [paper HTML](https://arxiv.org/html/2010.05953v2), [official code/data page](https://github.com/allenai/comet-atomic-2020), [Hub data card](https://huggingface.co/datasets/allenai/atomic). The official repository README states that the **code** is Apache-2.0 and ATOMIC 2020 **data** CC-BY; the Hub card identifies CC-BY-4.0. Keep attribution and license notices with any future derived research artifact. The paper warns that underlying events were collected from blogs, stories, and books and may contain violent or problematic actions; plan a content-aware sample and do not republish source rows unnecessarily.

## Original task and research fit

ATOMIC 2020 provides typed natural-language tuples `(head, relation, tail)` spanning physical-entity, social-interaction and event-centered commonsense. It has 1,331,113 tuples (1,076,880 train, 102,024 dev, 152,209 test; paper Table 11). The paper's COMET task is conditional natural-language tail generation from an input `(head, relation)`; its split ensures heads do not overlap across train/dev/test and caps dev/test heads at 500 tuples each (§5). It evaluates generated tails with text-generation metrics and human judgments on sampled outputs. The relation vocabulary is a symbolic input type and many event relations have causal/temporal flavor, but the benchmark itself is **one-hop knowledge completion**, not multi-step graph traversal, FAUSTUS, NARS, or an explicit logical entailment benchmark.

The paper reports COMET(BART) 84.5% accepted tail generations vs GPT-3 73.0% in human assessment (Table 6), with a 406M-parameter BART and a 175B-parameter GPT-3; it also reports automatic overlap/semantic metrics (Table 7). These are the paper's results, not measurements from this project, and cannot be compared directly with a marker-passing executor because the model generates plausible text and the executor would retrieve or compose typed graph records.

## Candidate task boundary

The useful experiment is **not** “run marker passing on ATOMIC and compare with COMET as if they solved the same problem.” Instead, use the released typed tuples as a knowledge base and define a separate task before reading any rows: given a held-out event/head and a relation family, acquire a compact symbolic representation from the raw text/learned relation structure, then answer registered bounded multi-hop or path-composition queries over the induced local graph. This would need a newly generated/query-labeled task derived solely from licensed training material and an independently held-out source-head partition; it must not consume official dev/test for selection. Relation semantics must be separately reviewed because many edges are defeasible “likely” commonsense, not hard implications. A typed lookup or one-hop query is a retrieval baseline and does not test multi-step inference.

The primary paper defines `Causes` as a causal relation, `HasPrerequisite` as a requirement, `isAfter`/`isBefore` as likely temporal order, and `HasSubEvent` as event-internal structure (Appendix A; Table 9). It also explicitly describes much of ATOMIC knowledge as “sometimes or likely true” and context-dependent/defeasible (§4 discussion). The paper supplies no transitivity or path-composition axioms. Therefore raw chaining such as `A Causes B` and `B Causes C` ⇒ `A Causes C` is **not justified**. Any future reasoning task needs an independently argued task-specific semantics and human-reviewed rule set, preferably with explicit context conditions. Without that, R77 must be parked before any training or test access.

Potential H/T/D/C/U (to be refined in a preregistration before any payload access):

- **H:** With a frozen lightweight path/marker executor, a modern offline extractor/structure learner improves answer quality over a lexical or manually specified relation representation on new source heads; independently, after knowledge transfer, the full text-to-answer route can match a teacher within the registered margin while reducing runtime/storage. A separate H3 must compare the fixed executor with an adequate small MLP/neural model on exactly the same inputs.
- **T:** First pin the author data/code revisions and inspect metadata/file inventory only. Then read train only to establish schema, head-group counts, relation coverage, duplicate/leakage structure, task semantics, and a subset with defensible composition semantics. Freeze a new group split by normalized head/event and a held-out task/query generator; independently verify every gold answer using a separate implementation. Establish teacher/parser and small-neural adequacy on train-derived validation. Score one untouched, head-disjoint partition once, using several seeds and bootstrap intervals; separately record extraction/model creation, online text parsing, structure lookup/update, inference, and decoding costs.
- **D:** Advance only if an independently verified multi-hop query is supported by actual licensed graph structure, every relevant source head is group-disjoint, and train-only gates pass. Report H1, H2 and H3 separately. A result that only repeats the paper's one-hop `(head, relation) → tail` task is not a classical reasoning advantage. Require complete route timing, artifact bytes/RSS, exact hashes, no external model calls at inference, and no unseen-set adaptation.
- **C:** Apparent gains may come from retrieval of stored triples, relation-label leakage, duplicate head/event variants, or the graph's explicit answer edges. Weak performance may reflect noisy/defeasible relation coverage or an invalid composition rule rather than an executor limit. COMET's reported result includes pretrained language knowledge and a different output objective; it is not a matched execution baseline.
- **U:** Corpus payload hash/revision, exact duplicate and near-duplicate head leakage, relation-frequency tail, multi-hop coverage, lack of primary-source composition axioms for event relations, provenance granularity of underlying text, and compute availability for training a competent teacher remain unresolved until a train-only preflight.

## Decision

**Advance to task-definition review only; do not open payload yet.** Rights and head-disjoint split are promising, but the source supplies no relation-chain axioms and expressly treats much event commonsense as likely/defeasible. First determine whether an independently reviewed, bounded event-reasoning task can be defined without pretending those edges are strict implications. If not, park R77 as a knowledge-completion-only benchmark. Do not use COMET's published dev/test outputs or ATOMIC payload yet. Preserve H1/H2/H3 as separate questions and keep the overall objective ACTIVE.

## Evidence checked

- Primary paper: abstract, §§3–5, Tables 6, 7, 11; retrieved with Firecrawl paper reader.
- Official GitHub README: citation, repository map (including split generation code), Apache-2.0 code and CC-BY data notice, checked using GitHub file fetch/search.
- Hugging Face metadata/card: CC-BY-4.0 tag, 3 splits, content warning; no split structure operation or example preview was available through the active connector.
- Paper Appendix A / Table 9: relation meanings; §4 discussion: commonsense tuples are often likely/defeasible; no path-composition axioms identified.
- No corpus row, model output, or source-document text was opened in this audit.

