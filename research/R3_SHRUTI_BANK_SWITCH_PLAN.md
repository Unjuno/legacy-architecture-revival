# SHRUTI bounded bank/switch mechanics screen

Status: preregistered before implementation (2026-12-04). This is a project-authored finite semantic model motivated by Mani & Shastri (1992), not a faithful neural circuit or CM-5 simulator.

## Primary-source basis and scope

Mani & Shastri (1992), “A Connectionist Solution to the Multiple Instantiation Problem Using Temporal Synchrony,” *Proceedings of the 14th Annual Conference of the Cognitive Science Society*, pp. 974–980, author/institution-hosted PDF: https://escholarship.org/content/qt05p5532d/qt05p5532d.pdf (SHA-256 `ad582b97c6b80b1e81daf969ad920c9b670aae577a37bdd50e976dfeda1d3b5f`), especially pp. 977–979. The source describes k predicate banks plus a k-ensemble switch, collapsing duplicate activations, allocating unique instantiations to separate banks, ignoring new instantiations at capacity, and matching multi-antecedent rules with cost that can grow as O(k^m). It also discusses approximate O(k²) network-size and O(k) switch-delay factors. These circuit-complexity claims are source claims, not CPU measurements.

This screen models finite typed entities, unary predicates, k banks per predicate, duplicate collapse, insertion-order allocation, overflow ignore, and positive two-premise Horn rules. It compares the banked engine to a full-capacity symbolic forward closure. No oscillators, learned representation, language, asynchronous SPMD, timing acceptance, or claim of biological fidelity.

## H/T/D/C/U

- **H:** With enough banks to hold every distinct predicate/entity activation, bank/switch execution returns the same closure answers as an independent set-based two-premise Horn oracle; when capacity is exceeded, only the preregistered overflow behavior differs and its lost answers are exactly those depending on ignored activations.
- **T:** Generate deterministic small theories from seeds `{17, 29, 43}` over 6 entities, 8 unary predicates, 24 binary predicates? **Correction:** use unary predicates only in this initial screen, to keep conjunction semantics clear; 8 predicates × 6 entities gives 48 possible activations. Include duplicated insertions, controlled two-premise rules, and controlled overflow cases. Sweep bank capacities `k ∈ {1,2,4,8}`. Exhaustively query all predicate/entity pairs. Compare with an independent full-capacity forward oracle; separately record exact retained activations, ignored activations, switch scans, matched conjunction tuples, queue events, and overflow-causal answer changes. Preserve inputs, all outputs, runtime environment and checksums.
- **D:** Semantic mechanics PASS only if k=8 produces exact oracle parity for all registered cases and duplicate collapse/capacity/overflow events match an independent hand-coded fixture oracle; lower-k runs must match predictions of the documented insertion-order bounded semantics exactly. Any mismatch is FAIL. No runtime threshold; no H1/H2/H3 claim.
- **C:** The generator is project-authored and much smaller than the paper’s target; insertion order operationalizes bank allocation but may differ from circuit timing/arbitration; unary-only predicates avoid testing argument binding and typed-variable compression; this does not reproduce the reported O(k^m) circuit.
- **U:** Synthetic only; no modern representation, natural language, CM-5, oscillatory activity, power, parallel runtime, or causal test of historical performance. If the toy semantics do not match the source’s bank/switch examples, stop and revise from the primary source before any expanded experiment.

## Frozen pre-run correction (2026-12-04)

Each seed contains 6 entities and 8 unary predicates only (48 possible predicate/entity activations). Rule arity is exactly two antecedent literals and one unary consequent. The query set is all 48 ground atoms. “Full capacity” is k=8 per predicate, sufficient for 6 entities. Overflow allocation is deterministic: facts are inserted in listed order, duplicate atoms collapse, then successful rule firings are processed FIFO; a new entity activation is ignored once the target predicate has k distinct active banks. The full-capacity oracle ignores banks. The lower-capacity reference is a separately written bounded forward simulator with the same insertion policy. This avoids claiming that arbitrary losses at low k are only caused by a particular proof while making the expected bounded result executable. No code or output inspected at this amendment.


## Independent verifier preregistration amendment (2026-12-04)

Before implementing the verifier, it will parse the archived theory JSON without importing the runner and implement two reference semantics independently: (1) full-capacity least-fixed-point set closure; (2) insertion-order bounded bank semantics, where rules are evaluated over all ground assignments to `?x` and `?y`, each newly enabled consequent is processed FIFO, duplicate active atoms collapse, and an activation is ignored only when its predicate has k distinct active entities. For every seed and k, exhaustively compare all 48 query predictions, final active bank contents, ignored activation set/count, duplicate count, and joined-rule derivation set. Verify checksum manifest, rows, query identity and summary aggregates.

