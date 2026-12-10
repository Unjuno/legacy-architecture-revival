# SemEval-2010 Task 7 as a coercion-annotation candidate

Date: 2026-12-07. Status: **PAPER AND OFFICIAL-METADATA AUDIT ONLY; candidate parked before corpus access.** No Task 7 data files or BNC payload were downloaded or inspected. Published examples were read as part of the paper audit and are not used as research examples.

## Why this candidate matters

SemEval-2010 Task 7, “Argument Selection and Coercion,” directly targets a semantic structure missing from several project candidates: whether a predicate argument satisfies its selectional type, and, when it does not, the source and target types of the coercion. The organizer paper describes XML `CompLink` annotations with predicate/argument links, grammatical relation, operation (`selection` or `coercion`), `sourceType`, and `targetType`; predicate sense and its type template are established during annotation. This is materially closer to type-shifting evidence than ConMeC's binary metonymy and six coarse categories.

Primary sources:

1. Pustejovsky, Rumshisky, Plotnick, Jezek, Batiukova, and Quochi (2010), “SemEval-2010 Task 7: Argument Selection and Coercion,” *Proceedings of SemEval-2010*, pp. 27–32, ACL Anthology [S10-1005](https://aclanthology.org/S10-1005/), PDF [S10-1005.pdf](https://aclanthology.org/S10-1005.pdf). Relevant sections: §3 (task definition), §4.1 (English construction and split), §5 (XML `CompLink`), and §7 (results/analysis).
2. Pustejovsky and Rumshisky (2009), “GLML: Annotating Argument Selection and Coercion,” *Proceedings of IWCS-8*, pp. 169–180, ACL Anthology [W09-3716](https://aclanthology.org/W09-3716/), PDF [W09-3716.pdf](https://aclanthology.org/W09-3716.pdf). Relevant sections: §1.2 (selection/accommodation/coercion distinctions), §3.1 (argument-selection annotation), and its XML examples.
3. Official SemEval task page: [Task 7](https://sites.google.com/site/semevalasc/). Official 2010 data index: [Data.html](https://semeval2.fbk.eu/Data.html).

## What the published English task contains

The organizer paper says English instances were sampled from the British National Corpus (BNC), automatically parsed, grouped by target predicate argument, and manually sense-disambiguated. Coercion cases were annotated for whether the argument's semantic type fits the selected predicate sense. Disagreements were adjudicated. The six retained coercion pairs were EVENT→LOCATION (arrive at), ARTIFACT→EVENT (cancel/finish), EVENT→PROPOSITION (deny), ARTIFACT→SOUND and EVENT→SOUND (hear), and DOCUMENT→EVENT (finish). The English split is random by instance: 1,032 training items (311 coercions) and 1,039 test items (314 coercions), approximately 30% coercive cases.

The annotation supports an H1 question about acquiring argument typing and source→target type-shift labels from text while holding the downstream typed reasoning route fixed. It does **not** annotate Norvig's explicit view mapping, a represented constraint violation and its repair witness, competing-view specificity, or a selected/deferred FAUSTUS agenda outcome. Coercion/type shifting and Norvig View Application must therefore remain distinct constructs; Task 7 cannot serve as full View Application gold.

## Suitability limits and gates

- **Rights/access unresolved:** English sentences come from BNC. The task and ACL pages inspected here do not state a redistribution license for the derived sentence/annotation files. On the current official SemEval `Data.html` rendering, Task 7 did not expose a visible trial/train/test download link, while its task page describes annotation and scoring but not a current data endpoint. This does not prove the files are unavailable; it means retrievable files and permission to use or redistribute them have not been verified. Do not fetch corpus files until both are resolved.
- **Split is not independent confirmation:** the published split is a random half split from the same sampled BNC material. The public test is an old, published evaluation set and must not be treated as a sealed confirmation set. The paper indicates the same small set of five English target verbs and the same six coercion type pairs across the task. A future study would need a new grouped split and explicit reporting of whether verb, sense, type pair, source document, and selection context are shared across splits. If a useful independent split cannot be built from legally accessible data, this route is descriptive or parked.
- **Ontology is deliberately shallow:** the paper says the BSO types used for the English task are non-hierarchical for annotation and annotators were instructed to ignore inheritance. This does not supply a typed graph or a validated disjointness/repair lattice. Do not silently turn source/target labels into a lattice-based inference oracle.
- **Not an H3 test:** the corpus labels do not by themselves provide graph inputs, candidate views, or accepted inference outputs. Any marker-passing/BFS/MLP speed comparison requires a separate, independently justified formal graph task and matched runtime path.
- **Historical causation remains out of scope:** even a successful modern text-to-coercion result would show current representation performance on this task; it would not prove why FAUSTUS or another historical system underperformed.

## Hypothesis boundary and decision

Potential future **H1 only**: for legally usable, independently split Task 7 material, a frozen learned text-to-typed-argument representation improves exact operation plus source/target type prediction over a competent symbolic cue baseline, with the predicate sense/type template held to an explicitly stated input boundary. The operational route would then feed the same frozen downstream reasoner for A/B/O. O would be a gold-annotation diagnostic, not practical performance. H2 would require a separate attention-free transfer protocol and complete online and offline costs. H3 would require separate graph/query inputs and an adequate neural comparator.

**Decision: `PARKED_PENDING_RIGHTS_AND_ARTIFACT_VERIFICATION`.** This is a candidate-screen result, not an experiment or H1/H2/H3 finding. Reopen only after (1) the exact data files and provenance are located without inspecting rows, (2) BNC-derived data terms permit the intended research and public artifacts, (3) a group-disjoint split and leakage plan is frozen, and (4) a data-free competent-baseline feasibility check shows the task can discriminate. If any gate fails, retain only the literature review and choose a rights-cleared alternative.

## Reproduction of this audit

Read the linked official Task 7 page, ACL Anthology paper pages/PDFs, and official SemEval 2010 data index. No data corpus, benchmark rows, models, or paid services are needed for this paper/metadata audit. The exact claims above come from the organizer paper's English corpus-construction and XML-format descriptions and the current official task/data pages; no unverified empirical performance score is reported here.
