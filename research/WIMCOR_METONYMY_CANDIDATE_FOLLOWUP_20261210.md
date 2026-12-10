# WiMCor metonymy candidate follow-up

Date: 2026-12-10. Status: **ADVANCE_TO_RELEASE_AND_SPLIT_DESIGN_ONLY; NO DATA PAYLOAD ACCESSED.** This source audit follows the blocked R75/R83 semantic-review gates and screens a possible natural-language-to-referent task. It does not register or run H1/H2/H3 and does not claim full FAUSTUS View Application coverage.

## H / T / D / C / U

**H — candidate hypothesis.** WiMCor may support a bounded H1 study of mapping a contextually used location name to a specific referent entity, a structured output that is closer to metonymy interpretation than binary metonymy detection. It is not yet established that a rights-clear, source-disjoint, quality-adequate corpus release is accessible.

**T — minimum source audit.** Inspect the primary paper and its linked author repository, but do not fetch repository sample files or any full-corpus payload. Record the corpus construction, target labels, human quality review, data/code license distinction, current author-repository tree, and split description. Search for a first-party full-corpus route and any documented split unit.

**D — decision.** The primary paper states that WiMCor contains 206,000 instances from 5,404 metonymic pairs and that its fine label identifies a specific Wikipedia article. It explicitly states the data are CC BY-SA 3.0 Unported, separate from GPLv3 code. The paper reports a 60/20/20 train/validation/test division but does not specify the assignment method or grouping unit in the reviewed text. Its automatic annotations received a limited 200-example review: two computational-linguistics students both judged all labels correct on 177/200 instances (88.5%); the paper reports Cohen's κ=0.05 and PABAK=0.78. The author-linked repository currently contains code and ten small train/test sample files, but no 206,000-instance full XML/CSV/JSON corpus or release asset. Therefore **do not advance to data access or model work**. Advance only to resolving the full author-controlled release and designing a split by metonymic pair, target article, and source document before any payload is opened.

**C — competing explanations.** A fine article label may be automatically inherited from the source hyperlink rather than independently adjudicated as the sentence's intended reading; the 200-item review cannot establish the correctness of all targets or all label granularities. An unspecified row partition may put the same metonymic pair, anchor, target article, and source document on both sides, making the reported split unsuitable for generalization. The task is referent resolution and does not itself specify the role violation, stored V mapping, or repair/selection decision required by FAUSTUS View Application. Strong performance would be H1 evidence for this bounded resolution task only.

**U — uncertainty.** No exact full-data URL, archive hash, split manifest, per-row source identifiers, or dataset-level rights file was obtained. The paper's license statement is primary evidence for its released data, but the exact downloadable files and required attribution package remain unavailable for verification. The random review is small and binary; the calculated Wilson 95% interval for the 177/200 joint-positive-review rate is 83.3%–92.2%, but this is not a confidence interval for semantic truth. No corpus rows, examples, model artifacts, or benchmark splits were accessed or used.

## Construct and source findings

Mathews and Strube, “A Large Harvested Corpus of Location Metonymy,” LREC 2020, pp. 5678–5687, [ACL Anthology landing page](https://aclanthology.org/2020.lrec-1.697/) and [paper PDF](https://aclanthology.org/2020.lrec-1.697.pdf). The paper's §§3.2–3.4 describe pairs of Wikipedia articles sharing a location-name anchor, including location-for-institution/team/artifact/event pairs. It generates sentences by replacing a hyperlink to a target article with the shared location anchor; each instance has coarse, medium, and fine labels, with the fine label being a specific Wikipedia article. §3.4 reports the 206K corpus and 60/20/20 row partition, without specifying split assignment/grouping in the reviewed text. §4.1 describes the 200-instance review; §5 treats the released benchmark as metonymy-resolution classification.

The paper says the data are CC BY-SA 3.0 Unported and separately says the extraction code is GPLv3. Its footnote links to the author repository [nlpAThits/WiMCor](https://github.com/nlpAThits/WiMCor). The repository's root README describes code and “a few annotated files” alongside it; the machine-readable repository license is GPL-3.0 for code. The current `master` branch points to commit `f9c0456fcd39d2a42b9c3b5839b992488295dee9`. Its recursive tree has ten `glove/sample_data/wiki_{ARTIFACT,EVENT,INSTITUTE,LOCATION,TEAM}_{train,test}.txt` files (2,458,121 bytes total), scripts, and the code license, but no complete 206K corpus, full XML/CSV/JSON release, GitHub release, or attached data artifact. File names, sizes, and blob IDs were read as metadata only; sample-file contents were not requested.

The author repository's baseline code loads `wiki_LOCATION_train.pkl` and positive-type train files, and shuffles the loaded training examples. The inspected code does not explain how the paper's train/validation/test partitions were originally assigned. No claim is made that the published partition is pair-disjoint, entity-disjoint, or document-disjoint.

## Research decision

WiMCor is a better **candidate for metonymic referent-resolution H1** than ConMeC because its fine label identifies a specific target article, not only a coarse relation family. It is still not a ready full-path FAUSTUS benchmark. Its current public author repository lacks the complete corpus, its annotations are mostly automatic with limited review, its published split is not documented as source-disjoint, and it omits explicit constraint-violation and view-repair targets.

If an exact author-controlled full release becomes available, the next pre-data protocol should first freeze (1) license/attribution handling, (2) pair/article/document grouping, (3) a fresh grouped split and pretraining-contamination limits, (4) an independently audited target-entity mapping metric, and (5) a separate downstream use that does not pretend referent selection alone is accepted inference. H1 must compare representations with the same downstream mechanism; any H2/H3 study must be registered separately and charge the complete input-to-answer path.

## Source access record

- Primary paper and ACL landing page: read through Exa fetch; no corpus file was accessed.
- Author repository: README, repository metadata, branch and recursive Git tree metadata read via GitHub; no sample-file or dataset contents were fetched.
- Exa search coverage: six queries across three distinct angles, ten result slots each (`sources_reviewed=60`); duplicate paper/repository results were consolidated in the findings above. Follow-up fetching read the primary paper, official repository page/README, and official README-linked code files.
- Public GitHub metadata: repository owner/repo `nlpAThits/WiMCor`; branch `master`; head `f9c0456fcd39d2a42b9c3b5839b992488295dee9`; recursive tree response SHA `f9c0456fcd39d2a42b9c3b5839b992488295dee9`; release list empty.

Overall research objective remains **ACTIVE / NOT COMPLETE**.
