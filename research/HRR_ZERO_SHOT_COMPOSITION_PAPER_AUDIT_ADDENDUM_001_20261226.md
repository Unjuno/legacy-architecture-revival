# HRR paper source-audit addendum 001: saved aggregates and candidate space

Date: 2026-12-26. This addendum extends [the source/protocol audit](HRR_ZERO_SHOT_COMPOSITION_PAPER_AUDIT_20261226.md). It accesses only the author repository's aggregate JSON files at the already pinned commit; it does not access benchmark rows, predictions, checkpoints, or the dataset mirror.

## Saved aggregate cross-check

The author repository's `results/final_results.json` and five `results/hop2_atomic_probe/hop2_atomic_probe_seed_{1,2,3,4,42}.json` files were read by Git blob at commit `5f776f151c49106c5c34204b3c0db00feb0a61e2`. Their Git blob IDs and SHA-256 hashes are in [attempt 002's source manifest](../results/hrr_zero_shot_paper_source_audit_20261226_attempt002/source_manifest.json). The JSON snapshots contain aggregates only; the files are preserved in that attempt for offline arithmetic replay.

The saved full-test MRR means are HRR 0.35746255 (SD 0.00236778) and FHRR 0.35028984 (SD 0.02053471), matching the rounded Table 1 values. The five saved 200-query hop-2 atomic top-1 rates yield HRR mean 0.0700 and population SD 0.01643; FHRR mean 0.1260 and population SD 0.05731. These match Table 5 when its `±` values use population SD. The aggregate archive cross-check is `PASS_SAVED_AGGREGATES_MATCH_PAPER_ROUNDED_VALUES`; it verifies arithmetic consistency of author-saved summaries only, not model execution, data correctness, or independent replay.

## Additional source mismatch: prediction candidates include relation tokens

The paper describes 14,541 entities and 237 relations (p. 7). The code creates one `all_tokens` mapping over every head, relation, and tail token and sets `VOCAB = len(tok2id)` (`modal/modal_experiment1.py`, lines 175–180). Its `entity_emb` and relation-role tables both use `vocab_size` (`lines 260–268`), and the entity cleanup scores the complete `entity_emb.weight` (`lines 280–284`). The `VOCAB` is passed into the model at line 572. The author's aggregate JSONs report `vocab=14,778`, exactly 14,541 + 237, and report chance as `1/14,778`.

Thus the prediction codebook includes the 237 relation IDs alongside entities, while the task defines answers over the entity set. A relation ID can win the output argmax and be scored as wrong, and the chance denominator follows this expanded output space rather than the stated entity set (`1/14,778` vs `1/14,541`). The numerical difference in a uniform singleton baseline is small, but it confirms a code/task output-space mismatch and can affect measured top-1 accuracy. The exact effect on scores is unknown without execution or row-level artifacts.

## H / T / D / C / U update

- **H:** Public aggregate files should reproduce rounded reported values; the model's answer codebook should be restricted to entities under the paper's task definition.
- **T:** Inspect only the six aggregate JSON snapshots and source already hash-bound in attempt 001; run `python scripts/audit_hrr_public_aggregate_snapshots.py`.
- **D:** Aggregate arithmetic passes against rounded paper values. Candidate-space/task alignment fails at source level because relation tokens are included in the entity prediction codebook. No experiment result changes; H1/H2/H3 remain `NOT_RUN`.
- **C:** A unified symbol vocabulary may be an intentional internal embedding design, but it does not justify allowing relation-token rows in the externally scored entity answer set unless the scoring masks them.
- **U:** No data split rows, held-out answer sets, checkpoint, or prediction tensor was accessed. The effect on accuracy, p-values, and conclusions is not quantified. Saved aggregate consistency does not independently validate the underlying computations.

## Decision

Retain the paper as a limited HRR capacity hypothesis and a useful source-audit case. Its saved aggregates match the paper, but that consistency does not resolve test-path availability, set-valued/dependent-row scoring, or candidate-space mismatches. Do not use its reported near-chance performance as evidence for an essential HRR limit or as an H3 comparison. No paid Modal compute was used.
