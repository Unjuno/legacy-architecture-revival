# R75 runtime readiness preflight — r1

Status: **DATA-FREE RUNTIME SMOKE PASS; R75 STUDY NOT READY FOR DATA**. The pinned MiniLM ONNX and tokenizer assets match their registered SHA-256 values. The isolated Python 3.12.14 environment matches the R18 locked versions of NumPy, scikit-learn, ONNX Runtime and tokenizers; the hash lock contains hashes and `pip check` passes. A one-thread ONNX Runtime CPU session loaded on an AVX2-capable, virtualized AMD EPYC host and produced finite output for one neutral sentence.

The tokenizer JSON has fixed padding length 128: the 13 active tokens in the neutral sample are submitted as a 128-token sequence. This work must be counted in the complete B serving path. The host exposes five logical CPUs under KVM; the CPU scaling governor was not readable. These conditions are a local preflight, not a frozen benchmark environment or architecture performance result.

This audit does not load R75 candidate templates, generate corpus rows, fit models, measure comparative latency/throughput, or test H1/H2/H3. Data generation remains blocked because the current v7 registry predates Amendment 003 and the current audit-spec hash, all 140 semantic reviews are pending, and no fresh candidate, generator, independent corpus verifier, runner or R75-specific environment freeze exists.

Reproduce in the already provisioned R64-compatible environment (the model files are not committed):

```bash
/tmp/r64env/bin/python scripts/audit_faustus_r75_runtime_readiness.py /tmp/r64_minilm_model
```

The JSON records exact asset hashes, lock hash, package versions, runtime provider, tokenizer padding/truncation, output shape and host details. No model weights or tokenizer assets are archived here.
