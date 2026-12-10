# RAMS MiniLM tokenizer/window preflight — 2026-12-08

Status: **PASS full-input token/window alignment; tokenizer audit only, no labels opened.** Train, dev and test sentence tokens were passed through the pinned fast tokenizer only to count WordPieces and construct the preregistered windows. Annotation subtrees were skipped; test gold labels remain unopened.

## H / T / D / C / U

- **H:** The fixed MiniLM tokenizer can represent every source token across the complete five-sentence context using the registered 510-WordPiece windows and overlap, without truncation or row loss.
- **T:** Tokenize each sentence's source-token list at the exact model revision, map each output piece back to a source token, add a separator group between sentences, form deterministic contiguous 510-piece windows with 255-piece overlap at token boundaries, and prove every source token occurs in a window. Map zero-piece source tokens to one registered `[UNK]` ID.
- **D:** Pass if all rows in all splits have complete source-token/window coverage, no source token exceeds the 510-piece content capacity, and all model windows fit 512 tokens including two special tokens. Record only aggregate counts.
- **C:** Full token coverage does not guarantee that the model learns long-distance relation semantics across windows. The learned representation for a token in overlap windows is averaged; this changes context compared with a single-window encoder. H1 remains only a task-specific representation comparison.
- **U:** No annotation labels or splits were accessed by this audit. The role/trigger target alignment is checked on train only by the registered candidate gate; final test target alignment remains for the single test phase. No raw token strings are recorded.

## Results

| Split | Rows | Total WordPieces | Encoder windows | Rows exceeding one 510-piece window | Source tokens mapped to `[UNK]` |
|---|---:|---:|---:|---:|---:|
| Train | 7,329 | 1,112,308 | 7,342 | 13 | 6 |
| Dev | 924 | 136,116 | 924 | 0 | 0 |
| Test | 871 | 131,184 | 872 | 1 | 23 |
| Total | 9,124 | 1,379,608 | 9,138 | 14 | 29 |

Maximum context is 730 WordPieces, requiring two windows. The largest subword sequence for a single original token is 87, well below capacity. All source tokens are covered. Test input tokens were tokenized solely for aggregate input-length/coverage metadata; no test annotations were inspected.

## Reproduction

- Model: `sentence-transformers/all-MiniLM-L6-v2`, revision `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`; fast tokenizer, `transformers 4.46.3`.
- Data: official RAMS 1.0c archive, SHA-256 `cbcbec6759d520afe565d065c8086925120a42609bd0ad8ed7f49f0ccd68b54`.
- Script: [`scripts/audit_rams_wordpiece_windows.py`](../../scripts/audit_rams_wordpiece_windows.py), SHA-256 `4c42b9a251e2d7e6e0e5ba60fec6e3133850a218781f33f3a3340550ccf438eb`.
- Command: `python scripts/audit_rams_wordpiece_windows.py /path/to/RAMS_1.0c.tar.gz`.
- Synthetic coverage self-test: `python scripts/audit_rams_wordpiece_windows.py --self-test` → PASS.
- Test annotation bytes were skipped by the metadata scanner; source tokens were not printed or stored.
