# RAMS H1 protocol design draft: text-to-event-role graph construction

Date: 2026-12-07. Status: **DESIGN ONLY; no RAMS archive, data rows, model, or annotation payload accessed. This is not a preregistration and authorizes no scoring.**

## Research question and scope

Can a better learned representation of multi-sentence event arguments improve a fixed symbolic event-role query route? This is an H1 question about representation acquisition plus structured serialization. It is not a direct test of FAUSTUS inference, because RAMS contains no accepted/deferred inference labels or compositional semantic axioms. The fixed executor below is only a typed role-slot store and query operation; it does not claim marker-passing or commonsense reasoning.

## Task boundary

For an event trigger `e`, a requested role `r`, and its five-sentence text window, construct a set of directed edges `e --r--> span` for explicit argument fillers. The query executor receives only the predicted event-role graph and a query `(e,r)`, returns its linked span(s), and emits `NONE` when there is no edge. The gold graph is diagnostic O only.

Primary isolation lane: provide the dataset's gold trigger span and event type to every route and evaluate argument finding conditioned on that information. This aligns with the paper's stated argument-linking setup and isolates role/filler representation. It is not end-to-end event understanding. A separate practical lane must detect trigger/type from text, add that cost, and may be run only after the primary lane is adequate.

**Candidate spans are a critical control.** The paper's headline 73.3 test F1 uses gold argument-span candidates. It is not appropriate to compare with a system that must discover spans in text. In the paper's no-gold-argument condition, all spans up to five tokens yield 6.0 test / 8.7 development F1. A constituency-parser distractor set yields 24.2 test / 24.3 development F1. Therefore the primary lane must give exactly the same non-gold candidate spans to every method. First choice is reproducing the paper's parser-proposed distractor spans if the candidate generator/version are available and licensed; otherwise freeze a common 1–5-token contiguous-span enumeration and accept that adequacy may fail. Never mix gold spans into A/B/C/D/F/G. O alone may use gold links as an oracle diagnostic.

Score trigger-role-argument triples with the official scorer and preserve its multiple-link, role-cardinality, and type-constrained decoding behavior. Report unconstrained and ontology-constrained decoding separately; type constraints use event-type→role cardinalities and must be charged to each route. Confirm scorer tie behavior and offset conventions from the current released scorer before preregistration. The paper reports exact span agreement of 55.3% when annotators agree the role is present, and 69.9% allowing ±1 token; these are annotation-uncertainty diagnostics, not a hard model ceiling.

## Routes to compare (prospective; freeze before data access)

- **A — classical surface/structure baseline:** score the exact common candidate spans using explicit trigger/argument lemma matches, POS/shape cues, sentence offset and token distance, with train-only event-type/role/span counts and official event-type role constraints. No dense vectors, contextual encoder, or neural hidden layers. Use a deterministic tie rule and emit typed graph edges. Adequacy must be established before H1 scoring.
- **B — learned text representation:** a pretrained contextual encoder plus a compact span/role prediction head, producing the same graph. Encode each five-sentence window once per event or document, with role queries batched; charge full encoder cost at runtime.
- **C — structured transfer:** distill B's fit-only role/span scores or typed edge outputs into a frozen sparse, attention-free representation/scorer, then use the same graph schema and query executor. C is an H2 route only if it meets all registered gates; teacher targets and offline distillation cost are recorded separately.
- **D — high-capacity teacher:** the full contextual encoder and span/role head, as B's accuracy/cost reference; no separate external model calls. It uses the same non-gold candidate set as every route. Do not cite the paper's gold-candidate headline as a matched D result.
- **F — lightweight neural baseline:** a small non-attention token CNN/GRU or span MLP over frozen static token features, with parameter and inference limits fixed before fitting; keep its training and runtime costs explicit.
- **G — distillation comparator:** teacher-to-lightweight-neural distillation using exactly the same teacher targets and training rows as C, to separate symbolic-structure transfer from generic distillation.
- **O — gold event-role graph:** RAMS annotations passed through the same executor, diagnostic ceiling only. It is never counted as practical performance.

