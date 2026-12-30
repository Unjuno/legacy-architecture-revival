# R2 WikiText-2 train-only representation feasibility study

Status: **CANCELLED BEFORE DATA ACCESS — INVALID CROSS-ALPHABET OUTCOME** (2026-12-04). No runner was implemented and no dataset payload was opened for this proposed study. The plan is retained as an invalid design record; it produced no result and must not be cited as evidence.

## Motivation and prior evidence

The completed two-state byte-WFA screens on WikiText-2 and PG-19 each missed the matched byte 5-gram baseline by more than 2 bits/byte, despite higher throughput and much smaller serialized tables. The systems consume raw bytes and have only two hidden states. A plausible representation hypothesis is that a compact lexical-state feature can preserve recent word/boundary identity without increasing the hidden state count. That idea is not yet shown to help, and may simply move complexity into the alphabet/state table. The exploratory pass below measures only train-sequence prediction and representation/resource tradeoffs.

Primary WFA source: Balle, Carreras, Luque & Quattoni (2014), “Spectral learning of weighted automata,” DOI [10.1007/s10994-013-5416-x](https://doi.org/10.1007/s10994-013-5416-x). Token representation source: Sennrich, Haddow & Birch (2016), “Neural Machine Translation of Rare Words with Subword Units,” ACL, [arXiv:1508.07909](https://arxiv.org/abs/1508.07909). WikiText-2 source and rights are recorded in [R2 literature/data audit](R2_WFA_LITERATURE_AUDIT.md).

## H/T/D/C/U

- **H1 (proposed):** A train-derived subword representation improves byte-sequence quality under a fixed execution mechanism. This proposed design did not provide a valid common outcome measure.
- **T (proposed, not executed):** Fit byte and subword WFAs on train-only WikiText-2 and compare token NLL after byte-length weighting. This does not yield normalized probability of the same byte event space: a tokenizer defines a restricted code language, and token log-probability cannot simply be reassigned across the bytes it covers. Unknown-input and EOS mass are also undefined.
- **D:** No decision rule can be applied because the estimand is invalid. This record is `CANCELLED_BEFORE_DATA_ACCESS`, not PASS/FAIL/UNCERTAIN for a scientific hypothesis.
- **C:** The known train corpus directly determines the merge vocabulary, which may overfit and may leak corpus-specific spelling frequency. BPE changes the transition alphabet and input encoding; it does not hold the complete input representation fixed. Train cross-entropy is optimistic and cannot predict held-out gain. The original two-state hyperparameters were selected on the now-closed validation/test in a prior study; reuse of those values is transparent but introduces prior-selection dependence.
- **U:** One corpus and train data only, no validation/test outcome, no neural teacher, no H2/H3, no domain-shift/OOD, and no historical-cause evidence. Fit convergence/nonconvexity across three initializations is limited. The tokenizer itself is an offline learned component and full online encoding time/storage must be counted. This experiment cannot establish the project’s 1 pp quality and 2× speed goals.

## Leakage and execution constraints

1. No data access or execution occurred under this invalid plan.
2. Keep the WikiText-2 and PG-19 test sets closed.
3. A replacement plan must define a normalized distribution over the same raw-byte outcomes, including byte lengths absent from the learned vocabulary, tokenizer failures, article boundaries, and EOS.
4. Any later validation/test study requires a fresh preregistration and a distinct confirmatory corpus; do not tune against the closed WikiText-2 test.

## Reproduction

No runner, run archive, or experiment was created. The proposed model would assign probabilities only over token sequences in its tokenizer language, while the byte WFA assigns probabilities over byte sequences. These are different sample spaces. Multiplying token probability by inverse token byte length or assigning token loss across covered bytes does not produce a normalized probability over all byte sequences and cannot support an H1 comparison. A valid replacement could compare exact generation probability over byte strings via a prefix tree / weighted transducer including all tokenizations, or change both systems to a common supervised task and common answer space. No such replacement is registered yet.
