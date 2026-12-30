# WikiText-2 byte-level WFA screen

**Registered outcome: FAIL (H3, this configuration and task).** This archive reports a two-state stochastic weighted finite automaton (WFA) compared with a byte 5-gram modified Kneser–Ney model on the pinned WikiText-2 raw-v1 test split. The failure is driven by a large language-model quality gap, despite faster measured inference and a much smaller serialized WFA table.

## Result

| Measure | Two-state stochastic WFA | Byte 5-gram modified Kneser–Ney |
|---|---:|---:|
| Test bits per byte (lower is better) | 4.2500047 | 2.0930805 |
| Derived byte perplexity (`2^BPB`) | 19.0274 | 4.2666 |
| Median end-to-end latency, 10 repeats | 1.0412 s | 5.5716 s |
| End-to-end throughput | 1,240,875 bytes/s | 231,894 bytes/s |
| Serialized model/table bytes | 8,672 | 9,131,742 |
| Separate inference process peak RSS | 264,984 KiB | 264,984 KiB |
| Offline fitting time | 75.94 s for 9 WFA fits | 19.75 s |

The paired test article loss difference (WFA − n-gram) is **+2.18219 bits/byte**, with a 10,000-replicate paired article bootstrap 95% interval **[+2.14709, +2.21676]** (seed 20261204). The registered noninferiority margin was +0.10 bits/byte. The interval's lower bound exceeds that margin, so the registered decision is **FAIL**. The WFA throughput ratio is 5.351× and its serialized table is about 1,053× smaller. Peak RSS ties, because measured process memory includes the shared Python runtime and dependencies. The speed and table-size findings do not offset the quality failure.

## What was evaluated

- **Task:** byte-level next-symbol language modeling, including stop/EOS scoring; denominator is UTF-8 test bytes excluding EOS.
- **Corpus:** `Salesforce/wikitext`, `wikitext-2-raw-v1`, immutable revision `b08601e04326c79dfdd32d625aee71d232d685c3`.
- **Test set:** 4,358 source rows grouped as 60 articles; 10,951,562 train UTF-8 bytes / 600 articles and 1,148,007 validation bytes / 60 articles. Test source SHA-256 is `5f1bea067869d04849c0f975a2b29c4ff47d867f484f5010ea5e861eab246d91`.
- **WFA:** two hidden states; Baum–Welch with 20 EM iterations; three initialization seeds and three symmetric Dirichlet pseudocounts; selection by validation BPB. Selected seed 107 and α=0.1, validation BPB 4.25341. The selected model passes row-normalization and total probability-mass checks.
- **Baseline:** byte 5-gram modified Kneser–Ney, discount 0.75; unigram floor selected from three candidates using validation only. Selected floor 1e-9; validation BPB 2.06905.
- **Test procedure:** fixed model choices before test scoring; paired per-article scoring; 10,000 paired bootstrap replicates. Each full timed path includes row-string UTF-8 encoding, article grouping, model lookup/evaluation, and EOS scoring. The two methods ran in separate clean subprocesses, one warm-up then 10 timed repeats, same CPU/runtime and one-thread settings.
- **Environment:** Python 3.12.14, NumPy 2.3.5, PyArrow 19.0.1, GCC 14.2.0; AMD EPYC 9V74; `OMP_NUM_THREADS=OPENBLAS_NUM_THREADS=MKL_NUM_THREADS=1`. CPU frequency governor was unavailable. Energy was not measured.

Exact protocol, H/T/D/C/U, source citations and segmentation rules are in [the registered plan](../../research/R2_WIKITEXT_CHARACTER_LM_PLAN.md). The implementation and dependencies are in [the experiment guide](../../experiments/wfa_minimal/WIKITEXT_BYTE_LM.md). The dataset card records CC BY-SA 3.0 and GFDL notices; see the plan for attribution. No corpus text, generated text, or fitted checkpoint is stored here. Only source digests, metadata and numeric per-article metrics are archived.

## Reproduction and verification

Fetch the pinned dataset through the runner and reproduce the full experiment with:

```bash
uv pip install -r experiments/wfa_minimal/requirements_wikitext.txt
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  python experiments/wfa_minimal/wikitext_byte_lm.py \
  --cache /tmp/legacy_wikitext2_cache \
  --out results/wikitext_byte_lm_20261204
```

This command refits the models and re-scores the test split. It requires network access to the pinned public dataset. The small archive verifier only rechecks saved hashes, numeric aggregates and the registered decision; it does **not** refit or independently regenerate predictions:

```bash
python scripts/verify_wikitext_byte_lm.py
(cd results/wikitext_byte_lm_20261204 && sha256sum -c SHA256SUMS)
```

The exact runner and C-kernel hashes used are in `manifest.json`. The source data files themselves are not included, so a reproduction fetches the pinned source and verifies its digests.

## Interpretation and limits

This is a narrow H3 FAIL for one deliberately tiny WFA, one byte representation, one English corpus, and one conventional n-gram comparator. The WFA retained clear serialized-table and measured throughput advantages, but its predictive distribution is too poor to meet the registered quality threshold; the overall runtime RSS did not improve. It does **not** test learned modern representations, knowledge transfer, H1, H2, out-of-domain or long-dependency generalization, energy, larger/variable-state WFAs, or why historical systems underperformed. It is not evidence that all WFA variants fail.

Pre-fit protocol corrections are retained in the registered plan: requiring blank rows adjacent to article headings excluded 29 table/text delimiter matches, and a buffer-reset defect discovered in structural-only parsing was corrected before any fit or test access. Validation and test both yielded the required 60 articles under the fixed final parser. These changes and the preserved failed structural attempts are not hidden or retroactively described as model results.
