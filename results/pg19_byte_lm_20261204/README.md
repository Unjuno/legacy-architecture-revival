# PG-19 byte-level WFA screen

**Registered outcome: FAIL (H3, this configuration and task).** This screen compares a two-state stochastic byte weighted finite automaton (WFA) with a byte 5-gram modified Kneser–Ney model on the complete PG-19 test split. The WFA has substantially faster measured inference and a much smaller serialized parameter table, but its next-byte distribution is far worse. Peak process RSS is tied.

## Result

| Measure | Two-state stochastic WFA | Byte 5-gram modified Kneser–Ney |
|---|---:|---:|
| Test bits per byte (lower is better) | 4.32522 | 2.20192 |
| Derived byte perplexity (`2^BPB`) | 20.0456 | 4.60091 |
| Median end-to-end latency (3 measured repeats) | 29.02 s | 191.24 s |
| End-to-end throughput | 1,422,713 bytes/s | 215,902 bytes/s |
| Serialized model/table bytes | 8,672 | 15,500,016 |
| Separate inference-process peak RSS | 363,148 KiB | 363,148 KiB |
| Offline fitting time | 223.60 s for 9 WFA fits | 31.89 s |

The paired per-book loss difference (WFA − n-gram) is **+2.14770 bits/byte**, with a 10,000-replicate paired bootstrap 95% interval **[+2.12438, +2.17087]** (seed 20261205; 100 books). The registered noninferiority margin was +0.10 bits/byte; because the lower interval endpoint exceeds the margin, the registered decision is **FAIL**. WFA full-path throughput is 6.590× the n-gram throughput and its serialized table is about 1,788× smaller. Peak RSS ties. These resource advantages do not rescue the quality failure.

The secondary length-tercile differences are +2.129 bits/byte for the shortest books, +2.169 for the middle group, and +2.145 for the longest group. There is no descriptive indication here that the loss is isolated to the longest books; these strata do not change the registered decision.

## What was evaluated

- **Task:** byte-level next-symbol language modeling, each whole book a separate sequence including stop/EOS probability; the denominator is UTF-8 bytes excluding EOS.
- **Dataset:** `deepmind/pg19`, immutable revision `4d28bd77e66947ad3835cf78ed7aaeb4dd87ad8b`, corresponding to the Google DeepMind PG-19 benchmark release.
- **Training:** 49 complete books selected deterministically from the train manifest, 16,771,676 bytes under the registered 16 MiB cap. The selection uses the SHA-256-ranked whole-book procedure in the protocol. It is a deliberately bounded sample, not all 28,602 train books.
- **Validation:** all 50 official books. WFA selection chose seed 107 and α=1.0 (validation BPB 4.32511); the n-gram selected floor 1e-5 (validation BPB 2.21534). Test was fetched only after these choices.
- **Test:** all 100 official books, 41,289,101 UTF-8 bytes. Test model scores were computed once; the separate timing processes then ran one warm-up and three timed repetitions each.
- **Hardware/runtime:** AMD EPYC 9V74; Python 3.12.14; NumPy 2.3.5; GCC 14.2.0; `OMP_NUM_THREADS=OPENBLAS_NUM_THREADS=MKL_NUM_THREADS=1`. CPU frequency governor unavailable. Energy not measured.
- **Offline fit:** WFA figures include nine fixed seed/pseudocount fits; baseline uses the same selected train books. Both use a single runtime implementation and byte representation.

Exact H/T/D/C/U, file-list hashes, source citations, rights metadata and the frozen train-subset procedure are in the [registered plan](../../research/R2_PG19_SCREEN_PLAN.md). The [runner guide](../../experiments/wfa_minimal/PG19_BYTE_LM.md) has commands and cache behavior. The dataset card labels the release Apache-2.0 and attributes the book corpus to Project Gutenberg; the archive stores hashes and metrics, never book text or a fitted checkpoint.

## Train-only sampling refinement

The first attempt exposed a train-sampling implementation issue: the literal cap rule could keep scanning all remaining 28,602 train entries to find a tiny file that filled a few remaining bytes. It was interrupted after fetching 225 ranked train assets. A structural-only recount found 49 selectable books totaling 16,771,676 bytes, with 5,540 bytes left under the cap. No model was fit and no validation/test book text was accessed in that attempt. Before model fitting and validation access, the protocol and runner were refined to stop once less than 64 KiB remained. This pre-fit adjustment is recorded in commit `de54af3`; it keeps the deterministic whole-book sampling rule bounded. The first attempt's partial downloads were in `/tmp`, outside Git, and created no result files.

## Reproduction and verification

Run the full study with:

```bash
uv pip install -r experiments/wfa_minimal/requirements_wikitext.txt
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  python experiments/wfa_minimal/pg19_byte_lm.py \
  --cache /tmp/legacy_pg19_cache \
  --out results/pg19_byte_lm_20261204
```

It fetches the pinned manifests and selected book assets. Keep the cache outside the repository; the full 11.7 GB training corpus is not downloaded. The archive verifier checks cached source digests and the saved numeric output without refitting:

```bash
python scripts/verify_pg19_byte_lm.py \
  --cache /tmp/legacy_pg19_cache \
  --run results/pg19_byte_lm_20261204
(cd results/pg19_byte_lm_20261204 && sha256sum -c SHA256SUMS)
```

This verifier is an archive-integrity check, not a model refit or an independent test prediction generation. The `manifest.json` includes the exact runner, shared scorer and C-kernel hashes used.

## Interpretation and limits

This is a narrow H3 FAIL for a two-state byte WFA trained on a bounded subset of one historical English book corpus and compared with one byte n-gram baseline. It does not test teacher-derived representations, H1, H2, energy, contemporary text, out-of-domain transfer, or larger WFAs. It also cannot explain why historical WFA or other classical systems underperformed. Across two small natural-text screens, stochastic two-state WFAs showed repeatable storage and throughput advantages with a large quality loss; this motivates separate representation-transfer H1/H2 experiments and better-scaled classical baselines, not a general conclusion about all WFAs.
