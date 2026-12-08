# Proposed R81 amendment draft 001: tokenizer-safe line IR

Status: **DRAFT ONLY; NOT FROZEN; NO REGISTERED DATA AUTHORITY.** This proposal follows R81 attempt 001's `FAIL_ADEQUACY` and the data-free token diagnostics. It does not revise or rehabilitate attempt 001. It is intended for independent review before any successor protocol, source freeze, corpus generation, or model fit.

## Motivation and scope

The pinned FLAN-T5-small tokenizer maps `{`, `}`, and `<` to `<unk>`, making the current JSON output format deterministically unparsable after tokenization. A previous eight-string screen found two possible tokenizer-safe families. This draft specifies one finite candidate grammar in a testable form; its short-string token count is not evidence that a model can learn it. A new attempt must use fresh generated fit/development data and retain every prior failed artifact. Confirmation remains inaccessible until a separately frozen development adequacy gate passes.

The proposed H1 remains the narrow R81 question: under paired fit examples, shared model/backbone, optimizer, decoding budget and fixed ProbLog engine, does a typed intermediate representation plus deterministic compilation improve solver-validity and posterior-answer accuracy over direct ProbLog generation on the controlled synthetic task? The current screen changes only the B-route target grammar. It does not test H2, H3, natural-language generalization, full-system efficiency, or historical causation.

## Proposed target grammar

Whitespace separates tokens; aliases are single words from the exact task schema; state values are `true` or `false`; probabilities are one of `0.10, 0.20, 0.30, 0.40, 0.60, 0.70, 0.80, 0.90`.

```text
QE EVID [<alias> <state>]* ASK <query-alias> <state> END
CPT CHILD <child-alias> PARENTS NONE TRUEPROB <probability> END
CPT CHILD <child-alias> PARENTS <parent-alias> <state> [<parent-alias> <state>] TRUEPROB <probability> END
```

Semantic constraints: a query variable cannot also occur in evidence; all aliases must exist in the input schema; evidence and CPT parent aliases must be unique; a CPT child cannot be its own parent; at most two CPT parents are allowed; parent order follows the frozen network node order; and each target has exactly one terminal `END` with no trailing tokens. The serializer/parser must reject missing fields, unknown aliases, invalid values/probabilities, duplicates, overlong parent lists, malformed token counts, and extra tokens. The canonical target ordering must be fixed by the generator and verified independently. Full generated targets and schema must be used in a separate human-readable review packet before semantic labels are accepted.

## H/T/D/C/U for the proposed successor

- **H:** The specified line target can represent the existing typed IR without information loss over the registered finite structure domain and without tokenizer `<unk>`; a future new development experiment can then test whether this removes the implementation failure while leaving the underlying H1 comparison intact.
- **T:** First reproduce the data-free 824-case mechanics/tokenizer enumeration in [`results/r81_line_grammar_prototype_20261208_r1/`](../results/r81_line_grammar_prototype_20261208_r1/README.md). Before data: independent source/protocol review; freeze the grammar, all serializer/parser edge cases, generator, scorer and hashes; then generate new fit/development data only. Confirmation is still blocked on passing preregistered development gates and a second source freeze.
- **D:** Current evidence only qualifies the grammar for review. A successor run is unauthorized until independent reviewers accept the syntax/semantic contract and all clean-freeze checks pass. Preserve the existing 95% B solver-validity development gate, accuracy thresholds, paired-seed method, and H1 boundary unless a documented amendment changes them before successor data generation. Never inspect or regenerate confirmation data after a failed screen.
- **C:** The grammar can be easier to emit because it is short and highly constrained; teacher failure could persist due to model capacity, semantic mapping, identifier novelty, or the synthetic language. Fixing syntax does not prove causal attribution or accuracy.
- **U:** No data/model access, fit, prediction, semantic review, efficiency measurement, confidence interval, H1 result, H2/H3 evidence, or architectural conclusion was produced here. The work only uses an exhaustive finite hand-specified mechanics domain and tokenizer conversion.

## Independent review and re-open conditions

The source review target and reviewer response schema are documented in [packet 001](R81_LINE_IR_REVIEW_PACKET_001.md). Reviewers must inspect the exact source commit, target grammar and generator; enumerate acceptance/rejection behavior; check edge cases including no/one/two parents and no/one/three evidence facts; verify that canonical ordering is generated rather than inferred from labels; audit train/development novelty strata and oracle construction; and independently reproduce the finite mechanics/tokenizer report. Reviewers must also inspect representative rendered language and targets for semantic agreement. Record reviewer identity, role, conflicts, exact commit, and itemized findings in an additive attestation. No data generation occurs until all issues are resolved and a clean successor freeze binds the approved source and protocol. If revised, issue a new draft version and preserve this one.
