# R87 view identity source recheck (2026-12-10)

Status: **PRIMARY-SOURCE INTERPRETATION; NO NEW DATA OR MODEL.** This rechecks the project-level choice made in R87 mechanics amendment 002 against Norvig (1989) §9.3, after that amendment's diagnostic passed. It does not invalidate that attempt's result under its declared project contract.

## Source reviewed

Norvig, “Marker Passing as a Weak Method for Text Inferencing,” *Cognitive Science* 13(4), 569–620, DOI 10.1207/s15516709cog1304_4. The author-hosted PDF is the previously verified copy with SHA-256 `b764cbe6deaf82120c6e19acc61640bf9c9968850166e03976f6fd1c51fb9686`; printed pp. 609–610 (§9.3). No new external source or corpus was accessed.

## Relevant source evidence

- Printed p. 609 describes a stored mapping between `KILLING` and `DEFEAT-CONVINCINGLY`; it says a constraint/view path collision proposes applying that view only if doing so can repair the initiating constraint violation.
- Printed p. 610 reports two applications of the same mapping for the two role fillers: Yankees as the `DEFEATED` of the defeat event and Red Sox as its `DEFEATER`. A View Application is therefore contextual: the stored mapping participates in a particular violation/role decision.
- The same page says that when multiple views apply, FAUSTUS first removes a view dominated by another in favor of the most specific; when that does not decide the case, it defers. The chairman/meeting example has two competing time-to-distance interpretations, and FAUSTUS returns both without selecting.
- Tables 2–3 identify the path pair and inference class, but do not formally define a canonical view ID, a mapping-equality rule for distinct source concepts that share a target, or the complete dominance relation.

## Interpretation boundary

Treating graph facts as set-valued remains a sensible idempotence contract for duplicate identical triples. However, amendment 002's decision to identify candidates solely by target concept is not established by §9.3. A `V` triple represents a stored source-to-view mapping, and a View Application uses that mapping in a context. The conservative next implementation hypothesis is therefore to preserve distinct `(V source, V target)` mappings as separate candidates within each decision context, while deduplicating repeated identical triples. The paper does not fully specify how specificity should compare such mappings; the next finite diagnostic must keep source types incomparable when it expects a deferral, and keep target-type specificity comparisons separate.

No conclusion is drawn about KODIAK's exact internal view identity. This is a bounded source reading, not an independent human semantics review. No H1/H2/H3, performance, or historical-cause result follows.
