# R8 model-free sample profile r4

Status: **PREFLIGHT_ONLY / MODEL_NOT_RUN**. The pinned WebNLG+ v3.0 English `train` and `dev` inventory was acquired with Git protocol v2, the server's `blob:none` filter, and sparse checkout restricted to those two paths. The independent source manifest contains 176 XML files (88 per split; 17,883,537 bytes); sizes 1–5 each have 16 category files, and sizes 6–7 each have 4. No test payload was fetched or evaluated. The full file list, immutable source revision, sizes and hashes are in `source_cache/SOURCE_MANIFEST.json`.

The preregistered hash selector chose 700 train entries and 297 dev entries (the latter reflects all available entries for sizes 6 and 7). Exact entity-span filtering retained 498 train and 233 dev lexicalizations; it excluded 1,409 and 573 respectively. This yields 5,552 train candidate pairs and 2,334 dev pairs. The gold-graph diagnostic has 1,052 eligible unique shortest-path queries of at least two edges and reaches 100% exact path accuracy. It is a mechanics/representation-coverage diagnostic, not a learned-model result.

The three-seed DistilBERT screen remains NOT_RUN at this profile stage. With batch size 16 and three epochs, the full sample entails 347 optimizer batches per seed per epoch (1,041 per seed). Dynamic batch padding is registered to reduce CPU work without changing examples or the 192-token truncation limit. Continue with the separate feasibility run only after this profile archive and current runner/verifier are committed. Do not access test data.

Upstream license: CC BY-NC-SA 4.0. Attribution and source revision are in `DATA_NOTICE.md`. Selected entry identifiers and exclusions are recorded; profile output does not duplicate lexicalization text.
