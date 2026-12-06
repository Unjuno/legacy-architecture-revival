# Norvig (1989) bibliography and source-stated limits

Status: **PRIMARY-SOURCE AUDIT, 2026-12-06**. This corrects a venue/page-range error in the R75 source-scope audit and records source-stated computational strengths and limits. It does not alter any experiment, data, or decision threshold.

## Bibliographic adjudication

The author-hosted article PDF identifies the work as *Cognitive Science* 13 (1989), pages 569–620. Peter Norvig's CV independently lists *Cognitive Science*, 13(4), 569–620; the 1989 volume contents list the article at pages 569–620 in issue 4. Wiley's publisher record gives the exact title, author, journal, and 1989 publication date under DOI `10.1207/s15516709cog1304_4`. Crossref's API also returns the same title, author, journal, and year for `10.1016/0364-0213(89)90024-4`, which remains a cited DOI alias. The prior description “*Artificial Intelligence* 41(1), 55–67” was wrong and is corrected in the R75 source-scope audit and crosswalk.

Primary source: Norvig, Peter. 1989. “Marker Passing as a Weak Method for Text Inferencing.” *Cognitive Science* 13(4): 569–620. Publisher DOI: [10.1207/s15516709cog1304_4](https://doi.org/10.1207/s15516709cog1304_4). Alternate DOI record: [10.1016/0364-0213(89)90024-4](https://doi.org/10.1016/0364-0213(89)90024-4). Author-hosted PDF: <https://www.norvig.com/marker-passing.pdf>, SHA-256 `b764cbe6deaf82120c6e19acc61640bf9c9968850166e03976f6fd1c51fb9686`.

## What the source says about the mechanism

- **Bounded partial inference, not complete understanding:** §1–2, printed pp. 571–575, positions the work as a bounded “case study” between inadequate and intractable approaches. Marker passing proposes direct, path-shaped connections; the article says it is not intended to find every type of inference or interpretation. It deliberately accepts that some global interpretations will be missed.
- **Recognized path shapes bound propagation:** §8.2, printed p. 601, describes preprocessing useful path halves into a finite-state recognizer. A marker carries a recognizer state; propagation stops when no adjacent link follows a recognized useful path. The published recognizer has nine states, so its state fits in four bits. The article contrasts this with a naive check of up to `n²` marker pairs at a concept with `n` markers; the exact reduction depends on the selected path halves and collision types. These are source algorithm claims, not a measured comparison against a modern runtime.
- **Parallelism does not remove all cost:** §8.3, printed pp. 601–603, says marker propagation itself can be parallel, but collision evaluation cannot always be parallelized. It therefore seeks to suppress spurious inferences while keeping propagation focalized. A roughly 10% useful-collision figure is reported as Charniak's communication and as corroborated by Norvig's experience with an energy-based marker passer; it is not a universal measured rate for the finite-state implementation.
- **The paper says the marker mechanism is replaceable:** §12, printed pp. 617–618, explicitly says “marker passing was not crucial to the project” and notes that breadth-first search could substitute if it found equivalent inference types. Thus a modern revival must test marker passing against a competent equivalent search baseline; source fidelity alone does not establish an advantage.

## Source-stated representation and integration limits

- **Parser ambiguity and module isolation:** §2, printed pp. 574–575, calls the lack of interaction between parser and inference mechanism a serious problem. The parser cannot supply genuinely ambiguous representations, and the article does not address parser details. In an example later in §3, printed p. 578, FAUSTUS cannot consider an alternate modifier attachment because the parser has already committed to an attachment. In §11, printed p. 612, an incorrect prepositional attachment likewise lies outside FAUSTUS because it is not integrated with the parser.
- **Deterministic agenda selection can miss global interactions:** §10 and §12, printed pp. 612 and 618, describe a fixed, deterministic evaluation order that avoids exhaustive combinations, whose complexity would be exponential. The tradeoff is that deeply intertwined candidate inferences may require joint consideration; FAUSTUS does not backtrack after accepting one inference and cannot handle some texts that first induce one interpretation and then reveal its opposite.
- **No global coherence criterion:** §12, printed p. 618, says the suggestion-finding and suggestion-evaluation mechanisms are not fully integrated. FAUSTUS collects suggestions and accepts as many as possible, but does not detect that there may be “too few” inferences to make a text coherent.
- **Knowledge quality is central:** §12, printed pp. 617–619, characterizes the project as a representation-design exercise: the shared algorithm's success depended on good domain representations. The conclusion says more powerful text processing needs better and more complete knowledge representations, better integration with neighboring modules, and a tractable way to constrain abduction search.

These statements support testable hypotheses that weak representation construction and poor module integration limited the demonstrated system. They do **not** prove that representation was the sole or primary cause of any historical performance shortfall. Nor do they imply that modern extraction will eliminate the mechanism's deterministic-search, ambiguity, coherence, or coverage limits. H1, H2, H3 and historical-cause claims remain separate.

## Reproduction and verification

- Author PDF hash and printed page numbering were already checked locally with `pdftotext -layout`; see [R75 source-scope audit](R75_SOURCE_SCOPE_AUDIT_20261206.md).
- Publisher metadata: <https://onlinelibrary.wiley.com/doi/10.1207/s15516709cog1304_4>.
- Author CV: <https://www.norvig.com/resume.html>.
- 1989 issue table of contents: <https://dblp.org/db/journals/cogsci/cogsci13.html>.
- Crossref metadata endpoint, queried 2026-12-06 for each DOI: <https://api.crossref.org/works/10.1207%2Fs15516709cog1304_4> and <https://api.crossref.org/works/10.1016%2F0364-0213%2889%2990024-4>.
