# DeReLab primary-source access check — attempt002

**Outcome:** `PRIMARY_TEXT_NOT_OBTAINED; SEMANTIC_AUDIT_NOT_RUN`.

## Question

Can the original formal semantics source cited by DeReLab—Horty, Thomason, and Touretzky (1990)—be read through a checked public route without paid access, so the PMPM no-parent divergence can be adjudicated against the original theory?

## Checks and evidence

- Crossref title lookup returned the work title, *Artificial Intelligence* 42(2), 311–348, March 1990, and DOI `10.1016/0004-3702(90)90057-7`. This corrects the final character (`B`) used in attempt001. Crossref response contained metadata, not article text.
- OpenAlex lookup by the corrected DOI resolved the same work and reported `is_oa=false`, `oa_status=closed`, no OA URL, and `any_repository_has_fulltext=false`. It listed a CiteSeerX summary page as a location. OpenAlex is metadata evidence, not a global proof that no copy exists.
- CiteSeerX public PDF endpoint request returned HTTP 404. The summary endpoint returned HTTP 429. Neither response provides article text or establishes why the resource could not be retrieved.
- Direct DOI request was blocked by this environment's network proxy with HTTP 403. This is a local access failure, not a publisher response.
- AlphaXiv paper lookup returned no indexed candidate.
- Exa web search returned HTTP 402 with “No API credits available.” No credits were added and the service was not retried.

## Decision

The full primary paper was not obtained or read. Do not infer the original Horty semantics from metadata, a later paper's paraphrase, or the DeReLab implementation. The four-node paper/code divergence from attempt001 remains unresolved. The DeReLab semantic audit is `NOT_RUN` pending an authorized primary-text route; no user data, paper text, benchmark payload, model, or performance measurement was used here.

## Reproduction metadata

- Date: 2026-12-26 UTC.
- Public metadata endpoints: Crossref REST works search by exact title; OpenAlex Works API by DOI `10.1016/0004-3702(90)90057-7`.
- Access probes: `https://citeseerx.ist.psu.edu/document?repid=rep1&type=pdf&doi=10.1.1.295.4692`, `https://citeseerx.ist.psu.edu/viewdoc/summary?doi=10.1.1.295.4692`, and `https://doi.org/10.1016/0004-3702(90)90057-7`.
- The environment's Exa search credentials had no credits; no paid service was used.

## Next action

Keep DeReLab conditional. Resume the primary-semantics adjudication only if an authorized full text becomes accessible; in parallel, continue other source-grounded research lanes whose prerequisites are open. Overall research goal remains ACTIVE / NOT COMPLETE.
