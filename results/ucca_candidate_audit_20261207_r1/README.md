# R95 UCCA metadata screen, r1

Date: 2026-12-07. Status: **CANDIDATE ONLY; H1/H2/H3 NOT_RUN.**

Metadata and documentation review found an explicit CC BY-SA 3.0 statement in the official UCCA English Wikipedia corpus README. It describes 367 passages / 158,690 tokens. The official English WSJ annotation README also states CC BY-SA 3.0, but its tokens are redacted and require Penn Treebank access; that text route is not cleared in this project. GitHub's license detector reports `null` for both repositories, so the explicit README wording—not an SPDX badge—is the rights evidence recorded here.

No text sentences, annotation XML, or corpus data files were accessed or stored. Root file listing, release README, and numeric split-ID lists were inspected; no passage or annotation payload was opened. The assigned split lists have 296 train / 38 development / 33 test IDs, all matched to metadata, while metadata has one extra ID (609). There is source overlap between train and development (Angelina Jolie) and only 22/4/3 apparent source labels per split; Paul McCartney source labels vary in spelling/format. The official test is public and unsuitable as a fresh blind confirmation. A new group-level split would need adequate independent groups and reconciliation of the extra ID. UCCA graphs evaluate semantic parsing, not sound entailment, View Application, H2 compilation, or H3 execution superiority.

Decision: `CONDITIONAL_CANDIDATE_ONLY; DO NOT ACCESS OR TRAIN YET`. Verify release/split correspondence, grouped independent evaluation design, task fit, and obligations before any payload use. See [research audit](../../research/R95_UCCA_CANDIDATE_AUDIT.md). No result scores or model runs exist. Overall goal remains ACTIVE.
