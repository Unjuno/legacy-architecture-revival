# R27 bounded Cypher grammar mechanics — attempt 001

**Status: INVALID / FAIL_MECHANICS_TRAIN_GRAMMAR. Exclude from mechanism evidence.** This is a preserved implementation attempt, not an H1/H2/H3 result.

The frozen runner at commit `85722b56dcff1b2a37aff83653dcb967a3b911a0` used `csv.DictReader(raw.decode(...).splitlines())`. That removed embedded newlines inside quoted CSV fields. For example, a valid `RETURN ...\nORDER BY ...\nLIMIT ...` field became `RETURN ...ORDER BY ...LIMIT ...`, causing `BY` to remain as an invalid trailing token. It parsed 2,335/2,905 rows and recorded 570 failures. The separately written verifier also fails the archive (2,330 independent errors, including row-coverage and ID-order mismatches). These outcomes are retained in `run_manifest.json`, `rows.jsonl`, and `independent_audit.json`.

This is a CSV-ingestion defect, not evidence about the WFST, Cypher mechanism, or model quality. The corrected follow-up must use a real CSV text stream that preserves quoted embedded newlines, rerun under a new frozen code commit and result directory, and leave this attempt unchanged. Only the pinned train member was used; no IID/compositional/length split and no Pole graph dump was accessed. No model was trained.
