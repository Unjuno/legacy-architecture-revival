# R80 fit-only predicate surface audit (2026-12-08)

Status: **FIT_ONLY_DESCRIPTIVE**. This audit characterizes the already-used R80 fit records to inform a future typed-record design. It is not an H1 result, a model evaluation, or evidence about held-out generalization or historical failure causes.

## Scope and reproduction

The script reads only `results/r80_quite_h1_schema_archive_20261206_r2/train.jsonl`. It fails closed unless every record is marked `train` and belongs to ALARM, ASIA, CHILD, INSURANCE, or MUNIN. It reads no development, confirmation, or test records and no saved predictions. It trains no model and makes no threshold choice. The source SHA-256 is recorded in `audit.json`.

From the repository root, reproduce the audit with:

```sh
python scripts/audit_r80_fit_predicate_surface_overlap.py \
  --output results/r80_fit_predicate_surface_audit_20261208_r1/audit.json
sha256sum -c results/r80_fit_predicate_surface_audit_20261208_r1/SHA256SUMS
```

The JSON is deterministic for the pinned input. Predicate symbols are extracted from target atoms, wrapper names `evidence` and `query` are excluded, underscore-separated components are compared with the paired input's lowercase word tokens, and each symbol is counted once per row. A crude plural/`-ing` heuristic is reported separately; it is not a linguistic analyzer. Denominators are predicate-row occurrences, not unique vocabulary items or examples.

## Observations

There are 583 fit rows: 430 premise rows and 153 query/evidence (QE) rows. Across 1,340 premise predicate-row occurrences, every underscore component appears literally in the paired input for 648 (48.4%); at least one component appears for 994 (74.2%). The crude heuristic changes these to 52.5% and 75.2%. Across 523 QE occurrences, all components appear literally for 320 (61.2%) and at least one for 459 (87.8%); heuristic rates are 63.1% and 88.3%.

Target shapes also constrain a faithful record format:

* Premises: 405/430 contain a conditional body; 291/430 contain multiple `::` clauses, with up to six clauses; 74 contain negation.
* QE: all 153 rows have one query; collectively they contain 391 evidence facts, with up to six in one row; 75 contain negation.

These are descriptive counts from the fit data, not difficulty or accuracy measures. Token co-occurrence does not prove semantic correspondence, and the low exact-component rates do not prove that contextual learning cannot map names.

## Design consequence and next step

A typed representation must preserve rule probability, head variable/state, conditional body, negation, and grouped multi-outcome clauses (where applicable). QE must preserve the query and a variable-length set of evidence facts, including polarity. A deterministic compiler can map this typed structure to executor predicates, but it cannot by itself solve text-to-symbol canonicalization. That mapping is the key unresolved representation question: it must be learned from fit data or defined by a frozen, source-independent contract and then measured separately from parsing, solver validity, and answer accuracy.

Next, draft and audit the grammar/compiler using project-authored fixtures only. Do not inspect the reserved DIABETES/HEPAR2 development payload, tune on HAILFINDER, or access confirmation/test payload until the complete protocol, source-disjoint split, resource gate, and data-access gate are frozen. Freeze a closed grammar/lexicon baseline, matched direct-Prolog route, oracle, seeds, decode budget, and full-path cost accounting before any fresh development scoring. This audit alone does not justify a claim that H1, H2, or H3 passes or fails.

## H/T/D/C/U ledger

* **H (question):** Is the fit target surface simple enough for a fixed typed schema, and what variable structures must it represent? This audit answers only the schema-shape portion descriptively.
* **T (minimum check):** Scan the existing fit JSONL only; count token-component overlap and structural markers, with split/group assertions.
* **D (decision):** Counts are reproducible and motivate explicit multi-clause, conditional, negation, evidence-list, and text-to-symbol handling. No performance gate is defined or adjudicated here.
* **C (alternatives):** Contextual semantic mapping may succeed despite little literal overlap; the heuristic may under- or overstate morphological alignment; the target format may admit a simpler canonical form without losing inference semantics.
* **U (uncertainty):** Fit-only, descriptive, one corpus family; no independent annotation, confidence interval, held-out evaluation, model, or end-to-end timing. Historical causes, H1/H2/H3, and the project's 1 pp / 2x deployment criteria are all **NOT_TESTED**.

## Immutable inputs and outputs

`audit.json` records the source hash, scope, counts, and limitations. `SHA256SUMS` binds the audit, this report, and the script. Preserve this archive; later audits should use a new result directory.
