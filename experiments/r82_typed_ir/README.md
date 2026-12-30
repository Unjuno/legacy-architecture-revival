# R82 tokenizer-compatible typed-record diagnostic

This is a synthetic H1 study only. It compares direct ProbLog target generation with a tokenizer-compatible record compiled into the same fixed ProbLog executor. It does not establish natural-language capability, efficiency superiority, H2, H3, or a historical failure cause. See the frozen protocol in `research/R82_TOKENIZER_COMPATIBLE_TYPED_IR_PLAN.md`.

## Reproduction

Run from a clean registered commit with the pinned environment in `requirements-lock.txt` and the exact local FLAN-T5-small snapshot named in the protocol.

1. Run `tokenizer_preflight.py` and the mechanics fixture and archive their outputs.
2. Build only fit/development data: `python experiments/r82_typed_ir/build_development.py --stage development --registered-commit "$COMMIT" --output "$DATA_DIR"`.
3. Audit it before fitting: `python experiments/r82_typed_ir/audit_data.py --data-dir "$DATA_DIR" --tokenizer-dir "$MODEL_DIR" --output "$DATA_DIR/data_audit_report.json"`. This writes the same passing report to `data_audit.json`; the runner refuses to run without it.
4. For each method `A_direct` and `B_typed_ir` and seed `17`, `23`, `41`, run `run_route.py` with that method/seed, the registered commit, data directory, local model directory, and a unique output directory. Interrupted runs may resume only from their intact atomic checkpoint using `--resume`.
5. Independently replay each run with `verify_route.py --data-dir ... --run-dir ... --output ...`; apply `finalize_development.py` only when all six replay reports exist.

The builder never creates confirmation data. Do not create or score confirmation unless the frozen development gate passes and a separate confirmation protocol/code freeze is committed. Preserve partial and failed outputs in unique immutable result directories. Each executable checks commit/data hashes and the auditor independently checks the tokenizer round trip and gold oracle.
