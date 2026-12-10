# WordNet 3.0 pointer and noun hierarchy audit

Date: 2026-12-10. Status: **PREREGISTERED; NO NEW WORDNET LOOKUPS EXECUTED FOR THIS AUDIT**.

## H / T / D / C / U

- **H:** A strict independent reader of the licensed WordNet 3.0 noun files can verify byte-offset/index integrity and recover only synset-level noun hypernym/instance-hypernym relations, while separating lexical pointers and retaining multi-sense ambiguity.
- **T:** Before execution, freeze a fresh eight-pair lexical check (`sparrow/bird`, `salmon/fish`, `dolphin/mammal`, `robin/bird`, each with reverse direction) plus a unique OOV probe. Independently parse `index.noun` and `data.noun`; check byte offsets, index-to-synset membership, pointer field validity, `@`/`@i` target POS and `0000` semantic source-target, target existence, and acyclicity of the resulting graph. No examples, corpus rows, model, or new downloads.
- **D:** PASS only if structural invariants all hold and each pair returns exactly the registered category set: forward lexical entailment for each specific-to-class direction, reverse entailment for its control, and no additional opposing/equivalence category. OOV must be distinguished from a present pair with no direct path. Any discrepancy is preserved as FAIL; no probe changes after inspection.
- **C:** The expected lexical categories come from ordinary taxonomic knowledge and WordNet's documented hypernym semantics, but polysemy or WordNet's own modeling may contradict them. A failed pair can indicate a wrong expectation or reader defect; it does not by itself prove which.
- **U:** This audits selected noun cases and file integrity, not complete WordNet semantic adequacy, sense disambiguation, adjective/verb coverage, contextual lexical entailment, NatLog answer mapping, benchmark performance, H1/H2/H3, efficiency, or historical failure causes.

## Frozen expected cases

| Left | Right | Expected categories | Control rationale |
|---|---|---|---|
| `sparrow` | `bird` | `{LEFT_ENTAILS_RIGHT}` | Specific-to-class |
| `bird` | `sparrow` | `{RIGHT_ENTAILS_LEFT}` | Direction reversal |
| `salmon` | `fish` | `{LEFT_ENTAILS_RIGHT}` | Specific-to-class |
| `fish` | `salmon` | `{RIGHT_ENTAILS_LEFT}` | Direction reversal |
| `dolphin` | `mammal` | `{LEFT_ENTAILS_RIGHT}` | Specific-to-class |
| `mammal` | `dolphin` | `{RIGHT_ENTAILS_LEFT}` | Direction reversal |
| `robin` | `bird` | `{LEFT_ENTAILS_RIGHT}` | Specific-to-class |
| `bird` | `robin` | `{RIGHT_ENTAILS_LEFT}` | Direction reversal |
| `legacy_unseen_wn_audit_probe_2026` | `fish` | `{OOV}` | Unique unseen lemma control |

Pairs are evaluated over all noun senses, traversing transitive `@`/`@i` synset links. This is a registered resource-semantics check, not a claim that an all-senses relation is contextually valid. The OOV state is emitted only when the normalized left lemma has no noun index entry.

## Source basis

Princeton WordNet, **WordNet 3.0 Reference Manual**, `wndb(5WN)`, headings “Index File Format”, “Data File Format”, “Sense Numbers”. The manual defines index offsets as byte offsets into the corresponding data file; noun synsets as offset-addressed records; `data` pointer records as symbol, target offset, POS, and a four-hex-digit source/target field; and `0000` as a semantic pointer while nonzero source/target indices mark lexical relations. It also states that pointer hierarchy traversals move by synset offsets. Official page: <https://wordnet.princeton.edu/documentation/wndb5wn> (also `https://wordnet.princeton.edu/node/27`).

Princeton WordNet, “What is WordNet?”, section “Relations” describes hypernymy as super-subordinate/ISA and states it is transitive: <https://wordnet.princeton.edu/>. Its examples support the direction `sparrow -> bird` and reverse control as a formal hypernym-path expectation, not a natural-language sentence accuracy claim.

## Execution boundary

Use only the already hash-verified WordNet 3.0 archive extracted under `/tmp/legacy-wn30`. Archive bytes and DB files remain outside Git. Save exact source, raw outputs, environment and hashes. If parser invariants expose an error, preserve the failure and prospectively amend before repair/re-run. Overall objective remains **ACTIVE / NOT COMPLETE**.
