# R75 runtime readiness preflight — r1

Status: **DATA-FREE RUNTIME SMOKE PASS; R75 STUDY NOT READY FOR DATA**. A dedicated Python 3.12 lock was resolved with uv as 25 packages and installed into a fresh isolated environment using `--require-hashes`. All locked package versions match, `uv pip check` passes, and the pinned MiniLM ONNX/tokenizer assets match their registered hashes. A one-thread ONNX Runtime CPU session loaded on an AVX2-capable, virtualized AMD EPYC host and produced finite output for one neutral sentence.

The tokenizer JSON has fixed padding length 128: the 13 active tokens in the neutral sample are submitted as a 128-token sequence. This work must be counted in the complete B serving path. The host exposes five logical CPUs under KVM; the CPU scaling governor was not readable. These conditions are a local preflight, not a frozen benchmark environment or architecture performance result.

This audit does not load R75 candidate templates, generate corpus rows, fit models, measure comparative latency/throughput, or test H1/H2/H3. Data generation remains blocked because the current v7 registry predates Amendment 003 and the current audit-spec hash, all 140 semantic reviews are pending, and no fresh candidate, corpus generator, independent corpus verifier, training runner, or study-specific environment freeze exists.

Reproduce in a fresh environment (model assets remain external and are not committed):

```bash
R75_ENV_DIR=/tmp/r75-env
uv venv "$R75_ENV_DIR" --python 3.12
uv pip install --python "$R75_ENV_DIR/bin/python" --require-hashes -r experiments/faustus_r75/requirements-lock.txt
uv pip check --python "$R75_ENV_DIR/bin/python"
"$R75_ENV_DIR/bin/python" scripts/audit_faustus_r75_runtime_readiness.py /path/to/pinned-model-dir
```

The JSON records exact asset hashes, dedicated lock hash, package versions, runtime provider, tokenizer padding/truncation, output shape and host details. No model weights or tokenizer assets are archived here.
