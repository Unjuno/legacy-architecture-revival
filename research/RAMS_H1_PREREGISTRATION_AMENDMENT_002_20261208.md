# RAMS H1 preregistration Amendment 002 — complete context for long windows

Date: 2026-12-08. Registered after the metadata-only audit and before any model fitting or annotation access.

## Trigger

The permitted token-count audit found three records with more than 512 whitespace tokens (maximum 543). These necessarily exceed MiniLM's 512 WordPiece limit once special tokens are added. The original protocol required stopping and specifying a full-context strategy; it prohibited truncation and exclusion.

## Frozen long-input policy

- The B route now converts the five sentence lists to WordPieces while retaining each source token's word/subword alignment and sentence boundary. Insert one `[SEP]` marker between source sentences; the tokenizer adds model-level special tokens per window.
- Build deterministic contiguous windows of at most **510 content WordPieces** (two additional positions are reserved for `[CLS]` and `[SEP]`). Subsequent windows begin at the nearest source-token boundary at or before 255 WordPieces after the previous window start; this is an approximately 50% overlap. Every source token must occur in at least one window. Never truncate or drop a record.
- Run the encoder on every window. For an original source token appearing in multiple windows, average its contextual subword states across windows and then average its subwords to obtain the source-token state. Use the resulting original-token states for the already-registered trigger and candidate-span pooling/head. This fixes the representation and inference cost path for all inputs, including records that fit one window.
- Before fitting, use the pinned tokenizer on inputs only to report WordPiece/window-count aggregates. Stop before fitting if any source token cannot be aligned, any required trigger/span would have no state, or an individual source token exceeds the window content capacity. No input text or token strings may appear in logs/artifacts. Candidate coverage remains train-only before fitting; dev and test annotation rules from Amendment 001 remain unchanged.

This changes only long-input coverage and the B encoder's batching cost. The model revision, candidate set, A features, thresholds, seeds, evaluation, hypothesis and pass/fail criteria remain unchanged. The overlapping-window cost is included in complete-path inference timing and CPU budget.
