# WHiC binary-label direction audit — attempt001

**Status: `ANALYSIS_ONLY; CONTRACT_SUPPORTED_BY_SOURCE_AND_CODE_INSPECTION`.** No new model, payload, fixture or benchmark run was performed. The WHiC test split remains unfetched and unopened.

WHiC's binary zero class does not distinguish exact direction-flip negatives from context/example-permutation negatives. The prior exploratory proxy found all eligible positives had exact swapped negative counterparts, but the other negatives remain an unresolved mixture. Thus a zero label cannot be treated as NatLog reverse entailment, independence (`#`) or exclusivity (`|`).

The current adapter avoids that collapse by querying both lexical directions. Forward-only positivity yields `LEFT_ENTAILS_RIGHT`; reverse-only positivity yields `RIGHT_ENTAILS_LEFT`; both-positive evidence is ambiguous; neither-positive evidence requests the same static fallback used by the common executor. If the fallback remains ambiguous/OOV/unresolved, the route abstains. This is a conservative implementation contract, not a quality result.

Existing stub mechanics covered those four evidence patterns, and adapter attempts004–005 covered static WordNet probes plus synthetic heads. Real fitted providers have not been run through complete parser/alignment/composition/answer inference over WHiC or FraCaS. WHiC's contexts are separately sampled example sentences, so the transfer to premise/hypothesis contexts is still uncertain.

Exact inspected source hashes and prior label-proxy aggregate hash are recorded in `manifest.json`. No rows, targets, or item IDs are copied into this archive. The next gate is a frozen full-path protocol with explicit claims for lexical evidence versus Natural Logic inference; the WHiC test and FraCaS payload remain closed until that freeze.
