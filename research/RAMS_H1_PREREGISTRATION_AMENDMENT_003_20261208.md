# RAMS H1 preregistration Amendment 003 — preserve tokenizer-unmatched tokens

Date: 2026-12-08. Registered before fitting, triggered by the tokenizer-only input audit. No annotation field or test label was inspected.

## Trigger

The pinned fast tokenizer returns no WordPiece state for one source token in train row 460. The preregistered window policy requires every input token to have an aligned state and forbids dropping content.

## Change

For any source token that the pinned tokenizer maps to zero pieces, substitute exactly one `[UNK]` token ID as that token's representation. Keep its source-token position, include it in window construction, and include it in candidate/trigger pooling if referenced. Record only aggregate counts by split. Do not print or archive the source token string. Tokens that produce ordinary `[UNK]` through standard tokenization remain unchanged. This is applied identically at training, development, and final-test inference.

Do not alter input rows, spans, labels, candidate generation, model parameters, or H1 decision gates. All other conditions, including full-context windows, remain unchanged.
