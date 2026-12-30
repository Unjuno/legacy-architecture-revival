# R75 runtime padding sensitivity audit — r2

Status: **DATA-FREE IMPLEMENTATION SENSITIVITY CHECK; NO H1 RESULT**. One neutral sentence (13 active tokens) was encoded with the pinned tokenizer in its artifact-default static padding mode (sequence length 128) and with `no_padding()` (sequence length 13), then passed through the exact pinned quantized ONNX model on CPU. Active token IDs were identical. Pooled-output cosine similarity was 0.99311197, with max absolute difference 0.08533. Manually right-padding the dynamic tokenization tensors to length 128 exactly reproduced the static-route pooled output.

This single sentence cannot establish a task-accuracy or general embedding-quality difference. It shows that sequence-shape changes affect this quantized encoder's output, so the primary B route now freezes the artifact-default 128-token padding in [Amendment 004](../../research/R75_PREREGISTRATION_AMENDMENT_004.md). No H1 threshold or sample count changed. The full 128-token path must be counted; no efficiency claim follows.

The audit also checks the dedicated R75 package lock, model/tokenizer hashes, CPU provider, and finite output. It loads no R75 candidate text, generates no examples, trains no model and benchmarks no comparative runtime.

Reproduce in the locked environment with local pinned model assets:

```bash
/tmp/r75env/bin/python scripts/audit_faustus_r75_runtime_readiness.py /tmp/r64_minilm_model
```
