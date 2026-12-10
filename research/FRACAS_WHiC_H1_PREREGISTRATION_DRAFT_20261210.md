# Draft H1 protocol: contextual lexical relations in a classical natural-logic engine

Date: 2026-12-10. Status: **DRAFT_ONLY; NOT_REGISTERED; NO_DATA_PAYLOAD_ACCESSED; NO_MODEL_RUN.** This draft defines the smallest potentially executable representation experiment found in the FraCaS follow-up. Do not download WHiC/FraCaS data or score anything until the data-free engine, relation mapping, parser/alignment scope and independent verifier are frozen in a committed protocol amendment.

## Scope

This is a bounded study of a NatLog-inspired natural-language inference engine. It does not reproduce the historical NatLog implementation, which was not located, and it does not test the full FAUSTUS View Application. The fixed execution mechanism is a seven-relation natural-logic composition engine with token-edit relations projected through monotonicity. Only the source of the lexical relation representation varies.

### A/B/C groups

- **A — static lexical control:** a pinned WordNet release supplies context-independent synonym, hypernym/hyponym, antonym and other lexical-relation features; fixed hand-authored rules handle relation classes outside that inventory.
- **C — learned sparse representation:** a logistic classifier trained on WHiC supplies the directed contextual-hypernymy feature from TF-IDF features over each context and target-word string. This is the simple learned representation control.
- **B — learned contextual representation:** the same WHiC examples and binary target train a logistic head over frozen contextual target-token representations from `sentence-transformers/all-MiniLM-L6-v2`, revision `1110a243fdf4706b3f48f1d95db1a4f5529b4d41` (Apache-2.0). The Transformer is an H1 feature extractor and remains charged in inference measurements; this is not a lightweight-serving claim.

A, B and C feed the same tokenization, alignment, edit mapping, monotonicity projection, relation-composition table and final answer decoder. For B/C, the directed classifier is queried in both directions. A positive only forward maps to forward entailment; positive only reverse maps to reverse entailment; positive both ways maps to equivalence; negative both ways falls back to A's fixed non-hypernymy relation. Thresholds are fixed at 0.5 unless the data-free implementation audit identifies a mathematical calibration need, in which case an amendment must be committed before any model fit.

### H / T / D / C / U

**H — falsifiable H1.** On the NatLog paper's 75 “applicable” FraCaS items (sections 1, 5 and 6, after the paper's degenerate and multi-premise exclusions), replacing the static lexical representation with a WHiC-trained contextual representation, while holding the natural-logic execution path fixed, improves end-to-end answer accuracy. The primary contrast is B−C; A is a static reference. This is a public challenge-set screen, not a sealed confirmation or historical-cause test.

**T — minimum test.** First implement and independently audit the relation algebra, fixed fallback mapping, edit ordering, parser/alignment interface and answer mapping using data-free fixtures. Then bind (1) the exact FraCaS extracted-PDF SHA-256, (2) the pinned WHiC author-repository commit and data split hashes, and (3) the model snapshot hash in a pre-fit amendment. Read only the allowed WHiC training/development rows; keep the author test split unaccessed until the three routes and all thresholds are frozen. Train five independently seeded B heads and the same five train/dev partitions for C; choose checkpoints and settings using WHiC development only. After training, run one WHiC test evaluation as an atomic-relation adequacy check, then one FraCaS evaluation across A/B/C. The 75 FraCaS cases are not used for fitting, threshold selection, or error-driven edits. FraCaS is public and small, so this remains exploratory rather than confirmatory. Archive raw predictions locally with hashes; publish aggregate outcomes and code, not source text.

