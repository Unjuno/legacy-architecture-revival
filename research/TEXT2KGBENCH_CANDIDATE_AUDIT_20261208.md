# Text2KGBench candidate audit — 2026-12-08

Status: **SOURCE/METADATA SCREEN ONLY; NO DATA PAYLOAD DOWNLOADED OR PARSED; NOT READY TO PREREGISTER.** This is a new candidate lead for text-to-structure H1, not evidence for H1/H2/H3 or the overall architecture objective.

## H / T / D / C / U

- **H:** Text2KGBench may support a more natural text-to-typed-graph acquisition test than the small project-authored R104 templates because it pairs sentences with ontology-constrained triples across multiple domains. The currently public original version has source/license ambiguity and documented annotation/ontology defects; the 2025 reannotation is reportedly improved but is available only upon request. No currently inspectable release clears these gates.
- **T:** Search and inspect the primary Text2KGBench paper, its Zenodo record and official repository README, the 2025 Text2KGBench-LettrIA paper, and official GrailQA documentation as an adjacent lead. Compare target, annotation process, artifact availability, licensing, split independence, and fit to the project’s H1/H2/H3 boundary. Do not download or parse any dataset file.
- **D:** Keep as a **conditional H1 design lead only**. Do not advance to data access until an exact artifact/version, file-level source lineage, compatible distribution terms, split identity/contamination controls, and annotation-quality scope are established. A text-to-triple score alone would be an H1 structure-acquisition result; it would not establish H2 transfer, H3 executor advantage, or complete-path efficiency.
- **C:** The ontology is an input and the task directly targets relation extraction, so the architecture tested could be a model-based extractor rather than a classical inference mechanism. Existing annotations can reflect KG alignment or curation beyond the text. Dataset release notes, paper licensing, repository code licensing, and upstream text rights are distinct. The public original test and baseline outputs may be contaminated by prior exposure.
- **U:** No dataset bytes, rows, examples as data, split IDs, baselines, or models were accessed. A documentation page showed an illustrative example; it was not analyzed or reused. No rights determination, row-level quality finding, H1 protocol, or experiment follows from this screen.

## Candidate fit

