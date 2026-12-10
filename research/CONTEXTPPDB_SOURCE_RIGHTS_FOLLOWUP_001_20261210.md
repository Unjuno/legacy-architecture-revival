# Context-PPDB source-rights follow-up 001 (2026-12-10)

Status: **official-source metadata only; no corpus payload; rights unresolved.** This follow-up refines the source screen in [candidate comparison](CONTEXTUAL_LEXICAL_INFERENCE_CONFIRMATION_CANDIDATES_20261210.md). It does not authorize retrieval or use of Context-PPDB/S&D data.

## H / T / D / C / U

- **H:** Official paper, author/institution pages, or an author-controlled repository may identify a current exact Context-PPDB/S&D release and rights that cover its underlying and transformed components.
- **T:** Inspect the primary paper and its stated release pointer, the official conference/author poster, official English Wikinews licensing pages relevant to the cited 2015 source, and the named author's public LexNET repository metadata/README. Exclude mirrors and do not open data files or rows.
- **D:** Advance only if an authoritative, version-bound release and terms cover the exact Context-PPDB examples and their use in the intended evaluation and any publication/redistribution. The rights path must account for the PPDB-fine-human phrase-pair source, Wikinews sentence excerpts and the derived annotations; article/proceedings licensing alone is insufficient.
- **C:** The old author-linked download or poster short link may still resolve to a maintained package with separate terms; a source screen cannot prove that no such release or permission exists. The GitHub LexNET project is a different software/resource repository and may not enumerate every author release.
- **U:** No link target was followed to a file, no corpus file/hash or row was accessed, and no dataset license/permission covering the full chain was found. This is not legal advice or a finding that the dataset is unlicensed.

## Findings

1. **Primary construction and old release pointer.** Shwartz & Dagan (2016), *Adding Context to Semantic Data-Driven Paraphrasing*, DOI [10.18653/v1/S16-2013](https://doi.org/10.18653/v1/S16-2013), §3.1–3.3 and footnote 1, says the project builds on PPDB-fine-human phrase pairs, adds Wikinews contexts, and links to `u.cs.biu.ac.il/~nlp/resources/downloads/context-sensitive-fine-grained-dataset`. The same paper describes its 3,750 paired-context instances and term-pair-disjoint split. The release pointer names a dataset and annotation guidelines but, in the inspected paper text, provides no data license or source-row manifest.
2. **Author poster.** The official author poster, [Context-PPDB poster](https://www.cs.ubc.ca/~vshwartz/papers/context_poster.pdf), repeats “GET THE DATASET & CONTACT US” and points to `http://goo.gl/QD7jlq`. That is an old short link, not a license grant. No link was followed to a file in this screen.
3. **Upstream Wikinews license.** The English Wikinews [Copyright page](https://en.wikinews.org/wiki/Wikinews:Copyright) states that text published from 2005-09-25 through 2024-12-15 is under CC BY 2.5 unless otherwise specified. The [2024 license-upgrade page](https://en.wikinews.org/wiki/Wikinews:2024_Copyright_license_upgrade) documents the change to CC BY 4.0 for later material. The Context-PPDB paper identifies a November 2015 Wikinews dump but gives no per-sentence article URLs or source-history/exception mapping in the reviewed description. Thus the general Wikinews terms do not by themselves demonstrate attribution and license compliance for each excerpt in the derived release.
4. **PPDB-fine-human upstream.** The paper identifies PPDB-fine-human and reports filtering/sampling from its annotated phrase pairs. The reviewed official materials do not bind the exact upstream version and its applicable terms to the Context-PPDB release. This is a separate unresolved provenance/rights component.
5. **LexNET repository distinction.** The author-controlled [vered1986/LexNET repository](https://github.com/vered1986/LexNET) identifies LexNET software and lists lexical relation datasets such as BLESS, EVALution, K&H+N and ROOT09 in its README/Quick Start. Its repository metadata says license “Other”; the inspected README does not identify Context-PPDB/S&D as a corpus release or provide terms for it. This repository is not treated as a substitute dataset source.
6. **Publication terms are not dataset terms.** ACL Anthology's [S16-2013 record](https://aclanthology.org/S16-2013/) carries publication-level licensing information; the *SEM 2016 proceedings* also state a proceedings license. Neither record, by itself, establishes rights in the distinct dataset files, their Wikinews sentence excerpts, or PPDB-fine-human material. The sources reviewed do not establish a dataset-specific grant.

## Disposition

Keep Context-PPDB/S&D at **`PARKED_PENDING_AUTHORITATIVE_RELEASE_AND_LICENSE`** and do not access its files, examples or mirrors. Re-entry requires an authoritative exact-release URL and version/hash, dataset-specific terms, and a source map sufficient to account for PPDB-fine-human and Wikinews-derived material under those terms. If these cannot be established, use a separately cleared task or continue data-free/synthetic work. This screen yields no metric and no H1/H2/H3 evidence. Overall objective remains **ACTIVE / NOT COMPLETE**.

## Sources

- Shwartz & Dagan (2016), ACL Anthology [S16-2013](https://aclanthology.org/S16-2013/), DOI 10.18653/v1/S16-2013, §§3.1–3.3 and fn. 1.
- Shwartz & Dagan, author-hosted [poster](https://www.cs.ubc.ca/~vshwartz/papers/context_poster.pdf).
- English Wikinews, [Copyright](https://en.wikinews.org/wiki/Wikinews:Copyright) and [2024 license upgrade](https://en.wikinews.org/wiki/Wikinews:2024_Copyright_license_upgrade).
- Author-controlled [LexNET repository](https://github.com/vered1986/LexNET), README and public repository metadata.
- Cocos & Callison-Burch (2019), *Paraphrase-Sense-Tagged Sentences*, DOI [10.1162/tacl_a_00295](https://doi.org/10.1162/tacl_a_00295), §5.4 for S&D-binary label mapping and split counts.
