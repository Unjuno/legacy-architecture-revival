# Open Dutch FrameNet candidate amendment 002

Date: 2026-12-07. This amendment supplements the original [candidate audit](OPENDUTCHFRAMENET_CANDIDATE_AUDIT_20261207.md) and [rights amendment 001](OPENDUTCHFRAMENET_RIGHTS_AMENDMENT_001.md). The candidate remains parked before dataset-derived metadata or payload access.

## Final-project paper clarifies the annotation boundary

The 2026 primary paper by Vossen, Sommerauer, and Remijnse, “From Incidents to Framing: a Dutch and English Frame-Semantic Corpus and Lexicon,” *Proceedings of LREC 2026*, pp. 3684–3696 ([ACL Anthology 2026.lrec-1.295](https://aclanthology.org/2026.lrec-1.295/)), reports 975 English primary reference texts with some human annotation. It also states that the English frame layer was primarily pre-annotated automatically with Open-SESAME: approximately 94% of English frame annotations were automatic and 6% manual/validated. Therefore the 975 document count must not be interpreted as 975 documents with wholly human-adjudicated frame/role gold. Any future H1 protocol would need an annotation-provenance filter at the frame/role level and a predeclared rule for automatic labels; it may use the human reference links as a separate target only after their provenance is established.

The authors also state that annotators were shown structured Wikidata information about each incident, including event type, location, and participants, while linking mentions and annotating frames. This is an input-privilege issue: future protocols must specify whether those candidate incident facts are available at inference. With them available, the task measures mention-to-known-event graph alignment; without them, it measures open event/entity acquisition. These are distinct tasks.

The paper's English corpus table reports 975 human-annotated reference texts, but the larger corpus has 22,002 English incidents and 25,648 English texts overall. It does not provide a ready, independent train/dev/test split in the reviewed description. Incident- and source-document-cluster counts specifically within the eligible human reference subset remain unknown; total incident counts and token/mention counts cannot substitute for independent evaluation clusters. The paper cites prior inter-annotator agreement figures of 73.7%–97.6% by annotation type from Remijnse et al. (2022); those should not be presented as a new agreement estimate for every layer of the 2026 corpus.

## Consequence

The candidate is still scientifically relevant for text-to-graph acquisition, but the likely H1 endpoint is narrower than the release's total annotation volume suggests. Do not count automatically labeled English frames as human gold or treat annotator-visible Wikidata facts as hidden inputs. A rights resolution remains the first gate; only after it may metadata establish eligible annotation-provenance strata, incident/source clusters, and a fresh grouped split. No corpus rows or labels were accessed for this amendment.

