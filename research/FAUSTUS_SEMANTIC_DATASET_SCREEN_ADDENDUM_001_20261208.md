# EntailmentBank source-rights follow-up 001

Date: 2026-12-08. Status: **metadata-only source audit; candidate remains blocked before payload; no dataset files or examples accessed.** This addendum supplements, and does not replace, [the initial candidate screen](FAUSTUS_SEMANTIC_DATASET_SCREEN_20261208.md).

## H / T / D / C / U

- **H:** The missing rights statement might be clarified by a secondary catalog, while component-level provenance could still impose upstream terms.
- **T:** Re-check only public metadata: the official AllenAI download listing, the official evaluation-code repository/README, the author-hosted Explanation Bank page, the paper, and a scholarly data catalog. Do not open any Drive version folder or dataset payload.
- **D:** Keep EntailmentBank `BLOCKED_BEFORE_PAYLOAD` unless an authoritative license/permission covers the exact released question text, source facts, and authored entailment-tree annotations and their redistribution. Do not equate paper or code licensing with dataset licensing.
- **C:** A catalog-level license label may reflect the dataset curator's intended license and could be relevant, but it may not resolve rights in incorporated or adapted source text. Conversely, upstream source terms may allow this particular subset under a different permission; metadata alone cannot decide.
- **U:** No legal conclusion or per-row rights determination; no archive contents, file-level notices, or component IDs inspected. Public splits remain potentially exposed/contaminated for evaluation.

## Findings

| Evidence | What it says | What it does not establish |
|---|---|---|
| [Official AllenAI EntailmentBank page](https://allenai.org/data/entailmentbank), checked 2026-12-08 | The visible listing exposes v1, v2, and v3 Google Drive folders. | No dataset license or component-specific permission is visible in the listing. No folder was opened. |
| [Official `allenai/entailment_bank` repository](https://github.com/allenai/entailment_bank), checked 2026-12-08 | Repository LICENSE is Apache-2.0. README calls this repository evaluation code and points separately to the dataset download. | Apache-2.0 on evaluation code does not by itself license the data files. The repository metadata do not bind corpus files to that LICENSE. |
| [EntailmentBank paper, v3](https://arxiv.org/abs/2104.08661), §3.1 and §3.2 | Describes 1,840 trees and says questions/correct answer options come from ARC while knowledge sentences derive from WorldTree V2; expert annotators constructed the entailment trees. arXiv metadata lists CC BY 4.0 for the paper. | The paper's license does not automatically settle reuse of incorporated ARC/WorldTree text or the separately released annotations. |
| [Explanation Bank author page](https://cognitiveai.org/explanationbank/), checked 2026-12-08 | Describes EntailmentBank as 1,840 expert-authored explanation trees. For WorldTree V2, it explicitly says the corpus is intended to pair with AI2 Mercury-licensed questions requiring an EULA. | It does not say EntailmentBank itself uses Mercury questions; the paper instead identifies ARC questions. It also does not provide a rights inventory for each WorldTree-derived fact included in EntailmentBank. |
| [ThoughtSource catalog paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC10409727/), Table 1 and data statement | Lists “EntailmentBank” as CC BY 4.0. The paper also states that its own code/data are MIT while data adapted from existing datasets are available under the licenses of their respective sources. | This secondary catalog is not an explicit file-level notice from the EntailmentBank release owner and does not map ARC, WorldTree, and authored-tree components to separate terms. |
| [ARC Open Data Registry](https://registry.opendata.aws/allenai-arc/) and [ARC dataset card](https://huggingface.co/datasets/allenai/ai2_arc), checked 2026-12-08 | Public metadata identify ARC materials with CC BY-SA terms. | They do not establish whether/how those terms are carried into the exact EntailmentBank release, nor cover the other components. |

## Decision

The secondary CC BY 4.0 catalog entry is a useful rights lead, so the initial screen should not say there is no rights information anywhere. It still does not resolve the release-level/component-level conflict: EntailmentBank's official landing page provides no visible data terms; the official Apache-2.0 license is for evaluation code; the paper identifies ARC and WorldTree-derived content; and the secondary catalog expressly defers to original-source licenses for adapted data. Therefore the candidate remains **blocked before payload**. Do not download, unpack, or parse any version until the dataset owner provides authoritative permission or an authoritative release notice maps rights for each component. Keep the fixed public splits closed regardless; a later experiment needs a contamination-aware source-group split or wholly fresh licensed data.

This is source-triage evidence only. No H1/H2/H3, quality, efficiency, historical-cause, or legal-compliance result follows.
