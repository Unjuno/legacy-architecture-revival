# ECQL candidate audit — 2026-12-08

Status: **SOURCE-ONLY CANDIDATE SCREEN; PARKED BEFORE PAYLOAD ACCESS.** No ECQL training/test rows, annotation fields, predictions, models, or live corpus query results were accessed. This is not an H1/H2/H3 experiment.

## H / T / D / C / U

- **H:** ECQL could be a useful executable text-to-form H1 task for a compact parser and potentially a finite-automaton/CQL execution comparison, if data rights, an accessible local execution semantics, and a genuinely source-grounded classical representation can be established.
- **T:** Review the ACL 2026 primary paper, its cited dataset repository metadata, and first-party Sketch Engine CQL documentation. Do not fetch/open dataset rows or call a live corpus service.
- **D:** Advance only if exact dataset and derived-artifact terms are stated by a rights holder, official test/split artifacts are accessible without exposing evaluation labels, and the local evaluator can reproduce the intended CQL semantics without a paid external service. None is established here; status is `PARKED_BEFORE_PAYLOAD`.
- **C:** The 2026 paper is recent and its repository is small; repository contents may have changed since the paper. A local subset interpreter could be built but might not match Sketch Engine CQL. Template-controlled synthesis can make a parser appear competent without demonstrating open-domain semantic acquisition.
- **U:** Data-license scope, licenses of tutorial-derived examples, availability of supplemental audit/split files, the Sketch Engine corpus/service terms, exact CQL dialect coverage, local execution options, and source/template group counts are unresolved. No architecture-performance or historical-cause claim follows.

## Primary-source findings

Zheng et al. (2026), “ECQL: An Executable Benchmark for Auditable Corpus Query Semantic Parsing,” *Findings of ACL: IJCNLP-AACL 2026*, pp. 35–44, DOI [10.18653/2026.findings-aacl.3](https://doi.org/10.18653/2026.findings-aacl.3). The paper describes Text-to-CQL as natural-language intent to executable Sketch Engine-style CQL. It reports 3,572 pairs: 811 tutorial-derived and 2,761 synthetic; the default split is 3,215 train / 357 test. It reports 96 controlled semantic contrasts and operator/risk metadata. The complete 357-item headline test received two independent annotations and adjudication, with a 3.1% post-adjudication intent-match error rate. A separate sample of 420 synthetic training examples had a 6.4% intent-match error rate. These are author-reported quality audits, not independent replications by this project.

The paper reports three additional diagnostics: 664 template-disjoint test items with zero CQL skeleton overlap; 193 source-disjoint tutorial examples with zero tutorial-source overlap; and 193 real-only source-disjoint examples. Its reported fine-tuned model execution accuracy falls from 85.6% on random split to 68.9% on template-disjoint split. The paper cautions that live execution requires declared corpus, date, result cap and failure policy, and explicitly states that live corpus use depends on Sketch Engine access and corpus licenses. We have not verified any of these metrics or split payloads locally.

The paper links the dataset to [github.com/yuzicx/ECQL](https://github.com/yuzicx/ECQL). Read-only GitHub metadata at repository commit `c9a91e2620ccf69c015937ada08dc05443d8b46c` show only `training_set_3215.json` and `test_set_357.json` at the root, sized 2,397,361 and 267,972 bytes. No `LICENSE`, code, validation set, or alternative split files appear in the root tree or dataset-addition commit. The API license lookup was unavailable through the connector. Thus no explicit data-use/redistribution license is evidenced by the inspected repository metadata; absence is not a legal determination. The test file is public and the paper's test has been used for model experiments, so it is not a blind confirmation set.

The first-party [Sketch Engine CQL documentation](https://www.sketchengine.eu/documentation/corpus-querying/) describes CQL as a platform-specific query language for token/word/lemma/tag conditions, regular expressions, and corpus searches; it notes that Sketch Engine CQL extends and differs from the original IMS Corpus Workbench language. This confirms a possible machine-readable query target but makes a generic CWB evaluator insufficient without an exact compatibility audit. The candidate's benchmark executor is a live platform/corpus interface; current execution would rely on access terms and potentially paid service, which this project cannot assume.

## Research-fit decision

ECQL is relevant to representation acquisition and executable query generation, but it is not a FAUSTUS semantic-reasoning benchmark. Its labels supervise formal CQL output; CQL's runtime is a query engine and automata may be relevant to matching, yet the paper does not compare marker passing, HDC, WFA, or another historical architecture. A credible H3 would need an independently matched local CQL executor and a competent lightweight parser; comparing tokenizers or generation speed alone would not suffice. H2 would require fully compiling a learned mapping into an attention-free artifact and charging entity/annotation extraction, grammar lookup, query execution and output handling end to end.

The candidate therefore does **not** displace R75 or the current source-gated R99 lead. It does, however, supply a plausible future audit target because it has explicit task intent, contrastive test design, and source-disjoint diagnostics. Reopen only after the exact dataset terms and a no-paid-service execution route are documented. Do not fetch the JSON files or test labels before that gate. The source does not identify historical failure causes; any future result would test modern feasibility only.

## Search provenance

Seven Exa searches were run with a total of 35 requested result slots, followed by first-party ACL PDF, repository, GitHub API metadata, and Sketch Engine documentation fetches. Search results are discovery only; the paper and cited official pages above are the evidence used. Duplicate search hits are not counted as independent sources.
