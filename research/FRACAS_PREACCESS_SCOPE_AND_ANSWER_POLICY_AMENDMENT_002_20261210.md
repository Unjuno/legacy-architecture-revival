# FraCaS pre-access policy amendment 002 — source-rights evidence and incidental excerpt exposure

Date: 2026-12-10. Status: **RIGHTS PREFLIGHT UPDATED; INCIDENTAL ITEM-TEXT EXPOSURE RECORDED; DATA GATE CLOSED; NO BENCHMARK SCORING OR MODEL USE.** This amendment supplements the pre-access policy and supersedes any current status sentence claiming that no FraCaS example text has ever been surfaced in this project.

## Source findings

Metadata/source-page review returned the following evidence without requesting the full extracted-suite PDF or XML:

1. The GU-CLASP MultiFraCaS page says its 2012 project built on Bill MacCartney's XML version and describes the original FraCaS deliverable plus an extracted test-suite copy as given a Creative Commons license. It identifies Robin Cooper as the contact. [Project page](https://gu-clasp.github.io/multifracas/)
2. The linked [`D16-test-suite-only.pdf`](https://gu-clasp.github.io/multifracas/D16-test-suite-only.pdf) identifies itself as extracted from deliverable D1.6 and carries a CC BY 4.0 notice. This is stronger artifact-specific licensing evidence than the earlier screen recorded, but the page does not identify which copyright holders authorized that grant or describe the chain of authority for every included text.
3. The original [D16 report](https://gu-clasp.github.io/multifracas/D16.pdf), Cooper et al. (1996), says “© 1996, The Individual Authors” and prohibits reproduction/transmission without permission from the copyright owner. The MultiFraCaS page asserts that the extracted suite was given a license, but the retrieved materials do not document a permission record from all relevant individual authors or otherwise reconcile the notice with the report's restriction. This is a provenance question, not a legal conclusion.
4. Bill MacCartney's [Stanford downloads page](https://www-nlp.stanford.edu/~wcmac/downloads/) says its linked materials are being put in the public domain and describes his XML conversion, including declarative question rewrites and cleanup. That statement applies to his materials as presented there; the retrieved page does not establish authority to relicense all underlying consortium-authored text.
5. Amblard et al. (2020), [“A French Version of the FraCaS Test Suite,” DOI 10.18653/v1/2020.lrec-1.721](https://aclanthology.org/2020.lrec-1.721/), states that the French version used MacCartney's XML as its starting structure and that the French resource is CC BY-NC-SA. It reports 346 numbered entries, of which four are examples rather than inference problems. Its own license does not grant rights to the English source.

The source review also confirms that source-faithful inventory and answer policy are not reducible to the five-label project decoder: published work notes that the suite contains 346 numbered entries but only 342 inference problems, and answer forms can include unknown or qualified/explanatory answers. These are metadata/protocol facts; no item was classified or scored here.

## Incidental excerpt exposure

The Exa search results and a fetched LREC 2020 paper page included excerpts containing FraCaS item text. This was incidental to locating rights/provenance and answer-policy sources. The exact examples are deliberately not reproduced, analyzed, or used. No full benchmark PDF, XML, data archive, split, or row file was deliberately fetched; no item was scored, used for model construction, or used to tune a route. Since example text nevertheless appeared in retrieved source excerpts, the project's former unqualified statement “no item content was accessed” is no longer accurate after this date.

Treat FraCaS as **prior item-text exposure present; no evaluation use**. Do not call the suite untouched or blind in future work. No confirmatory result has been contaminated because no model fit or scoring occurred; any future study would need a new predeclared protocol that records this exposure and avoids claims of a clean untouched test. The rights, exact-artifact provenance, answer adjudication, and independent reviewer gates remain closed.

## H / T / D / C / U

- **H:** Official project-hosted notices may support a scoped reuse route for the extracted PDF, but only if the grantor's authority and handling of the D16 authors' rights are sufficiently documented; a source-faithful 342-inference/4-example inventory can be fixed before any deliberate item-level use.
- **T:** Compare the GU-CLASP page, extracted-PDF notice, D16 copyright page, MacCartney's conversion notice, and the French-version provenance statement. Record the incidental excerpt exposure. Do not request or parse the full PDF/XML.
- **D:** Rights/provenance status remains `NOT_CLEARED`; item access remains blocked; exposure status is `INCIDENTAL_ITEM_TEXT_EXCERPTS_SURFACED_NOT_USED`. H1/H2/H3 are `NOT_RUN`.
- **C:** The GU-CLASP project page may represent an authorized grant by a co-author or project steward; the fetched pages alone do not establish authority or negate that possibility. Conversely, a license notice alone is not proof of permission from all rights holders.
- **U:** No direct rights-holder permission record was found in the reviewed pages. The exact scope of the CC BY grant and downstream permission for model-derived artifacts remain unresolved. No complete machine-readable inventory or answer adjudication was performed.

## Search record and references

Three targeted Exa searches returned 24 result slots in total. The relevant primary/author-associated sources were the GU-CLASP MultiFraCaS page, its linked D16 and extracted-suite PDF, Stanford's MacCartney downloads page, and the LREC 2020 French-version paper. Search/fetch excerpts surfaced item text as described above; these snippets were not retained as data or copied into results. No paid API or external compute was used.

Overall project objective remains **ACTIVE / NOT COMPLETE**. The next safe step is a human review of the rights/provenance record or a different rights-cleared candidate; do not open the FraCaS payload under the old no-exposure assumption.
