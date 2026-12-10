# WordNet pointer semantics audit attempt001

Status: **PASS_POINTER_AND_SELECTED_SEMANTICS_AUDIT**. The preregistered independent reader parsed 117,798 noun lemmas and 82,115 noun synsets; every index offset resolved, every data record matched its byte offset, and every indexed lemma occurred in the synset. All 84,427 noun `@`/`@i` links had `source/target=0000`; no wrong-POS links, missing targets, or cycles were found. All nine frozen new lexical probes matched their exact expected categories, including reverse controls and OOV. A repeated execution produced byte-identical JSON.

This supports the selected parser and noun hierarchy checks, not complete WordNet semantic adequacy or contextual word-sense disambiguation. The previous all-senses relation policy can still yield conflicts on other pairs. No WordNet examples, WHiC/FraCaS rows, model, sentence answers, H1/H2/H3, or comparative cost claim.

Reproduce from repository root: `python experiments/natlog_h1/audit_wordnet_pointer_semantics.py`. Archive and extracted database remain outside Git. Full source/limits are in [preregistration](../../research/NATLOG_WORDNET_POINTER_SEMANTICS_AUDIT_20261210.md) and [source notes](source_notes.md). Overall objective ACTIVE / NOT COMPLETE.
