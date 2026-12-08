# R80 decode-budget saturation diagnostic r1

Date: 2026-12-08. Status: **POSTHOC_DESCRIPTIVE_ONLY**. This audit uses only archived predictions, archived component-swap results, and the train-only token-length audit. It does not reopen the R80 inputs, inspect confirmation/test data, rerun a model, or change a threshold.

## H / T / D / C / U

- **H:** Some saved generations use the full 256-token allowance. This may indicate truncation or degenerate continuation, but it cannot explain the complete failure by itself.
- **T:** Count saved output rows with 257 total sequence tokens (the decoder-start token plus 256 generated tokens) for pretrained B seeds 17/23/41; compare these with the independently archived component-swap failures and fit-only target lengths.
- **D:** If saved sequences have 257 total IDs, classify them as budget-saturated (decoder-start plus 256 generated steps). If below-budget QE outputs also fail with gold premises, conclude saturation is not a sufficient explanation. Do not infer EOS omission or a causal share without token IDs or a separately preregistered new split.
- **C:** Held-out predicate-name novelty and incorrect text-to-symbol mappings, malformed grammar, degenerate decoding, and training/optimization can all explain failures independently of truncation.
- **U:** Output token IDs were not archived, so the audit cannot determine whether EOS was emitted exactly at step 256. It does not recompile each saved output or test another budget, and cannot estimate the causal effect of a longer allowance.

## Results

| B seed | Premise sequences at 257 IDs | QE sequences at 257 IDs | Gold premises + predicted QE still fail |
|---:|---:|---:|---|
| 17 | 37/125 | 4/62 | 62/62 |
| 23 | 40/125 | 4/62 | 62/62 |
| 41 | 37/125 | 4/62 | 62/62 |
| **Total** | **114/375 (30.4%)** | **12/186 (6.45%)** | **186/186** |

The runner calls generation with `max_new_tokens=256` and records the returned sequence length including the decoder-start token. This means the full generation allowance was used, but saved token IDs are unavailable to determine whether an EOS marker was generated on the final step. It is therefore a **decode-budget saturation profile**, not proof that every such output was cut off. In contrast, the train-only tokenizer audit found maximum target lengths 126 premise tokens and 111 QE tokens, with zero targets exceeding 256. So this is a **decode-time budget-saturation profile**, not evidence that fit targets were clipped during training.

The component-swap audit shows all 62 question paths per seed fail even when gold premises are supplied. Therefore at least the 58/62 below-cap QE outputs per seed also remain unusable with gold premises. Separately, the vocabulary diagnostic found all 759/759 HAILFINDER premise predicate occurrences unseen in the fit target vocabulary. Both observations matter: the decoder used its full allowance on many rows, while identifier mapping and structural validity remain separate unresolved failures. Since no cap-ablation run was preregistered and the development set is already open, this report does not tune the cap or attribute a causal share to it.

## Reproduction

From repository root:

```bash
python scripts/audit_r80_generation_cap_diagnostic.py \
  --output results/r80_generation_cap_diagnostic_20261208_r1/diagnostic.json
sha256sum -c results/r80_generation_cap_diagnostic_20261208_r1/SHA256SUMS
```

The script records hashes of its saved-prediction, component-audit and fit-length inputs. The R80 model, original registered outputs, and historical reports are unchanged.

## Next design implication

For a fresh network-held-out study, preregister output-length budgets from fit-only target-length distributions, freeze EOS/length handling and any grammar-constrained serializer before development scoring, and score exact predicate mapping separately from syntax validity and answer accuracy. Use new held-out networks and do not reuse the already-open HAILFINDER development set to tune any of these choices. This diagnostic is not a new H1/H2/H3 result and makes no historical-cause claim.