All learning, vocabulary construction, thresholds, tokenization, event-role ontology handling, candidate span generation, serialization, and batching are fit-only or frozen before development scoring. Use multiple model seeds and document-level uncertainty. Separate seen-role/seen-event-type evaluation from any held-out event-type generalization; do not mix them.

## H / T / D / C / U

- **H (primary H1):** Given gold trigger/type input and the same non-gold candidate spans, B improves official-scored role/filler link F1 over an adequate A after both write the same graph schema and use the same fixed executor; the gain persists on held-out documents, not merely random event instances.
- **T (minimum feasibility):** Before any RAMS payload access, implement only the task schema and score calculator against project-authored examples. Then inspect allowed package metadata and the official scorer/license, without using test answers for development. Identify and hash candidate-generator code/data if using parser proposals; otherwise freeze a common candidate generator before any score. Freeze document-level group splits, model inputs, O ceiling, A adequacy criterion, B route, C/G separation, seed set, cluster bootstrap, and cost instrumentation. Fit and score only after all artifacts are committed. Evaluate official trigger-role-argument F1 and exact query outputs from graph serialization through executor and text-span output. Do not use any relation composition absent from RAMS.
- **D:** First require A to exceed a preregistered nontrivial adequacy threshold on development. H1 passes only if the document-cluster-bootstrap 95% lower bound for B−A is greater than zero and the absolute exact-query metric exceeds the frozen adequacy floor. Confirmation uses a document-held-out partition with no shared `doc_key`/source URL cluster. Since the official test has been public, report it as public held-out confirmation, never as sealed. Any new split is generated from only legally available source documents and is frozen before its labels are inspected. H2, if separately registered, additionally requires B-to-C loss ≤1 pp, ≥2× complete online speed, C model/runtime memory no greater than teacher, and no attention at runtime.
- **C (competing explanations):** Improvements may be due to memorized event-type/role priors, span-candidate heuristics, document/source duplication, lexical triggers, teacher leakage, or an inadequate A. Gold trigger/type input may hide the dominant practical bottleneck. Output span agreement also reflects annotation boundary ambiguity.
- **U:** The RAMS archive has not been read; scorer details, rights within individual source documents, document/source clustering, current released counts, package integrity, and practical input alignment remain unverified. The author-reported exact span agreement is 55.3% and ±1-token agreement 69.9% in double-annotated pairs. These are annotation-uncertainty diagnostics, not a hard model ceiling. No H1/H2/H3 result or historic-cause evidence exists.

## Reasons not to claim H3 from this task

The query is a direct keyed edge lookup after graph construction. It can measure serialization and access costs, but it is too simple to demonstrate a substantive marker-passing advantage over an adequate MLP or indexed graph baseline. Any H3 study must use a separate task with explicit multi-step inference labels and an adequate comparator, not inflate RAMS role retrieval into FAUSTUS reasoning. RAMS remains useful only if the narrower representation-acquisition H1 is itself informative to the overall program.

## Data access gate

Before opening even train/dev examples, the project must: (1) record the exact RAMS 1.0c URL, package bytes/hash and file inventory; (2) preserve official CC BY-SA 4.0 and source-text disclaimer/takedown notice; (3) determine a policy for not committing raw source paragraphs or disallowed derivatives; (4) verify current official split and scorer checksums; (5) resolve whether the public test can be used only as a public held-out set and build any new cluster split from metadata without inspecting evaluation labels; and (6) freeze the data-use and input-privilege statement. If source-text rights make reproducible/public artifacts impossible, use only permissible hashes/IDs/outputs or park RAMS.

## Published comparison is not a matched teacher result

The primary paper's Table 2 reports a gold-argument-candidate condition, a parser-proposal distractor condition, and a full span-enumeration condition. The headline 73.3 test F1 is from the gold-candidate condition. Under all spans up to five tokens, the paper reports 8.7 development and 6.0 test F1; under parser distractor candidates it reports 24.3 development and 24.2 test F1. These are historical paper scores, not project remeasurements, and cannot be compared with new results unless candidate inputs, trigger/type privilege, decoding, and scorer are matched. The low full-span result suggests candidate generation/annotation sparsity may dominate; the A-adequacy gate may reject RAMS before H1 scoring.

No experiment, metric, training run, or performance claim has been made in this design draft.
