# R2 audit history

- **Attempt 1 — PASS, superseded:** `independent_audit_attempt1_shared_helpers.json`. It replayed all 120,960 records and met the pilot-pattern criteria, but its verifier imported the runner data generation and nearest-neighbor helpers. Its output and checksum are retained; the final conclusion does not rely on it.
- **Attempt 2 — NOT_RUN / verifier defect:** the attempted independent rewrite initially had a function-name typo (`NameError: regen_corrupt is not defined`) before it could complete. No audit output was produced or overwritten. The verifier was corrected.
- **Final audit — PASS:** `independent_audit.json` uses a verifier with independently restated constants and independent key/value/address generation, corruption, nearest-Hamming, clean lookup and SDM counter replay. It verifies saved input files and all 120,960 predictions. The runner/verifier hashes are in that output; original run data remain covered by `SHA256SUMS`.

## Protocol and analysis notes

- The committed plan said to generate all raw inputs before inference. The runner instead generated and saved each episode/address bank immediately before evaluating that block. Seeds and generation rules were fixed, there was no model selection or adaptive change based on earlier block outcomes, and the independent verifier regenerated every saved input. This is a recorded execution-order deviation.
- The bit-accuracy/logical-work archive analyzer was written after the raw run. Those are supplementary descriptive metrics from already audited rows; they did not change the registered exact-accuracy thresholds, pilot-pattern decision, or timing measurements. The analysis code and hash are retained in the repository/archive.
