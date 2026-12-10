# Post-hoc diagnostic addendum — train only

Date: 2026-12-08. **Exploratory; depends on the already-opened English Task 15 train member.** The frozen parser output remains `FAIL_SOURCE_ALIGNMENT`; review of the preregistered D wording yields `UNCERTAIN_IMPLEMENTATION_DEVIATION` because answer morphology, the standalone bijection condition, and the inspected rewrite's known nonidentity with the original dataset were not accounted for. This addendum does not repair the parser, redefine the gate, or authorize access to any test member. See [`DECISION_CONFORMANCE_ADDENDUM.md`](DECISION_CONFORMANCE_ADDENDUM.md) and [`SOURCE_RELATIONSHIP_ADDENDUM.md`](SOURCE_RELATIONSHIP_ADDENDUM.md).

The registered audit used singular animal names as graph entities but compared answer labels only against plural forms. The actual answer-label frequency is `cat` 290, `mouse` 252, `sheep` 242, `wolf` 216. A separate implementation normalizing singular and plural labels to the same four canonical animal identities found:

- support-line pairs matching the actor→category and category→fear chain: 1,000 / 1,000;
- answer identity matching the composed two-edge chain after morphology normalization: 1,000 / 1,000;
- worlds with four distinct actor mappings: 250 / 250;
- worlds with a one-to-one mapping from the four actors to the four categories: 13 / 250.

The original fixed-gate audit counted 758 exact plural-form answer mismatches and 237 worlds that violate the source generator's one-to-one assignment. Therefore its overall FAIL remains valid for the registered *exact source alignment* claim, while the morphology-normalized result supports train-label consistency with the basic two-edge semantics. The data still do not establish which generator revision emitted the archive member. The support annotations and answers are fields in the same released training resource, so this is an internal consistency check, not independent semantic truth adjudication.

No model was fit, no test data were read, no H1/H2/H3 metric was computed, and no code or result in the registered attempt was rewritten. The full aggregate report is [`posthoc_diagnostic.json`](posthoc_diagnostic.json); the independent diagnostic implementation is `scripts/diagnose_babi_task15_train_posthoc.py`.
