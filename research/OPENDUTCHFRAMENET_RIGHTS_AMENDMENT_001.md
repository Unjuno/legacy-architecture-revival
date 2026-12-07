# Open Dutch FrameNet rights amendment 001

Date: 2026-12-07. This amendment supplements, and does not replace, the [candidate audit](OPENDUTCHFRAMENET_CANDIDATE_AUDIT_20261207.md). Status: **PARKED_PENDING_RIGHTS_RESOLUTION**. No data archive, NAF text, annotation, or dataset-derived metadata payload was accessed.

## New source finding

The official [Dutch FrameNet release page](https://dutchframenet.nl/data-releases/) says release 1.2 may be freely used under CC BY 4.0. It also gives CC BY 4.0 for release 1.1. The separate version-controlled [DFNDataReleases `LICENSE.md`](https://github.com/cltl/DFNDataReleases/blob/1db96bdfc04a428e0c436e91162072706b37d1d2/LICENSE.md) at commit `1db96bdfc04a428e0c436e91162072706b37d1d2` says the dataset may be used only for scientific or research purposes, is distributed under “Fair use,” and that copyright remains with the original content owners; it also reserves the university's right to terminate access.

These terms do not establish the same redistribution rights. The official release page's `v1.2` download label has not been resolved to an exact archive/revision or reconciled with the repository policy. A separate discrepancy also exists for release 1.1: the current release page states CC BY 4.0, while the 2022 primary paper says that release 1.1 was CC BY-SA 4.0. The differences may concern versions or artifact coverage, but the available sources do not resolve that.

## Decision and boundary

The initial candidate audit recommended proceeding to metadata/split feasibility on the basis of the release-page license statement. This amendment **supersedes that action recommendation**: do not access NAF payload or even dataset-derived cluster metadata until maintainers clarify the exact license and source-text obligations for a pinned release artifact. The candidate itself remains relevant; only its readiness status changes.

Next step: obtain a version-specific rights statement through an authorized route, then reassess whether row-level metadata access is permitted. If the release is only research/Fair use without permission to publish required artifacts, park it for this public-research program and continue with another source. Do not treat the license ambiguity as an H1/H2/H3 result.

