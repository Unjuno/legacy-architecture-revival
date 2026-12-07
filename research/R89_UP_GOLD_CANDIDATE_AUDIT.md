# R89 candidate audit: Universal Proposition Bank Gold Vietnamese–Tatoeba

Date: 2026-12-07. Status: **ADVANCE TO LICENSED CONTENT/PROVENANCE AND SPLIT PREFLIGHT ONLY; no corpus payload opened and no model run.** R88 parked FrameNet because current upstream terms were missing and third-party license declarations conflicted. This audit screens an alternate source whose repository has an explicit data license and a typed predicate/argument target.

## Candidate and primary sources

The Universal Propositions project's [current release page](https://universalpropositions.github.io/) describes UP 2.0 as multilingual semantic role annotations based on UD release 2.9, using English PropBank 3.0 frame/role labels. Its format description specifies predicate sense, argument heads, and argument spans. The page's Gold Data section lists Vietnamese / Tatoeba as available; Portuguese / Bosque is marked not yet publicly available. The page is site metadata, last generated 2026-02-13.

The official [GOLD_Vietnamese-Tatoeba repository](https://github.com/UniversalPropositions/GOLD_Vietnamese-Tatoeba) is pinned in the metadata archive. Its `LICENSE` file points to [Community Data License Agreement – Sharing 1.0](https://cdla.dev/sharing-1-0/); GitHub's SPDX classifier says `NOASSERTION` because the file is a URL pointer. The agreement permits use and modification; if data received are republished, section 3 requires republication under the unmodified agreement, retaining provider attribution, and notices for changed data files. Section 3.5 says the agreement imposes no restriction on use or publication of results. The repository has one data file, `vi_tatoeba-gold.conllup` (209,134 bytes at the audited revision), and no train/dev/test file names. The file contents were not fetched.

Tatoeba's [current Terms of Use §§6.2–6.6](https://tatoeba.org/en/terms_of_use) say textual sentences default to CC BY 2.0 France and that authors may assign other compatible licenses to individual sentences. Therefore each source sentence's actual license and contributor attribution must be verified before modeling or publishing sentence-derived artifacts; the corpus repository's CDLA pointer does not by itself tell us the row-level Tatoeba provenance. The official UP page's Gold designation and the repository name support a gold-evaluation candidate, but the currently inspected dataset README does not specify the Vietnamese annotation protocol or annotator count. We will not call the Vietnamese targets human-adjudicated until that method is confirmed.

Primary paper for UP 2.0: Jindal et al. (2022), [Universal PropBank 2.0](https://aclanthology.org/2022.lrec-1.181/), *LREC 2022*, pp. 1700–1711, DOI [10.18653/v1/2022.lrec-1.181](https://doi.org/10.18653/v1/2022.lrec-1.181). It documents the UP format and distinguishes generated multilingual propbanks from a subset of gold SRL resources. Its 2022 description predates the current website's Vietnamese–Tatoeba listing; it is not evidence of that later subset's specific annotation process.

## Alternatives and limits

- `GOLD_Polish-TrOntonotes` also points to CDLA Sharing 1.0, but its repository README says the Polish text is translated from OntoNotes. The source text rights and translation provenance need resolution; park it.
- `UP_German-GSD` has train/dev/test file metadata and an explicit CC BY-SA 4.0 license, but the UP 2.0 paper describes these multilingual UP annotations as automatically generated. It can support a silver-label feasibility study, not independent gold semantic quality. Keep it secondary.
- The UP 2.0 proceedings paper itself is CC BY-NC 4.0; this licenses the paper, not necessarily the data files. Dataset repository and source-text licenses must be assessed separately.

The Vietnamese candidate is a frame/role parsing target, not FAUSTUS View Application and not a multi-step reasoning benchmark. It may support an H1 representation-to-typed-graph acquisition study and, separately, an H2 transfer study if the output graph can be serialized and executed without a runtime encoder. It does not provide a direct H3 test of marker passing against an MLP on native multi-hop inference. Do not conflate these questions.

## Next preflight boundary

The next step may access only the openly published Vietnamese repository file under its stated CDLA Sharing 1.0 terms, and only to establish its actual field schema, available Tatoeba sentence IDs/attributions, per-sentence license verification route, duplicate/source grouping, and feasible non-overlapping split. Do not train, tune, access a test split, or claim gold quality until these audits pass and a fresh protocol freezes the split and baseline. Because no official split exists, any future partition must be fixed independently of labels and queries, based on verified source sentence IDs, with independent source-level uncertainty. If source IDs or license attribution cannot be verified, park the candidate.

This audit is metadata-only and not an H1/H2/H3 result. Reproduce it with `python scripts/audit_up_candidate_metadata.py --output <path>`; the pinned inputs and output hash are in [the R89 archive](../results/up_gold_candidate_audit_20261207_r1/README.md).
