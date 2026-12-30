# RAMS H1 preregistration Amendment 004 — qualified width-16 task

Date: 2026-12-08. Registered after the preserved width-5 gate failure and train-only span-width diagnostic, before fitting and without inspecting dev/test annotations.

## Trigger and rationale

The original width-1–5 candidate set represented 16,303/17,026 (95.7536%) train links and failed its preregistered 100% train-coverage gate. Train-only width analysis found cap 16 represents 16,998/17,026 (99.8355%) while enumerating 11,688,403 candidate spans, 2.56× the width-5 count. Cap 24 raises candidate count to 3.23× width 5 for only 18 additional train links (0.1057 percentage points of coverage) beyond cap 16. Cap 16 is therefore the largest evaluated cap that remains under the predeclared design rationale of at least 99.5% train link coverage with no more than 3× the width-5 span count. The width-5 failure and its result remain immutable.

## Change

- The registered candidate set becomes every within-sentence contiguous inclusive span of **1–16 original RAMS tokens**, shared by A and B. No gold argument spans are supplied to the models. Gold trigger and event type remain supplied as preregistered.
- Before fitting, train candidate representability must be at least **99.5%**. The observed train coverage is 99.8355% (16,998/17,026), so this gate passes. Links wider than 16 are excluded from training candidate pairs; they are not relabeled as shorter spans.
- The primary held-out test remains the official scorer over **all** gold links, so any gold width>16 is an unavoidable false negative for both routes. Also report the eligible-link metric restricted to gold links width≤16 and report test candidate coverage in the single final evaluation only. No test result may trigger a cap change or rerun.
- Width-1–16 is a new, explicitly qualified task condition and is not numerically comparable to the paper's width-1–5 full-span results. The published 6.0 test / 8.7 dev F1 values remain only historical context for the previously described width-5 condition. The existing 6.0 minimum B all-link threshold remains a conservative project decision gate, not a matched baseline claim.

## Unchanged conditions

All architectures, features, model revision, optimization, seeds, dev threshold procedure, test-label lock, source-URL clusters, H1 pass threshold (B−A ≥2 absolute F1 points and paired 95% cluster-bootstrap lower bound >0), compute cap, privacy/data-output policy, and separate H1/H2/H3 interpretation remain unchanged. Candidate and feature generation code must record the cap-16 amendment hash before any fit.
