# GeoQuery/CHILL primary-source bottleneck reaudit — attempt 001

Date: 2026-12-07. Status: **PRIMARY-SOURCE FACTS VERIFIED; HISTORICAL CAUSE UNRESOLVED.** This is a literature reaudit only; no GeoQuery dataset, examples, labels, code release, model, or runtime benchmark was accessed.

## H / T / D / C / U

- **H:** CHILL's documented limits span representation/task coverage, semantic lexicon construction, learner bias/training data, and ILP/Prolog induction cost. The papers do not show which factor caused its reported answer-accuracy ceiling.
- **T:** Download only the two author-hosted research PDFs, fingerprint them, and check the relevant printed pages/sections with `pdfinfo` and `pdftotext -layout`. See `source_metadata.json` for hashes and the exact source map.
- **D:** PASS when the cited statements are present in the primary papers and kept separate from causal inference. The report summarizes operator mechanics and evaluation metric (1996, pp. 1052–1054), representation coverage (1997, p. 46 / §5.3.4), induction/scale/bias limits (1997, p. 51 / §7), and the distinct historical machine timings (1997, pp. 47 and 51). All are confirmed in the author PDFs.
- **C:** Author reports are not controlled ablations. Their aggregate figures cannot establish representation as the cause, nor can modern results retroactively do so. Reported hardware/timing contexts differ.
- **U:** This provides no H1/H2/H3 result, no dataset validation, no reproduced CHILL implementation, and no modern performance measurement. The R99 candidate remains conditional.

## Interpretation

The source makes a clear design distinction: CHILL learns shift-reduce control rules, while Geoquery-specific structures are built by introduce, co-reference, and conjoin operators over a hand-designed, executable query language. The original reported endpoint is executed answer-set equality, with parse failure distinguished from a spurious executable parse. The 1997 report documents both queries outside the representation and requests more examples, more efficient induction, stronger language-specific bias/background knowledge, and automatic semantic-lexicon acquisition. These observations motivate separate, falsifiable interventions; they do not identify a single historical failure cause.

## Preserved materials

The source URLs, source PDF byte counts and SHA-256, printed-page crosswalk, and retrieval environment are in [`source_metadata.json`](source_metadata.json) and [`environment.json`](environment.json). Raw PDFs are not redistributed here. `SHA256SUMS` fingerprints the archive files except itself. No external compute or paid service was used.
