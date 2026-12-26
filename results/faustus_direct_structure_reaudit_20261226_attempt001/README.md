# FAUSTUS direct-structure and transfer re-audit — attempt001

Date: 2026-12-26. Status: **R109 SAVED-OUTPUT AUDIT PASS / PILOT GATES FAIL; R61 DATA AUDIT PASS / MODEL REPLAY NOT RUN**.

## R109 direct DFA structure reconstruction

Re-ran the torch-free independent audit against the committed data and metrics and re-ran the paired structure bootstrap analysis. Audit confirms 1,028 canonical targets, valid observations, product-BFS equivalence checks, baseline outputs and reported metric cross-checks. It reproduces candidate elimination equivalence 59/154 (38.31%); direct MLP equivalence 1/154, 0/154, 0/154, with valid outputs 122/154, 115/154, 109/154. Paired 95% intervals remain wholly below zero (per-seed ranges are saved in `r109_statistics_replay.json`). The registered direct-pilot conclusion remains FAIL: H08 validity below 95%, H10 below same-information candidate elimination.

This is a saved-output audit, not a fresh training run. The optional `pilot.py verify` imports PyTorch and could not run because current Python has no `torch`. The independent audit intentionally does not import the pilot runner and passed. The original comparison uses a learned MLP structure predictor, not a pretrained or generative language model. The task is synthetic and finite: three-state DFAs, 12 membership observations, fixed alphabet; it does not evaluate natural-language specifications or establish a general direct-generation limit.

## R61 FAUSTUS-style transfer data audit

Re-ran the independent development and confirmation data validators. Both returned `PASS_R61_DATA_AUDIT`; development counts are 6,000 train stories / 36,011 facts / 12,000 queries and 600 development stories / 3,608 facts / 1,200 queries. Confirmation contains 2,000 stories / 11,975 facts / 4,000 queries. The confirmation split had already been opened in the original R61 cycle; this is an integrity rerun, not a new evaluation.

The top-level R61 `SHA256SUMS` has three entries. Current `template_audit.json` and `data_audit_dev.json` match; `README.md` does not (recorded 54ae3b23… versus current 0634743c…). Preserve the historical archive unchanged. This appears to be a documentation update without a refreshed manifest; it does not imply data corruption, and is not silently repaired here. The R61 report itself records H1 PASS on its generated wording family, H2 development FAIL (student 72.83% versus teacher 97.75%), and H3 PASS_NARROW_SYNTHETIC_TASK (both 100%, classical/R-GCN 169.29×); the latter is backend- and task-specific with supplied gold graphs, not text-to-structure end-to-end evidence. Model/scorer replay was not run because its model/dependency environment is absent.

## Commands

```sh
python experiments/faustus_minimal/dfa_reconstruction/independent_audit.py \
  results/r109_dfa_direct_structure_20261226_attempt001/data.json \
  results/r109_dfa_direct_structure_20261226_attempt001/metrics.json
python scripts/analyze_r109_dfa.py \
  results/r109_dfa_direct_structure_20261226_attempt001/metrics.json
python scripts/verify_r61_data.py --input-dir results/r61_faustus_transfer_20261205_r1/data \
  --stage development --output /tmp/r61-dev-audit.json
python scripts/verify_r61_data.py --input-dir results/r61_faustus_transfer_20261205_r1/data \
  --stage confirmation --output /tmp/r61-confirmation-audit.json
```

Detailed raw outputs and environment limits are in this directory. Existing R61/R109 results were not modified.
