# R20 candidate audit: SemEval-2010 Task 8 for HDC/VSA

Reviewed: 2026-12-05. Status: **CONDITIONAL CANDIDATE; no dataset examples downloaded or inspected; no R20 protocol registered.** This audit was initiated after R19's MiniLM adequacy gate failed on explicit project-authored link phrases. No R19 input is reused for selection.

## Primary-source task evidence

- Hendrickx et al. (2010), “SemEval-2010 Task 8: Multi-Way Classification of Semantic Relations Between Pairs of Nominals,” Proceedings of SemEval 2010, pp. 33–38. DOI [10.18653/v1/S10-1006](https://doi.org/10.18653/v1/S10-1006), [ACL Anthology](https://aclanthology.org/S10-1006/), [PDF](https://aclanthology.org/S10-1006.pdf). The paper defines relation classification from a sentence with two marked nominal arguments and requires both relation class and direction. The label space consists of nine relation families plus Other, encoded as 19 directional labels. It documents difficult fine distinctions (including origin/destination and container/component/member) and annotator agreement variation. Its dataset creation used web-collected candidate sentences, pattern-guided sampling, two annotators and adjudication; the authors explicitly caution that productive search patterns may create homogeneity.
- The original SemEval-2010 official [data page](https://semeval2.fbk.eu/Data.html) lists Task 8 training and test downloads. The organizer's 2010 [call for participation](https://listserv.linguistlist.org/pipermail/corpora/2010-February/014915.html) states “All data are released under the Creative Commons Attribution 3.0 Unported license.” The original task release README wording is indexed in third-party copies as CC BY 3.0, but the exact README from the official archive and its checksum have **not yet been retrieved**. Before any example-level access, retrieve the official archive and verify its embedded license, split sizes, scorer and provenance. Do not use Kaggle/Hugging Face mirrors as the source of record.

## Candidate fit

A natural relation-classification task supplies short contextual inputs, directed nominal roles, and a historically defined multi-class label inventory. It can test whether modern offline representations help a fixed HDC/VSA class-prototype mechanism, and whether the HDC representation has any task-specific advantage over a competent lightweight neural classifier. Candidate comparison for a future registered screen:

- **A:** fixed lexical/character n-gram-to-hypervector encoding and class prototype memory, with a frozen update and similarity rule.
- **B:** pinned frozen MiniLM sentence vectors projected to bipolar hypervectors, then the exact same HDC prototype memory and query rule. Only the input representation changes relative to A for H1.
- **F:** word/character TF-IDF plus a linear classifier, as a conventional sparse comparator.
- **G:** a small MLP over the same MiniLM feature vectors, for a controlled H3 classifier comparison.
- **D:** a separately trained/high-capacity transformer relation classifier, if it can be fit under the available CPU/time budget and selected without using the blind evaluation split.
- **O:** gold relation label, only as a data/metric ceiling.

This is primarily a bounded H1/H3 relation-classification study; it does not exercise FAUSTUS marker propagation or demonstrate H2. B includes MiniLM encoding for a new input, so its complete path is not attention-free. A future H2 claim would require a separate attention-free input encoder/student and an all-in path comparison; it cannot be inferred from B's HDC head timings.

## Risks and preflight requirements

1. **Pretraining overlap:** the benchmark and test labels have been public since 2010. A pretrained encoder may have seen exact or close examples. No example-level exclusion manifest is expected. Report this as a material limitation; a public test result cannot establish uncontaminated generalization. Prefer a grouped split made from official training data for internal confirmation; keep official test unopened unless a later protocol explicitly justifies its use.
2. **Data rights:** the organizer's call states CC BY 3.0, but the exact official release README and any source-corpus attribution must be checked before distributing examples or adaptations. Carry attribution, license and modification notices. The paper describes sentences collected from the Web; this requires following the data release's terms for the corpus.
3. **Task/architecture fit:** classification alone is not a marker-passing or knowledge-graph reasoning task. It is directly relevant to relation representation and could test HDC/VSA's binding/class-prototype operations, but it cannot establish that HDC solves FAUSTUS's original semantic inference problem.
4. **Baselines:** use official scoring conventions and macro-F1 across directional classes; also report accuracy, per-class F1, confusion matrix and class support. Fix the directional encoding before fitting. Include class-balanced training and a sparse feature baseline; do not use a weak exact-cue parser as the only comparator.
5. **Contamination/leakage:** group duplicate/near-duplicate sentences and common argument-lemma patterns before creating any internal split. Do not tune on the official test. Record whether identical sentence strings or normalized argument-context patterns cross partitions.
6. **Compute and comparison:** first measure pinned model asset availability, tokenizer/ONNX compatibility, projected HDC memory size, inference implementation, and expected CPU runtime using development-only rows after protocol lock. Benchmark complete per-example cost including tokenization and transformer encoding, as well as the HDC/classifier-only cost. Do not claim attention-free deployment for B.

## Decision

SemEval-2010 Task 8 is a plausible **conditional natural-text H1/H3 candidate**, subject to retrieving and verifying the exact official archive README/license and designing a leakage-aware internal split. No data were accessed in this audit. Next action: finish this source/asset preflight, then either register a fresh training-only protocol with fixed H/T/D/C/U and separate H1/H3 criteria, or reject the candidate with the rights/compute reason recorded. Overall goal remains active.
