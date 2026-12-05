# R22 attempt 001 — schema failure

The pinned FewRel train JSON passed Git blob and byte-size verification before parsing. The first runner stopped immediately because it treated `h[2][0]` / `t[2][0]` as a two-element span; upstream actually stores a list of token positions, e.g. `[16]` or `[13, 14]`. No episode, model prediction, metric, or validation score was produced. This runner error is preserved; corrected code uses min/max token indices as upstream's positional loader does. Re-run only after corrected runner and verifier are committed.