**D — decision rule.** This study can produce only an `EXPLORATORY_SCREEN_PASS`, `EXPLORATORY_SCREEN_FAIL`, `UNCERTAIN`, or `NOT_RUN` on the public FraCaS subset. Screen pass requires (i) B exceeds C by at least 5 percentage points in mean FraCaS exact accuracy over five seeds and the paired 95% item-bootstrap interval has lower bound above 0, and (ii) B's WHiC held-out macro-F1 is no more than 1 pp below C. Screen fail if the FraCaS interval's upper bound is below +5 pp or the WHiC adequacy condition fails; otherwise UNCERTAIN. Bootstrap over paired FraCaS item IDs within the three published sections and seed draws; report the interval as conditional on this fixed, small suite. No status from this screen qualifies as overall H1/H2/H3 completion or independent confirmation.

**C — competing explanations.** WHiC is generated from WordNet synsets and example sentences, so B/C may reproduce source-resource regularities rather than learn transferable context semantics. The pretrained MiniLM may have encountered FraCaS in pretraining; contamination is unknown. WHiC labels are automatically generated from WordNet synsets/example sentences, so the WHiC test measures agreement with that construction, not independent semantic truth. Improvements may reflect WHiC supervision, tokenizer/parser interaction, alignment choices, or implementation differences. The 2007 “applicable” subset is an author-selected public subset and the task has only 75 cases. A clean result cannot establish that historical NatLog failures were caused by representation construction.

**U — uncertainty.** There is no executable NatLog source release bound to the historical paper in this audit. The draft's project engine must be an explicitly labeled reimplementation, with fidelity limits reported. We have not accessed WHiC or FraCaS rows, validated that enough FraCaS items produce a WHiC-applicable edit, resolved all term-level provenance for WordNet-derived WHiC content, checked train/dev/test reversed-pair leakage, or profiled CPU cost. No benchmark evaluation or model fitting has occurred.

## Data and source policy

1. FraCaS: use only the author-associated MultiFraCaS extracted suite PDF, whose first page displays a CC BY 4.0 notice; cite the 1996 D1.6 and do not redistribute text. The XML endpoint currently returns HTTP 503 and is excluded from the planned run. Before content access, record PDF SHA-256 and any applicable attribution/notice text in the amendment.
2. WHiC/CONTEXT-WN: the author repository at commit `d3847c4009874017b39680d942755ebfcd0f6965` declares CC BY-SA 4.0 for the data and contains `data/train.tsv`, `data/dev.tsv`, and `data/test.tsv`. It is derived from WordNet example sentences. Carry the repository attribution and source license terms; preserve all notices; do not publish data rows. Before fitting, audit duplicate and reversed `(word_left, word_right)` groups across the official splits using a preregistered rule. If unordered pair groups cross partitions, exclude the entire overlapping group from every partition and publish only aggregate exclusion counts. The official test stays sealed until model freeze.
3. MiniLM: pin the listed Apache-2.0 snapshot and exact file hashes in the amendment; verify the 90,868,376-byte `model.safetensors` digest before use. No paid API, external model call, or nonlocal inference is permitted.

## Required pre-data code gates

1. Freeze the exact seven-relation algebra and all fallback/tie rules from the primary NatLog sources; verify with a separately coded finite oracle.
2. Freeze tokenizer, parser, edit alignment and monotonicity projection. The scope must reject inputs or structures outside the registered subset rather than silently guess.
3. Demonstrate through a data-free interface fixture that A/B/C differ only in the registered lexical relation provider and share the same execution path.
4. Profile the full CPU path and five-seed training projection before downloading any dataset payload. Record exact environment, threads, batch size, precision, backend, memory and time boundaries. If the budget or WHiC-applicable FraCaS coverage is inadequate, stop before data access and mark `NOT_RUN_SCOPE_OR_BUDGET`.
5. Commit the completed implementation audit and amendment before payload access or any fit.

## Claims explicitly out of scope

This is H1 only. It does not compare serving efficiency against a high-performance teacher (H2), does not compare the classical engine against a trained compact end-to-end model (H3), does not prove historical causes, and does not remove attention from the B feature extractor. A successful exploratory screen would motivate a new, independently sampled confirmation set and a separately registered full-path H2/H3 cycle.
