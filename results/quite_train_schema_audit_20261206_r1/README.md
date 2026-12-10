# R78 QUITE numeric-premise train schema audit

**Status: PASS_SCHEMA_FEASIBILITY; no model fit, prediction, or evaluation.** The primary reproducible execution is `attempt_004/`. It follows the amended, frozen plan and commit guard. Attempt 001 is preserved as an invalid JSON-field assumption; attempt 002 is a successful preliminary replay; attempt 003 is a clean-commit preflight refusal that requested no data.

## Result

The audit fetched only pinned official-train numeric-premise JSON and corresponding ProbLog premise blocks for the five R56 fit networks (ALARM, ASIA, CHILD, INSURANCE, MUNIN). All eight subnetworks had exact JSON-premise/ProbLog-block count alignment. The 430 rows had nonempty natural-language content and corresponding target blocks. A dependency-free conservative scanner categorized 424/430 targets (98.6%) into four common probabilistic-fact/annotated-disjunction forms; six targets contained punctuation outside its intentionally limited inventory. It counted 1,270 numeric probability literals and 405 conditional clauses. The inventory includes 346 normalized target skeletons and four excess exact target blocks by content hash. Natural-language and target tokens have measurable but partial overlap; this is descriptive only.

The frozen gate passed (≥100 rows, all rows paired, ≥95% scanner coverage, eight allowed subnetworks). This result makes a separate parser protocol worth designing. It does **not** verify ProbLog validity or text-to-program semantics, demonstrate an H1 improvement, measure inference accuracy/resources, or establish historical failure causes. It does not use HAILFINDER, official validation/test, WEP, QE, or reserved DIABETES/HEPAR2 data.

## Audit history

- `attempt_001_invalid_schema_guess/profile.json`: invalid initial assumption that JSON rows exposed `input`/`target`; all 430 rows were misclassified as missing those fields. The profile remains unchanged as a runner defect record.
- `attempt_002/profile.json`: successful exploratory execution after Amendment 001 corrected the source mapping. It is retained with its contemporaneous runner/protocol provenance in `ATTEMPT.json`.
- `attempt_003/ATTEMPT.json`: the clean-commit runner guard refused execution while attempt 002 artifacts were uncommitted. No data access occurred.
- `attempt_004/profile.json`: primary frozen reproduction, with registered commit, runner/protocol hashes, source hashes, runtime, counts, and restrictions recorded.
- `attempt_005/profile.json`: fresh clean-commit replay. Every field except `registered_commit` exactly matches attempt 004, including source payload hashes and all aggregate counts.

## Reproduction

```bash
python scripts/audit_quite_train_schema.py \
  --registered-commit 96c2e91a087fb3ae7332f0a834fe8b5ab69da89a \
  --output results/quite_train_schema_audit_20261206_r1/attempt_004/profile.json
(cd results/quite_train_schema_audit_20261206_r1 && sha256sum -c SHA256SUMS)
```

The exact scanner implementation and limits are in [`R78 protocol`](../../research/R78_QUITE_TRAIN_SCHEMA_AUDIT.md). The source JSON's `numeric_premises[].content` is aligned positionally with the corresponding official `.pl` premise blocks; no row text or target strings are retained.
