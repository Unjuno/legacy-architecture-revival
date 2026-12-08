# RAMS H1 preregistration Amendment 005 — fixed role vocabulary

Date: 2026-12-08. Registered before reading the official ontology file or fitting a model.

## Clarification

For each event type, the candidate role vocabulary is exactly the set of role names listed for that event type in the RAMS 1.0c `scorer/event_role_multiplicities.txt` file. A and B receive the same role vocabulary. The official multiplicity counts are used only for the registered secondary type-constrained decoding; primary scoring is unconstrained and may predict any ontology-listed role without applying those count caps. Gold event type remains supplied to both systems as already registered.

The ontology file is a release schema/decoding resource, not a held-out label file. It may be opened after this amendment and its SHA-256 recorded. Before fitting, verify in aggregate that every train gold role is listed for its event type; stop without fitting on any mismatch. Do not inspect development/test gold labels for this check. The file is used at inference, so its read/initialization cost is included in complete-path measurements; its row contents are not copied into repository artifacts.

This makes role candidate generation deterministic and prevents either model from inventing roles outside the release schema. It does not alter width-16 candidate spans, thresholds, H1 endpoints, or test access rules.
