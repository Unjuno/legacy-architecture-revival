# Controlled property-inheritance study — Amendment 004: forced full-length resource bound

Registered 2026-12-08 after scale-profile attempt 002 and **before any registered data generation, label access, fitting, or task scoring**. This amendment adds a resource-only worst-case decode probe; it does not change the task, sample counts, measured attempt 002, model-quality gates, or H1/H2/H3 hypotheses.

## Motivation and fixed token bounds

Attempt 002's five-repeat FLAN profiles returned 3, 18, and 4 generated tokens for Q=1, 4, and 16, despite maximum budgets of 8Q. Its H2 estimate is therefore based on early-terminated outputs and may understate the cost of a complete answer list. The extraction output similarly stopped after six tokens although the requested graph contains 24 triples. The output strings were discarded and must not be inspected or scored.

Using the pinned `google/flan-t5-small` tokenizer revision, exact tokenization of every fixed-form record over the full supported symbol inventory (both relations; entity/category/value IDs 00–63 as applicable) finds at most **17 tokenizer IDs** for one line `relation|subject|object\n`. A 16-entity KB has exactly 24 facts, so the complete extraction serialization bound is **408 generated tokens**. A direct Q answer token is bounded by the frozen route's 8 tokens per value; Q∈{1,4,16} therefore requires bounds 8, 32, and 128. These are format/resource bounds, not predictions of teacher capability.

## Frozen worst-case probe

- Reuse the exact pinned T5 checkpoint/tokenizer and one in-memory 16-entity train mechanics world (seed 11, world 0); do not pass annotation data.
- For Direct D, create the exact Amendment 003 prompt for Q=1, 4, and 16. Use deterministic greedy decoding and set both `max_new_tokens` and `min_new_tokens` to 8Q, forcing each call to consume its full registered output allowance even if EOS would otherwise stop generation.
- For extraction C, use the exact Amendment 003 full-story prompt. Set both `max_new_tokens` and `min_new_tokens` to 408, the tokenized complete 24-line schema bound.
- Run one warmup and ten timed forwards per condition. Record wall/process CPU arrays, observed generated token counts, input tokens, output-token SHA-256 only, peak RSS, model/tokenizer hashes and runtime. Discard decoded text immediately; do not inspect it, parse it, or score any answer/triple.
- Project D and C using the fixed Amendment 003 sample counts: 350 KB-samples across development+confirmation (five seeds × (20+50)); 350 calls per Q value and 350 extraction calls. Add these forced-full costs to attempt 002's measured H1/H3 component profile, keeping the 1.5× CPU margin. The forced-full decode is the conservative resource case; actual early EOS may use less.

## H / T / D / C / U

- **H:** The Amendment 003 schedule's T5 direct and graph-extraction generation, when forced to complete output bounds, may fit or exceed the shared CPU cap.
- **T:** Execute only the forced-length CPU workers described above; output text remains inaccessible to the report.
- **D:** The measured subtotal replaces attempt 002's early-stop D/C cost. If the revised subtotal ×1.5 exceeds 21,600 CPU seconds, report `NOT_RUN_BUDGET_EXCEEDED_LOWER_BOUND`. If it remains below the cap, the overall gate remains `UNCERTAIN` until the separately listed generator/auditor/executor/decoder/H3 inference/replay costs are measured or conservatively bounded.
- **C:** Forced full-length decode is a conservative upper workload but may not match a competent model's early-stop behavior. Tokenizer segmentation is fixed to the pinned revision; another tokenizer/checkpoint is not allowed.
- **U:** No answer quality, extraction validity, teacher adequacy, H1/H2/H3, end-to-end speed advantage, or historical-cause claim is tested.
