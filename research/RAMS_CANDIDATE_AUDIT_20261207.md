# RAMS as a document-level event-structure candidate

Date: 2026-12-07. Status: **PRIMARY-SOURCE AND OFFICIAL-METADATA AUDIT ONLY; no RAMS package or examples accessed.**

## Candidate and source record

RAMS (Roles Across Multiple Sentences) annotates event trigger spans with event types and argument spans with role labels in a five-sentence context window. The primary paper reports 9,124 events, 139 types, 65 roles, 21,237 arguments, and 3,993 source documents: 3,194 train / 399 dev / 400 test documents. The current release page calls 1.0c current (March 2023), says its data are the same as 1.0, corrects only the scorer, and says 1.0 replaced 0.9 after cross-split overlap was found. Each record contains `doc_key`, `source_url`, `split`, tokenized sentences, trigger/argument spans, and gold event-role links.

Primary sources:

1. Ebner, Xia, Culkin, Rawlins, and Van Durme (2020), “Multi-Sentence Argument Linking,” *ACL 2020*, pp. 8057–8077, DOI [10.18653/v1/2020.acl-main.718](https://doi.org/10.18653/v1/2020.acl-main.718), ACL Anthology [2020.acl-main.718](https://aclanthology.org/2020.acl-main.718/). §3 describes event/role labels, five-sentence windows and annotation; Table 1 reports document and event counts; Appendix A describes article collection and crowdsourcing.
2. Official RAMS project/data page: [nlp.jhu.edu/rams](https://nlp.jhu.edu/rams/), release history, fields, scorer and licensing/takedown text.
3. Source repository [pitrack/arglinking](https://github.com/pitrack/arglinking), linked from the paper; the dataset itself is separately distributed from the project page.

The official RAMS page says annotations of the underlying text are released under **CC BY-SA 4.0**, while explicitly noting that authors do not own the source news text, describing examples as intended for research in algorithmic design, and providing a takedown process. This is more specific than a missing license notice, but should not be restated as the authors owning or relicensing all underlying article copyrights. Any use must preserve attribution/share-alike terms and honor takedown requests. For a public benchmark artifact, prefer code, split IDs, hashes, and predictions over republishing raw source text unless each artifact's rights are independently clear.

## Fit to this program

RAMS directly supplies structured event-role extraction labels and multi-sentence context. It could support an H1 test of whether learned representations improve text-to-event-graph construction while an execution route is fixed. It does **not** label commonsense inference, constraint violations/repairs, marker suggestions, accepted inferences, or FAUSTUS agenda outcomes. The dataset is therefore an adjacent knowledge-structuring benchmark, not a direct FAUSTUS gold set. Treating an extracted role edge as a semantic inference would be a category error.

The extraction boundary must be specified carefully. A source-style upper bound may receive gold trigger spans and event types; the practical path must charge trigger/event detection, role extraction, graph serialization, query routing and answer generation. Do not claim end-to-end language understanding from a gold-trigger setup. The paper's test documents are part of a publicly released benchmark; they are not an undisclosed confirmation set. Preserve the official split for comparability, and preregister any new held-out document partition before reading corresponding annotations.

An important §5/Table 2 qualification: the paper's headline 73.3 test F1 uses gold argument-span candidates. In the no-gold-argument setup it reports 8.7 development and 6.0 test F1 using all spans up to five tokens; parser-generated distractor candidates yield 24.3 development / 24.2 test F1. These results are not comparable across candidate regimes. Any project methods must share the same non-gold candidate spans; candidate adequacy may be the limiting factor.

The authors' Apache-2.0 code repository at [`pitrack/arglinking`](https://github.com/pitrack/arglinking), commit `ebc84d15e9a46cd0a65a42ee391e9f249dfeda72`, supports that distinction: the released RAMS config is named `gold_triggers+gold_arguments`; its reader has a `use_gold_arguments` switch, and the non-gold path enumerates spans. A possible syntactic-span restriction is referenced in a commented experiment line, not active in the released reader. Thus the exact parser-proposal set behind the paper's 24.2 test F1 has not yet been independently reconstructed from public code. The official webpage says the scorer ships alongside the data; the scorer is not present in the inspected model repository. No dataset package or examples were accessed.

## Candidate decision and prospective H/T/D/C/U

**Decision: `ADVANCE_TO_DATA_FREE_PROTOCOL_DESIGN_ONLY`.** A later package access decision requires a frozen task boundary and runtime-cost plan; no data have been downloaded or inspected here. The design is recorded in [RAMS H1 protocol design draft](RAMS_H1_PROTOCOL_DESIGN_DRAFT_20261207.md), including the gold-candidate/full-span distinction; it remains a draft and authorizes no scoring.

- **H (prospective H1):** On held-out document clusters, improving the text-derived event-role graph while keeping a fixed graph-backed query executor increases exact answer accuracy over a competent lightweight symbolic graph-construction baseline.
- **T:** Before data access, define an answerable query family from only the RAMS event-role schema, the precise input privilege (gold vs predicted triggers/types), document-level split and cluster policy, A/B/C/O and F/G comparators, multiple seeds, independent scoring, and full-path timing. Any executable query target must be independently derived from the annotations and must not introduce unsupported causal/event-composition rules.
- **D:** Set baseline adequacy and accuracy/efficiency gates after a data-free query-generator prototype and before reading development labels. The public official test cannot be described as sealed confirmation. A new document-held-out evaluation partition would be needed for a fresh confirmatory claim.
- **C:** Performance may come from trigger/type leakage, lexical event-role priors, entity or document repetition, query construction, or an inadequate symbolic baseline; role extraction may not discriminate graph-reasoning architectures.
- **U:** The package has not been inspected; public release has known older-version split leakage but the current release reports a corrected split; source news copyright and takedown conditions constrain artifact redistribution; no project-suitable inference task or graph-executor advantage is yet established.

H2 and H3 would need distinct protocols. In particular, a fixed role-slot lookup is not evidence that marker passing beats a lightweight neural model. Any use of RAMS remains narrowly about document-level typed event structure unless a separate source-grounded inference task is justified.
