# UP Gold candidate metadata audit

Date: 2026-12-07. Status: **metadata/documentation only; corpus payload not requested.**

The current UP project page lists Vietnamese Tatoeba under available Gold data. Its dedicated repository contains one named `.conllup` data file and points to CDLA Sharing 1.0; no official train/dev/test partition appears in the repository tree. UP's format and page documentation describe predicate senses and semantic-role argument heads/spans, a useful sentence-to-typed-graph target. The UP 2.0 paper acknowledges manual annotation of Vietnamese Tatoeba sentences, but does not document the protocol, inter-annotator agreement, or whether the current 378-row file is the same set. Two open repository issues later reported span-column and other quality concerns; see the [annotation audit](../../research/R89_UP_ANNOTATION_METHOD_AUDIT.md).

Tatoeba's current [Downloads page](https://tatoeba.org/en/downloads) says sentence exports are released under CC BY 2.0 FR and that some sentences are also available under CC0. Its [Terms of Use §§6.2–6.6](https://tatoeba.org/en/terms_of_use) say authors may assign other compatible licenses to individual sentences; the official API response by sentence ID exposes `license` and `owner`. Therefore each source sentence's actual license and contributor attribution must be verified before modeling or publishing sentence-derived artifacts; the corpus repository's CDLA pointer does not by itself tell us the row-level Tatoeba provenance. The source repository's CDLA Sharing 1.0 pointer permits use/modification, requires same-agreement publication and provider attribution for republished data, and explicitly does not restrict publication of results. CDLA-Sharing §4.1 represents that the provider exercised reasonable care to ensure it created the data or had a right to publish it; it is not an itemized guarantee of each Tatoeba contributor license. Candidate advancement is limited to a license/provenance/split preflight; no training or evaluation is authorized by this audit.

The companion comparison sources are the manually tagged Polish TrOntonotes repository (also CDLA-S, but source rights/translation provenance unresolved) and automatically generated German-GSD UP data (CC BY-SA 4.0; useful only as a silver-label route). See [R89 audit](../../research/R89_UP_GOLD_CANDIDATE_AUDIT.md) and the primary [UP 2.0 paper](https://aclanthology.org/2022.lrec-1.181/).

Reproduce with:

```bash
python scripts/audit_up_candidate_metadata.py --output /tmp/up_candidate_metadata.json
```

The script reads official project-page text, GitHub API/tree metadata and only README/LICENSE documentation, plus official Tatoeba Terms/Downloads and CDLA license text. It never requests `.conllup`, `.conllu`, or other corpus content. `metadata.json` archives pinned commit IDs, file names, byte sizes, Git blob IDs, rights declarations, and exact documentation excerpts with hashes.
