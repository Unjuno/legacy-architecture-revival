# WiMCor source candidate screen — attempt 001

**Disposition: `ADVANCE_TO_RELEASE_AND_SPLIT_DESIGN_ONLY`; payload access `NOT_RUN`.**

This is a source-only candidate screen. The primary paper identifies fine-grained target labels as specific Wikipedia articles and declares the corpus CC BY-SA 3.0 Unported. It also reports that labels were generated automatically and that two reviewers found all labels correct for 177/200 randomly sampled instances (88.5%; reported Cohen's κ=0.05, PABAK=0.78). The paper states a 60/20/20 partition but does not specify the assignment method or grouping unit.

The author-linked GitHub repository has code licensed GPLv3 and ten small sample train/test files (2,458,121 bytes aggregate), but its current recursive tree contains no full 206K-item corpus, full XML/CSV/JSON release, or GitHub release asset. The sample file paths/sizes and code were inspected only as public metadata/source; no sample file was opened. Therefore no dataset, model, or benchmark work is authorized by this screen. The full-release route and a source-disjoint split design remain unresolved.

WiMCor is a promising H1 candidate for metonymic referent resolution, but it does not annotate FAUSTUS's full View Application chain (constraint violation, stored mapping, repair eligibility, and competing-view selection). Any future result would need this narrower construct label.

## Reproduction / provenance

See [full research record](../../research/WIMCOR_METONYMY_CANDIDATE_FOLLOWUP_20261210.md). Primary source: Mathews & Strube (2020), “A Large Harvested Corpus of Location Metonymy,” LREC 2020, pp. 5678–5687, [ACL Anthology](https://aclanthology.org/2020.lrec-1.697/) and [PDF](https://aclanthology.org/2020.lrec-1.697.pdf). Author repository: [nlpAThits/WiMCor](https://github.com/nlpAThits/WiMCor), head `f9c0456fcd39d2a42b9c3b5839b992488295dee9`.

Search log and metadata-only tree snapshot are in `source_metadata.json`. Overall goal remains ACTIVE / NOT COMPLETE.
