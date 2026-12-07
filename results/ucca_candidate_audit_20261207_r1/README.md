# R95 UCCA metadata screen, r1

Date: 2026-12-07. Status: **CANDIDATE ONLY; H1/H2/H3 NOT_RUN.**

Metadata and documentation review found an explicit CC BY-SA 3.0 statement in the official UCCA English Wikipedia corpus README. It describes 367 passages / 158,690 tokens. The official English WSJ annotation README also states CC BY-SA 3.0, but its tokens are redacted and require Penn Treebank access; that text route is not cleared in this project. GitHub's license detector reports `null` for both repositories, so the explicit README wording—not an SPDX badge—is the rights evidence recorded here.

No text sentences, annotation XML, or corpus data files were accessed or stored. Root file listing and release README were inspected; SemEval split-ID list contents were deliberately not opened. The paper/release identity and split crosswalk are unresolved. UCCA graphs evaluate semantic parsing, not sound entailment, View Application, H2 compilation, or H3 execution superiority.

Decision: `CONDITIONAL_CANDIDATE_ONLY; DO NOT ACCESS OR TRAIN YET`. Verify release/split correspondence, grouped independent evaluation design, task fit, and obligations before any payload use. See [research audit](../../research/R95_UCCA_CANDIDATE_AUDIT.md). No result scores or model runs exist. Overall goal remains ACTIVE.