H: the frozen screen matches both reference semantics at each capacity and k=8 matches full closure. T: write a standard-library verifier that does not import `bank_switch.py`, then audit the immutable run. D: `BANK_AUDIT_PASS` only when every per-seed/per-k atom, event set/count, prediction, summary and archive hash matches; otherwise `BANK_AUDIT_FAIL` with saved counterexamples. This is mechanics validation only. C: both systems use the same finite theory encoding and insertion-order policy; the verifier cannot establish fidelity to oscillator timing or hardware. U: no source code, original workload, or CM-5; no runtime or H1/H2/H3 claim.


## Evidence-completeness correction before rerun (2026-12-04)

Post-run audit found that the first archive stores only the ignored-activation count, not the ordered ignored activation identities. Therefore the independent verifier can validate that archive's predictions and aggregate counts, but cannot satisfy the registered event-set comparison. The prior runner’s `MECHANICS_PASS` and the verifier’s `BANK_AUDIT_PASS` labels are not accepted as the full registered gate; classify the first run **UNCERTAIN / INCOMPLETE_ARCHIVE**. Preserve it unchanged. Before any rerun, amend the runner to save a per-seed/per-k event ledger containing full final banks, ordered ignored activation identities and source, duplicate collapse events, rule firings, and join counts. A new run must use a new directory. Its independent audit must compare those event identities and summaries against a separate implementation; only then may `BANK_AUDIT_PASS` be assigned. No other protocol condition changes.


## Complete event-ledger runner amendment (2026-12-04)

The corrected rerun uses the same seeds, theories, k values, query set, and FIFO policy. The runner must write `bank_events.jsonl` with, for every seed/k, full ordered banks, sorted active atoms, ordered ignored activation identities and their source, duplicate-collapse identities and source, join-check count and successful rule-firing count. The independent verifier must compare exact ordered event lists and full banks, not only aggregates. This new run is required because the first archive omits event identities; no output from the corrected run has been inspected at amendment time. Archive to `results/shruti_bank_switch_20261204_r2/`; do not overwrite r1. The corrected combined decision remains `UNCERTAIN` until independent verification succeeds.


## Rerun execution binding (2026-12-04)

The event-ledger runner is frozen at source commit `f268f65c69772fb7fd728274e22c376e172e92cc`. The first r2 launch correctly refused to run because the command supplied a later documentation/archive commit instead of this exact source commit; it created no run output. Retry using the exact source SHA above, clean worktree, and the preregistered new output directory `results/shruti_bank_switch_20261204_r2/`.


## Derivation-ledger completeness correction (2026-12-04)

The r2 ledger saves final banks, ignored activation identities and duplicate-collapse identities, but stores only the successful rule-firing count, not the registered ground derivation set. Therefore r2 cannot meet the full verifier gate and must be labeled **UNCERTAIN / INCOMPLETE_ARCHIVE**. Preserve r2 unchanged. Before another run, amend the ledger to store every successful firing as `(rule_id, left_ground_atom, right_ground_atom, consequent_ground_atom)` in FIFO processing order, then freeze a new runner commit and use a new run directory. The independent verifier must compare the full ordered firing sequence.


## Complete derivation-ledger rerun preregistration (2026-12-04)

Rerun the unchanged fixed theories, seeds, k values, query set, FIFO bank policy and scoring. Add the full ordered successful ground firing sequence to each per-seed/k event row: rule ID, left ground atom, right ground atom, and consequent ground atom. Archive under `results/shruti_bank_switch_20261204_r3/`; do not overwrite r1 or r2. A separately coded verifier will replay each bank queue and compare complete banks, ignored events, duplicate events, firing sequence, join counts, all query predictions and full-capacity closure. H: runner ledger matches the independent bounded model exactly, and k=8 matches the unbounded closure. D: `BANK_AUDIT_PASS` only on complete event parity and checksums; otherwise `BANK_AUDIT_FAIL` and preserve counterexamples. This resolves the missing r2 artifact field, but remains a toy-mechanics test, not H1/H2/H3 or speed evidence. No outputs from r3 have been inspected.


## Complete-ledger r3 execution record (2026-12-04)

Runner source commit: `3ea2c6e37ca4fe8a5f936da427e270ab5eefd9f3`; run directory `results/shruti_bank_switch_20261204_r3/`. Independent verifier: `scripts/verify_shruti_bank_switch.py`. Result: **BANK_AUDIT_PASS**, 576 unique predictions, 12/12 full per-seed/k ledgers, exact ordered bank/ignored/duplicate/firing event parity, join/firing counter parity, k=8 full-closure parity, and all five archive hashes valid; zero failures. Aggregates across seeds: k=1 34/144 exact, k=2 56/144, k=4 100/144, k=8 144/144. Whole-process wall time 0.0643 s and peak RSS 12,416 KiB are descriptive and have no comparator. This is finite bank/switch mechanics only, not H1/H2/H3, a circuit fidelity result, a CM-5 result, or historical-causation evidence. Earlier incomplete r1/r2 archives are preserved unchanged.
