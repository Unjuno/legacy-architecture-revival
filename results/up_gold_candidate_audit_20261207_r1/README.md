# UP Gold candidate metadata audit

Date: 2026-12-07. Status: **metadata/documentation only; corpus payload not requested.**

The current UP project page lists Vietnamese Tatoeba under available Gold data. Its dedicated repository contains one named `.conllup` data file and points to CDLA Sharing 1.0; no official train/dev/test partition appears in the repository tree. UP's format and page documentation describe predicate senses and semantic-role argument heads/spans, a useful sentence-to-typed-graph target. The current Vietnamese Gold annotator protocol is not documented in the inspected repository README; `Gold` is the project's designation, and human adjudication is not yet independently verified.

Tatoeba's current terms set CC BY 2.0 France as the default text-sentence license but allow authors to assign other compatible per-sentence licenses. Any data-level use therefore must first resolve per-sentence license and contributor attribution. The source repository's CDLA Sharing 1.0 pointer permits use/modification, requires same-agreement publication and provider attribution for republished data, and explicitly does not restrict publication of results. CDLA-Sharing §4.1 represents that the provider exercised reasonable care to ensure it created the data or had a right to publish it; it is not an itemized guarantee of each Tatoeba contributor license. Candidate advancement is limited to a license/provenance/split preflight; no training or evaluation is authorized by this audit.

The companion comparison sources are the manually tagged Polish TrOntonotes repository (also CDLA-S, but source rights/translation provenance unresolved) and automatically generated German-GSD UP data (CC BY-SA 4.0; useful only as a silver-label route). See [R89 audit](../../research/R89_UP_GOLD_CANDIDATE_AUDIT.md) and the primary [UP 2.0 paper](https://aclanthology.org/2022.lrec-1.181/).

Reproduce with:

```bash
python scripts/audit_up_candidate_metadata.py --output /tmp/up_candidate_metadata.json
```

The script reads official project-page text, GitHub API/tree metadata and only README/LICENSE documentation, plus the official Tatoeba terms. It never requests `.conllup`, `.conllu`, or other corpus content. `metadata.json` archives pinned file names, byte sizes, Git blob IDs, rights declarations, and exact documentation text with hashes.
