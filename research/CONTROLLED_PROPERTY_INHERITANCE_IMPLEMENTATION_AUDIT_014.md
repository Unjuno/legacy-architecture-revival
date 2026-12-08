# Controlled Property Inheritance Implementation Audit 014

Date: 2026-12-08
Scope: H2 extraction replay route/world scoping; synthetic mechanics only.

## Finding

Amendment 005 freezes C extraction to five selected 16-entity KBs per seed/partition, while the previous extraction replay required a graph output for every world in its input file. That prevented an honest C output file from passing independent coverage checks without fabricating records for unselected worlds. The bundle verifier also did not assert that the extraction replay covered exactly the extraction-bearing route subset or declared H2 groups.

## Change and evidence

`verify_controlled_property_extractions.py` now derives C's exact five-world scope from the hash-seeded PCG64 sample, requires each declared small-world group to contain the complete ordered 100-world development or 250-world confirmation inventory, evaluates C quality only on those selected worlds, and rejects missing/out-of-scope C records. Explicit route inventory distinguishes A/B/C/F/O extraction output from D/E/G predictions that have no raw fact extraction. The run-manifest verifier binds the extraction replay's full route list, H2 groups, and scoped extraction route keys.

The scope mechanics fixture passes three cases: valid five-world C scope, missing selected record rejection, and unsampled-world record rejection. Existing raw extraction mechanics and the schema-v2 manifest mechanics also pass. These are integrity checks only; synthetic gold strings are not model results.

## Remaining work

Implement the pinned FLAN-T5 C/D H2 runner and its prompt/output handling; integrate A/B/C/D/E/G/O into one schema-v2 runner; run full temporary end-to-end mechanics and measured resource profile before any registered evaluation. No H2 quality result or overall architecture claim follows.
