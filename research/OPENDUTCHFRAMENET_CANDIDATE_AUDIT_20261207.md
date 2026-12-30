# Open Dutch FrameNet as a text-to-graph candidate

Date: 2026-12-07. Status: **PAPER / OFFICIAL RELEASE PAGE / REPOSITORY-METADATA AUDIT; no corpus payload accessed.** This is a candidate screen, not an H1/H2/H3 experiment.

## Fit to the research objective

Open Dutch FrameNet is a stronger text-to-structured-knowledge candidate than a stand-alone metonymy classifier. Its annotations link in-text mentions to Wikidata entities or event instances and assign FrameNet frames and frame elements. The annotation scheme therefore offers graph-shaped targets grounded in event instances, with participant roles, and can support a bounded H1 study of acquiring structured event knowledge from text. It does not annotate Norvig-style constraint violations, view mappings, or accepted/deferred View Application decisions; it is a knowledge-acquisition resource, not an inference oracle.

Primary sources:

1. Remijnse, Vossen, Fokkens, and Titarsolej (2022), “Introducing Frege to Fillmore: A FrameNet Dataset that Captures both Sense and Reference,” *Proceedings of LREC 2022*, pp. 39–50, ACL Anthology [2022.lrec-1.5](https://aclanthology.org/2022.lrec-1.5/), PDF [2022.lrec-1.5.pdf](https://aclanthology.org/2022.lrec-1.5.pdf). See §2.4 (annotation process), §3 (event instances/reference texts), and §5 (agreement/results).
2. Official [Dutch FrameNet data releases](https://dutchframenet.nl/data-releases/).
3. Maintainer project overview: [Open Dutch FrameNet, CLTL archive](https://cltl.github.io/resources/dutchframenet/); integration repository: [cltl/OpenDutchFrameNetData](https://github.com/cltl/OpenDutchFrameNetData).

## Release-specific findings

The official release page currently states:

- **Release 1.2:** 326 annotated reference texts: 276 Dutch and 50 English; 27,533 mentions, 574 frames, and 7,457 mention instance-links across both languages. It provides NAF XML, a FrameNet lexicon and Wikidata-derived SEM structured data, and declares CC BY 4.0. The page describes texts referring to real event instances and their structured data. Only 50 English texts are reported, and the number of independent English event-instance clusters is not stated in the release summary.
- **Release 2.1:** 159 Dutch texts describing only two incidents (Utrecht shooting and MH17), declared CC BY 4.0. Its repeated-document structure is useful for within-incident framing studies but cannot support independent event-cluster confirmation across those two incidents; it is not English.
- **2022 paper / release 1.1:** the article is itself CC BY-NC 4.0 and describes release 1.1 as CC BY-SA 4.0, with 214 texts (42 English, 172 Dutch), 18,960 mentions, and 5,068 instance-links. The current official release page says CC BY 4.0 for release 1.1, creating a license discrepancy for that version. Release 1.2 is separately declared CC BY 4.0 on the current official page. Do not transfer terms across versions; resolve the r1.1 discrepancy before using that release.
- **Maintainer integration repository:** the public repository describes a curated integration of project data; its root README gives no license statement. The CLTL overview reports 975 English human-annotated texts in a larger aggregate, but the relationship of that aggregate to official releases 1.2/2.1, its exact artifact-level license, human-annotation provenance, and split boundaries are not established by the repository README. Do not infer that release 1.2's CC BY 4.0 statement covers this larger aggregate.

The multilingual FrameNet Corpus (mFNC) project publicly describes a Dutch FrameNet train/valid/test export. Its Dutch conversion script at commit [`596987d2ca81472abdfcee5f08256b8abee3ba8c`](https://github.com/beatrice-f/mFNC/blob/596987d2ca81472abdfcee5f08256b8abee3ba8c/data/generate_dutch_framenet.py) was reviewed as source only. It filters to Dutch NAF, collapses annotations into rows by surface sentence, keeps semantic roles only when their spans are in the same sentence as the predicate, writes only the source NAF filename in row metadata, and creates an iterative multilabel stratification over sentence rows (70/10/20), not event-instance or document groups. That export therefore cannot be used as an independent event-cluster test and does not preserve the original instance-link target. This finding is about converter code, not the underlying corpus labels. Any suitable task needs the raw NAF version and a new event/document-grouped serializer and split, or must be parked.

The official release material supports a clear access path for release 1.2, but any future use still needs an artifact-specific rights review, source attribution, and confirmation that Wikipedia/Wikidata-derived inputs and annotations are covered as represented. The 2022 paper states that reference texts are retrieved from Wikipedia for Wikidata event instances; this provenance must be honored in any public artifact.

## Experimental constraints

- No official train/dev/test split was identified in the release descriptions. Any H1 protocol would need a fresh split grouped by real-world event instance and source document, with all references for one event kept together. The known public annotation cannot be treated as a sealed confirmation set after it has been opened for development or published.
- The annotation process presents structured event-instance data to annotators. A fair operational task must specify whether that data is available at runtime. If it is, the task is reference-text-to-known-event graph alignment; if it is not, the model must acquire the event identity and graph from text. These are different estimands and cannot be mixed.
- The annotations combine FrameNet frame/FE labeling with reference-to-entity/event links. They do not directly supervise every structured property in Wikidata, nor do they define a closed-world entailment or constraint-repair oracle. H1 should score only the annotated graph projection; a separate fixed reasoner can consume it only if its inputs and outputs are independently specified.
- With only 50 English texts in release 1.2, the effective number of independent event instances may be too small for multi-seed cluster-bootstrap confirmation. Count independent event/document clusters from metadata before payload use and set the minimum cluster floor in advance. Do not use thousands of mention annotations as if they were independent samples.
- H2 requires a separately registered attention-free student or structural conversion, including encoder/extraction cost offline and the complete text-to-answer path online. H3 requires an independently adequate lightweight comparator on the same graph/query. Neither is tested here.

## Decision and next gate

**Decision: `ADVANCE_TO_METADATA_AND_SPLIT_FEASIBILITY_AUDIT`; no data payload access.** This is presently more promising for the overall text-to-knowledge objective than SemEval Task 7 because it directly provides reference links plus frame-role structure and an explicit CC BY 4.0 release statement for 1.2. It is not yet ready for preregistration: release 1.2 has only 50 English texts and an unknown number of independent clusters, while the larger 975-English-text aggregate has unresolved version/license boundaries.

The next action is metadata-only: bind a specific version to a specific license, count eligible independent English event/document clusters and primary annotation coverage without opening text or labels, and test whether a fresh grouped split can meet a preregistered uncertainty floor. Do not use the published mFNC sentence split for independent confirmation. If the raw licensed English NAF lacks enough independent event clusters or the relevant instance-link annotations, park the H1 route. Do not blend release versions, infer confirmatory adequacy from mention counts, or call FrameNet role extraction a FAUSTUS inference result.

