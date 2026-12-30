# WordNet pointer and selected-semantics audit — attempt 001

Date: 2026-12-10. Status: **PASS_POINTER_AND_SELECTED_SEMANTICS_AUDIT** under the committed preregistration; no database download, benchmark payload, model, or WordNet example sentence was used.

The independent byte-level reader checked the previously hash-verified Princeton WordNet 3.0 noun database. It found 117,798 indexed noun lemmas, 82,115 noun synsets, 269,261 pointer records and 84,427 `@`/`@i` noun hypernym symbols. All 84,427 had noun targets and semantic source/target `0000`; there were **zero lexical `@/@i` pointers** in these noun files. Index and data records had zero parse/byte-offset errors, every index offset and pointer target resolved, indexed lemmas appeared in their synsets, and the graph was acyclic.

All nine preregistered lexical checks passed: sparrow/bird, salmon/fish, dolphin/mammal and robin/bird in both directions, plus the unique OOV control. This is selected resource integrity and lexical-semantic evidence only. It does not establish contextual WSD, complete WordNet semantic adequacy, sentence accuracy, H1/H2/H3, or efficiency.

Command from repository root:

```sh
python -m experiments.natlog_h1.audit_wordnet_pointer_semantics \
  > results/natlog_wordnet_pointer_semantics_20261210_attempt001/audit.json
(cd results/natlog_wordnet_pointer_semantics_20261210_attempt001 && sha256sum -c SHA256SUMS)
```

The WordNet 3.0 archive SHA-256 was previously checked as `658b1ba191f5f98c2e9bae3e25c186013158f30ef779f191d2a44e5d25046dc8`; its full license notice is preserved in the earlier lookup resource archive. The database bytes remain outside Git. Overall objective remains **ACTIVE / NOT COMPLETE**.
