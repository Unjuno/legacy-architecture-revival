# R32 initial train/dev attempt — invalid, preserved

Status: **INVALID_RUN_PRESERVED**. The model archive and all dev metrics are excluded from H1/H2/H3 because independent replay found that the train runner placed span-closing markers one token early. The recorded vectors do not implement the registered half-open entity spans, so its metrics cannot answer the registered question.

R1 nevertheless opened FIRE train and official dev and parsed their labels. The independent audit reconstructed the exact pair IDs/targets and sentence groups, then stopped because lexical HDC prototype A differed. R1 consumed approximately 2,885 seconds; the verifier ran for about 2,160 seconds before the mismatch. The observed R1 dev metrics remain in `dev_result.json` for transparent provenance only; they are invalid and must not guide model selection or thresholds. Test payload was downloaded only to pin its size/blob/SHA; it was not parsed or scored. Dev is now closed to all model selection.

The root cause is `fit_dev.py` using `after.get(pos)` for exclusive end markers instead of `after.get(pos+1)`. For token span `[start,end)`, the closing marker belongs after token `end−1`; the R1 runner placed it before token `end`. The independent verifier used the correct half-open interpretation and exposed the mismatch. Corrected work will be a new train-only R2 H1 run, not a rewrite of this archive. No H2/H3 test evaluation is permitted from the invalid R1.

`source_manifest_fit_snapshot.json` preserves the exact manifest used by R1 (SHA matches `dev_result.json`), before the later test SHA addition. The raw R1 output is retained without sentence text. `SHA256SUMS` covers all preserved R1 artifacts and this report.
