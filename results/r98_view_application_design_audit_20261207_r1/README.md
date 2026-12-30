# R98 FAUSTUS View Application design audit r1

Date: 2026-12-07. Status: **FIXTURE SPECIFICATION REJECTED FOR H1 USE; no train/dev/confirmation rows or model outputs. H1/H2/H3 NOT_RUN.** Overall research objective remains ACTIVE.

## Purpose

Continue the FAUSTUS View Application line without reopening R87's rejected task. R87's fixed templates gave the frozen A-v1 cue baseline 72/72 exact directed edges (100%), making its `A < 99.5%` development adequacy gate impossible by construction. That rejection and threshold remain unchanged.

R98 adds a hand-authored grammar challenge solely to identify design requirements before any row generation. It contains 18 abstract single-edge constructions (three per `I,D,S,C,F,V`) and four multi-edge compositions of 6–7 typed edges each. The entity names are placeholders, not sampled ontology data. The artifact is not a data split and has no trained model.

## Data-free diagnostic

Command:

```bash
python scripts/audit_r98_grammar_challenge.py
```

Unchanged A-v1 recovers 5/18 single-edge relation+direction pairs exactly (27.78%). A first, outcome-blind cue expansion in `baseline_a.py` recovers 13/18 (72.22%). The latter is a parser design diagnostic, not a frozen baseline or an H1 result. The four compositions are not scored because neither single-edge parser composes proposition outputs. A subsequent parser-blind author-side fixture readthrough found the intended edge endpoints invalid or underspecified: the C/F examples use a frame endpoint where a slot endpoint is required, composite C edges bind to the event instead of the patient role, and disjointness is stated in prose but absent from the machine-readable schema. See `semantic_fixture_review.json`; this is not an independent human semantic review.

These scores reveal baseline/parser weakness and task specification issues together. They do not show a non-ceiling task is research-valid. Several errors concern direction or basic phrase coverage. A further semantic audit identified that surface word order does not uniquely define typed-edge source/target; “child x is below y” and related forms need explicit construction semantics. Each fixture now records intended semantic roles, but the intended semantics are not independently adjudicated. The composite rows currently carry per-edge placeholders with null clause spans, expressly preventing their use as parser gold.

## Decision and next work

`FIXTURE_REJECTED_FOR_H1`. The current challenge cannot serve as a parser adequacy test. Any new version must independently specify each construction's clause span, source, target, relation, quantifier/scope, and type/disjointness implications. Build a separately implemented parser/oracle from a written grammar specification, not by copying the fixture edge lists or A cue table. Demonstrate on a frozen minimal-contrast set that a competent A parser is below the preregistered ceiling for a substantive reason, while not giving B extra structured inputs. If this cannot be achieved without circular template memorization, arbitrary weakening of A, or ambiguous gold, park this synthetic branch and return to a rights-cleared independently annotated source. No confirmation split may be created until a new H1 preregistration and generation guard are committed.

## Reproduction and scope

The fixture is `experiments/faustus_r87_view_application/r98_grammar_challenge.json`; its data-free audit is `scripts/audit_r98_grammar_challenge.py`. The parser expansion is in `experiments/faustus_r87_view_application/baseline_a.py` as `predict_r98`; it is expressly diagnostic only. No trained model, corpus, performance, resource, H1/H2/H3, or historical-cause claim is made. The primary-source boundary and future H/T/D/C/U gates are recorded in [the R98 research memo](../../research/R98_VIEW_APPLICATION_COMPOSITIONAL_AUDIT.md).

The exact R98 and inherited R87 mechanics stdout are archived as `audit_output.json` and `inherited_r87_mechanics_output.json`. `source_manifest.json` binds the memo, fixture, parser, and audit scripts by SHA-256; `environment.json` records Python/platform details. `semantic_fixture_review.json` records the case-by-case specification audit. `SHA256SUMS` verifies every file in this archive and passed on 2026-12-07. The inherited R87 mechanics output only verifies the prior bounded typed-graph implementation; it does not validate R98 fixture semantics.
