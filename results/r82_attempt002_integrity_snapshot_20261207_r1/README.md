# R82 attempt002 archive integrity snapshot — attempt 001

Status: **READ-ONLY FILE FINGERPRINT / NO OUTCOME REPLAY** (2026-12-07).

## H / T / D / C / U

- **H:** A deterministic inventory can fingerprint the complete R82 attempt002 archive, including generated splits, raw predictions, run manifests, independent verifications, logs, and gate output, without rerunning the model or accessing any new data.
- **T:** Recursively hash every regular file under the immutable attempt002 result directory and record its relative path and byte size.
- **D:** Inventory count and total bytes are fixed for the snapshot; each item carries SHA-256. No semantic or model-performance criterion is involved.
- **C:** Hash agreement only establishes byte identity against this snapshot; it cannot prove that the files were generated correctly or that their earlier metrics and independent verifications are valid.
- **U:** This is a repository integrity aid, not an independent reproduction. It does not reopen, rescore, or repair the R82 development split.

## Snapshot

The attempt002 directory contains **21 files totaling 8,056,721 bytes**. The inventory includes every per-seed output, the synthetic train/development/oracle data, manifests, partial gate report and archived README. The original attempt directory was not modified. `file_inventory.json` records each file path, byte count, SHA-256, and the snapshot script hash.

This snapshot supplements the attempt's existing data and run manifests; it does not replace the independent data audit, B17 verifier, or H1 gate record. R82 remains `FAIL_ADEQUACY`, H1 confirmation `NOT_RUN`, and H2/H3 `NOT_TESTED`.

## Reproduction

```bash
python scripts/snapshot_r82_attempt_integrity.py \
  results/r82_typed_ir_development_20261206_attempt002 \
  > results/r82_attempt002_integrity_snapshot_20261207_r1/file_inventory.json
```

Python standard library only. The snapshot's own README and inventory hashes are in `SHA256SUMS`.