Mihindukulasooriya et al. (2023), “Text2KGBench: A Benchmark for Ontology-Driven Knowledge Graph Generation from Text,” arXiv:2308.02357, Dataset DOI [10.5281/zenodo.7916716](https://doi.org/10.5281/zenodo.7916716). The paper defines ontology-guided extraction from text: given an ontology with concepts, canonical relations, domains/ranges and example pairs, produce sentence-grounded facts. It reports two resources: Wikidata-TekGen (10 ontologies, 13,474 sentences) and DBpedia-WebNLG (19 ontologies, 4,860 sentences). This is a credible H1 target for learning typed triples from raw language. It does not itself provide a downstream query workload or prove that marker passing, FAUSTUS, or another historical executor benefits from the extracted graph.

The 2025 Text2KGBench-LettrIA paper reports a full re-annotation of the 4,860-sentence DBpedia-WebNLG subset under refined ontologies and strict textual-evidence guidelines. Four domain experts independently annotated and reconciled differences. It reports 14,882 triples and improvements to entity/literal normalization, type fields, domain/range validation and text cleanup. This addresses limitations that make the 2023 original risky. However, the paper says the revised benchmark is available upon request to its authors; its paper-level CC BY 4.0 notice is not a license grant for the dataset itself. The corpus artifact, data terms, and split manifests were not publicly available in the reviewed sources.

## Rights, provenance, and quality gate

The 2023 release has unresolved, internally inconsistent license statements:

- The [Zenodo record](https://zenodo.org/records/7916716) describes the dataset as CC BY-SA 4.0, but its displayed short identifier says “CC BY 4.0.”
- The [official repository README](https://github.com/cenguix/Text2KGBench) says “Data License: CC BY 4.0,” while the same README states that the corpus derives from KELM/TekGen under CC BY-SA 2.0 and WebNLG 3.0 under CC BY-NC-SA 4.0.
- The official repository separately has an Apache-2.0 code license. That does not settle the dataset terms or override the cited upstream licenses.
- The 2025 [LettrIA paper](https://ceur-ws.org/Vol-4041/paper3.pdf), §1, says the revised dataset is available upon request. Its paper license does not settle rights to redistribute its revised source text and annotations.

The LettrIA authors specifically report that the original benchmark had inconsistent entity/literal normalization, ontology weaknesses, annotation errors, and grammatical errors. This gives a concrete reason not to treat the original’s nominal test labels as high-quality confirmatory targets without a scoped quality audit. The 2025 revision is more promising scientifically, but it cannot be evaluated here until an exact artifact and its governing terms are supplied through an authorized route. Its 4,860 sentences are derived from the same DBpedia-WebNLG source family already used in R8; exact row overlap is not established. Since R8 has opened development data, no overlapping sentence/record may be reused for R104-style selection or called a fresh independent split. Any future overlap check must be label-blind, preregistered, and must not inspect R8 closed/test rows.

## Experimental boundary if reopened

A future H1 should freeze one exact version, domains, ontology and split before data access. It should compare a strong deterministic extraction baseline, a sparse/lightweight learner, a modern teacher and a compact/structured transfer route on the same raw sentence plus ontology, measuring triple precision/recall/F1, entity/value normalization, type/domain/range validity, hallucinations and full input-to-graph cost. Any ontology-held-out or source-record-held-out split must be justified before scoring; public test exposure and model pretraining exposure must be disclosed.

H2 would separately test whether teacher-produced triples can be compiled into a compact typed representation and preserve answer quality with the full serving path charged. H3 would require a distinct query/execution workload and an adequate matched lightweight neural baseline. Text2KGBench does not supply those H2/H3 outcomes by itself. Do not add synthetic query labels after opening evaluation examples and describe them as dataset gold; any derived query task needs a new preregistration and independent oracle.

## Adjacent lead screened: GrailQA

The official [GrailQA page](https://dki-lab.github.io/GrailQA/) advertises 64,331 question/logical-form pairs and CC BY-SA 4.0 for the dataset. Its [specification](https://github.com/dki-lab/GrailQA/blob/main/Specification.md) describes natural-language questions, graph queries, SPARQL/S-expressions and Freebase execution. However, official test logical forms/answers are withheld and results are submitted to the authors; that blocks an independent reproducible confirmation using the public test. It is also a KBQA semantic-parsing benchmark rather than a direct test of FAUSTUS-style marker passing. Retain as a metadata lead only; do not substitute its hidden evaluator for the project’s independent evaluation requirement.

## Search and source record

Exa search used 51 returned-result slots across two passes (three broad candidate queries, then three source-targeted queries); six official/primary source pages were fetched directly. Search results were deduplicated and treated only as leads. Sources read: the [2023 primary paper](https://arxiv.org/abs/2308.02357), [Zenodo artifact page](https://zenodo.org/records/7916716), [authors’ official repository](https://github.com/cenguix/Text2KGBench), [2025 LettrIA paper](https://ceur-ws.org/Vol-4041/paper3.pdf), and official [GrailQA project/specification](https://dki-lab.github.io/GrailQA/). No corpus archives, repository clones, dataset viewers, split members, or model outputs were opened.

## Decision and next action

**Decision: `CONDITIONAL_H1_LEAD; NOT_READY_FOR_DATA_ACCESS`.** This is the first promising new lead in this screen, but no current artifact clears rights, public reproducibility and task-boundary gates. Continue with source-only work. Reopen only if an exact versioned LettrIA artifact with dataset terms is provided or the original release’s file-level/upstream rights are resolved and the original-label quality concern is addressed. Do not claim a Text2KGBench result or move it ahead of R75 until these conditions are met. Overall goal remains ACTIVE / NOT COMPLETE.
