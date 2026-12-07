# ChainNet candidate containment, r1

Date: 2026-12-07. Status: **QUARANTINED; NO EXPERIMENT.**

The primary paper and repository metadata suggested ChainNet has human-annotated word-sense graphs relevant to semantic-chain inference. The repository has no recognized license in GitHub metadata and no root `LICENSE`; the paper says “freely available” but gives no explicit data license. It is not an end-to-end contextual View Application target.

During a metadata request, GitHub's `/commits/main` endpoint returned a large diff containing a partial patch for `data/working_files/chainnet_working.json`. This was unintended payload access. No repository clone, file download, or local data file was created. No exposed rows were copied or used. Because data content was viewed and terms are unresolved, this candidate is quarantined from future experiments; do not inspect or use its payload.

The primary-paper metrics in [the research memo](../../research/R94_CHAINNET_CANDIDATE_CONTAINMENT.md) are reported literature results only, not reproduced project results. H1/H2/H3: `NOT_RUN`. Overall objective remains ACTIVE.
