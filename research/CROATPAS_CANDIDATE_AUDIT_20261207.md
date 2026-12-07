# CroaTPAS as a typed semantic reasoning candidate

Date: 2026-12-07. Status: **METADATA/PAPER AUDIT ONLY; no package or corpus lines accessed.**

## Candidate and evidence

CroaTPAS is a Croatian/English corpus-derived lexicon of typed predicate-argument patterns. The ELRA catalogue reports 683 patterns for 180 Croatian verbs and 22,677 annotated corpus lines; within these it reports 109 metonymic subpatterns linked to 1,112 lines and 62 shifts. An earlier paper reports 101 verbs, 457 patterns, 106 metonymic subpatterns, and 1,052 lines. These are version/time differences, not interchangeable counts.

Primary sources:

1. Marini and Ježek (2019), “CROATPAS: A Resource of Corpus-derived Typed Predicate Argument Structures for Croatian,” CLiC-it 2019, [ACL Anthology 2019.clicit-1.35](https://aclanthology.org/2019.clicit-1.35/). Describes the resource, Croatian Web as Corpus provenance, semantic type slots, and planned access.
2. Marini and Ježek (2020), “Annotating Croatian Semantic Type Coercions in CROATPAS,” ISA-17, [ACL Anthology 2020.isa-1.6](https://aclanthology.org/2020.isa-1.6/). Reports 62 coercion types over 1,052 metonymic lines; see abstract and resource/annotation description.
3. ELRA catalogue, [CroaTPAS ELRA-M0108](https://catalog.elra.info/en-us/repository/browse/ELRA-M0108/), current metadata, scope, counts, and listed license terms.
4. Official project interface [croatpas.baisa.cz](https://croatpas.baisa.cz/), which could not be read by the available text fetcher; no claims about its current downloadable contents are made.

The core annotation is useful for H1: patterns associate a verb sense with typed argument slots, and coercion subpatterns capture an observed argument type shift without changing the verb sense. A possible fixed-executor task is to extract predicate sense, argument slot, observed source type, required target type, and selection/coercion status, then feed those structures to an unchanged typed rule executor. This is related to but not identical with Norvig View Application: no explicit competing views, constraint-repair witness, or agenda decision is documented here.

## Rights, split, and quality limits

ELRA lists **CC BY-NC 4.0** for both member and non-member academic/commercial categories at €0.00. This is a non-commercial license; the project must honor attribution and non-commercial restrictions. The catalogue describes annotated corpus lines derived from Croatian Web as Corpus, but this metadata audit cannot establish the exact package files, whether all source lines are redistributed, or whether the ELRA license covers every embedded source text. Therefore the license is clearer than for the BNC-derived Task 7 candidate, but exact artifact provenance and permitted public redistribution remain to be verified against the package manifest/license before download or row access.

No group-disjoint split was found in the inspected papers/catalogue. The 1,052 coercion lines are attached to only 62 shift types and a lexicon of 101 verbs in the older study; lexical/type leakage and repeated corpus-source contexts could dominate random splits. A future protocol needs verb- and source-document-aware partitioning, with held-out verbs or shift pairs stated as a separate generalization condition. Report type coverage and uncertainty at cluster level.

The papers report resource construction and annotation, not a modern baseline comparison for text-to-typed-structure acquisition. The 2020 study's 62 shifts/1,052 lines describe annotated coverage, not independently adjudicated test instances. Croatian-only proficiency and tooling also constrain a reproducible text-input experiment. No evidence here establishes historical cause or H2/H3 efficiency.

## Decision and next gate

**Decision: CONDITIONAL ADVANCE TO ARTIFACT METADATA AUDIT; NO DATA ACCESS.** The candidate has unusually direct typed-argument/coercion annotations and an explicit ELRA non-commercial license entry. Before any package download or row inspection, verify the exact ELRA archive manifest, version, embedded text provenance and license scope; preserve the license terms; determine whether data can be retained locally and which derived artifacts may be published. Then perform metadata-only source/verb/shift counts and assess whether enough source-document clusters exist for a preregistered split. If licensing scope or cluster independence fails, park it.

Potential preregistration, only after those gates:

- **H:** With executor fixed, improved learned extraction of sense/slot/type-shift structures raises exact end-to-end answer accuracy over a competent lightweight symbolic extractor on independent source-document and verb clusters.
- **T:** Compare A (source-defined lexical patterns), B (learned text representation), C (structured distillation), O (gold typed structures diagnostic only), and F/G lightweight neural comparators, using disjoint fit/dev/confirmation clusters and multiple seeds. Include all runtime parsing, matching, retrieval, reasoning, and output costs.
- **D:** Freeze task-specific accuracy margin and efficiency gates before confirmation; do not reuse the published split as sealed confirmation. Apply the project-wide default ≤1 percentage-point loss and ≥2× full-path speed only if candidate adequacy and sample size make those meaningful.
- **C:** gains may reflect verb memorization, source duplication, annotation artifact, or a weak baseline; Croatian morphology may account for apparent difficulty.
- **U:** No data file/license package was inspected, exact source-document IDs and split feasibility are unknown, and current counts are catalogue/paper claims only.

This audit is exploratory candidate selection, not an H1/H2/H3 result. It does not explain historical performance shortfalls.
