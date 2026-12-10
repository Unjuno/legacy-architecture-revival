# WiC sense-context H1/H3 confirmation

**Status:** completed one frozen test evaluation; H1 `FAIL`; H3 `FAIL`; H2 `NOT_RUN`. This is a bounded WiC result, not completion of the Legacy Architecture Revival goal.

## Registered question and data

This study compares a classical local-context HDC encoder/readout (A), the same HDC computation with frozen MiniLM target-context vectors (B), a 32-hidden-unit MLP over A's identical HDC pair features (F), and a MiniLM pair-feature MLP diagnostic (D). The preregistration is [WIC_SENSE_CONTEXT_H1_H3_PREREGISTRATION_20261210.md](../../research/WIC_SENSE_CONTEXT_H1_H3_PREREGISTRATION_20261210.md). H1 is B−A; H3 is A−F. D is not an attention-free deployment candidate. WiC is same/different word-sense classification, not NatLog entailment.

The official package is CC BY-NC 4.0, SHA-256 `f1a2fb67d903c5b9b1180f1035d4228f7c0254e8f5f868d556235457046bd4b2`. Test member hashes: `test.data` `28befe601f5bdbc8e452e9538f6d3582a164647ad5949a9808a74908e70031f7`; `test.gold` `a69386c579762d9ddf988a61896a2e912f402410185f5e8316007093799b341f`. The committed fit gate is [freeze_gate.json](../../experiments/wic_sense_context/freeze_gate.json), commit `dc778fe`. Test scoring used code frozen at commit `dc778fe`; no test-label-based training or selection occurred.

After the registered duplicate/context-overlap filter, 1,177 test pairs remained (581 F, 596 T), from 1,400 inputs; 222 train-context and 1 dev-context overlaps were removed. Train/dev fit used 5,427/540 rows after filtering. The first failed parser attempt and the pre-test inflection-rule amendment are preserved in [attempt001](../wic_sense_context_20261210_attempt001/README.md).

## Confirmatory results

Accuracy is the mean over five seeds. Intervals are the preregistered 10,000-draw paired hierarchical bootstrap over seeds and target-word clusters.

| Arm | Test accuracy | 95% interval | Balanced accuracy | Interpretation |
|---|---:|---:|---:|---|
| A: local HDC | 55.53% | 52.86–58.14% | 55.43% | Classical reference |
| B: MiniLM→HDC | 49.36% | 46.47–52.32% | 50.00% | H1 representation intervention |
| F: local features→MLP | 50.82% | 48.38–53.09% | 50.38% | H3 neural readout control |
| D: MiniLM→MLP | 58.45% | 55.61–61.25% | 58.37% | Contextual diagnostic; attention at serving time |

- **H1: FAIL.** Mean B−A is −6.17 percentage points; paired 95% interval −10.37 to −1.87 pp. B predicts the same majority class for all five seeds (50% balanced accuracy). The chosen dense random projection + XOR representation did not preserve useful WiC sense signal in this setup.
- **H3: FAIL under the registered conjunctive gate.** A−F accuracy is +4.69 pp (95% interval +1.52 to +7.65 pp), so the noninferiority quality condition is met. A serializes to 2,500 bytes versus F's 1,280,392 bytes. But warmed single-item median end-to-end latency is 0.217 ms for A versus 0.298 ms for F, only a 1.38× F/A ratio, below the required 2×. Full-set feature-plus-readout wall time is 0.273 s for A and 0.265 s for F; measured throughput is 4,315 vs 4,436 pairs/s. Peak RSS was reported as 569,308 KiB for both, so it does not show an HDC memory advantage.
- **D diagnostic:** highest accuracy, 58.45%, but includes MiniLM at inference; serialized bundle plus head is 91,665,901 bytes. This is not a lightweight success.
- **H2: NOT_RUN.** No structural conversion or teacher-to-classical transfer was assessed.

Seedwise accuracies and the complete aggregate intervals are in [aggregate_metrics.json](aggregate_metrics.json). Independent score/bootstrap replay and row-hash verification are in [independent_replay.json](independent_replay.json), with source and measurement review in [WIC_EXECUTION_REPLAY_AUDIT_20261210.md](../../research/WIC_EXECUTION_REPLAY_AUDIT_20261210.md). Raw row-level hashes/predictions remain outside Git at `/tmp/legacy-wic-v1/study/score/raw_predictions.jsonl`; no text or row-level predictions are published.

## Runtime and limits

Run: `python experiments/wic_sense_context/run_wic_study.py --stage score --resource-lock experiments/wic_sense_context/resource_lock.json --freeze-gate experiments/wic_sense_context/freeze_gate.json`.

Environment: Python 3.12.14, PyTorch 2.6.0+cpu, Transformers 4.46.3, tokenizers 0.20.3, safetensors 0.8.0, NumPy 2.3.5; CPU-only AMD EPYC 9V74, 5 visible CPUs, 5 PyTorch threads, FP32. The MiniLM model is `all-MiniLM-L6-v2` at revision `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`, weights SHA-256 `53aa51172d142c89d9012cce15ae4d6cc0ca6895895114379cacb4fab128d9db`. Test feature extraction encoded 2,354 target contexts in 9.49 s (248 contexts/s), excluding one-time model load 0.82 s.

Resource limitations and registered-metric gaps: wall-clock/clock-frequency conditions were not captured. The A/F throughput field times the full test matrix at once rather than a strict 32-pair batch; the separately reported single-row latency is the preregistered H3 speed gate. Cold process-start latency and confusion matrices were not emitted. RSS is identical and large relative to model size, so its ceiling is not informative for this comparison. Timing used seed 17 only, not all five seeds. These gaps do not alter the registered H3 speed failure, but they limit efficiency claims. No power measurement was available.

## Conclusion and next work

On this benchmark and CPU, the tested modern MiniLM representation did not improve HDC; the local HDC prototype readout retained a small serialized footprint and higher accuracy than the weak MLP control, but did not achieve the required 2× end-to-end speed advantage. The study does not establish a general HDC limit: the representation, feature map, and MLP are task-specific, and WiC is not the project's target NatLog reasoning workload. It also cannot explain historical FAUSTUS failures.

Independent row/hash/accuracy/bootstrap replay and post-hoc aggregate confusion/discordance analysis are complete and archived. Next: finish the data-free integration and resource audit for the NatLog A/B/C providers, then make an explicit gate decision before any WHiC/FraCaS payload access. Keep H2 `NOT_RUN`; keep the overall research objective ACTIVE / NOT COMPLETE.
