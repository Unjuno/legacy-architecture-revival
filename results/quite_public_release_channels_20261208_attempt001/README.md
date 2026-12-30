# QUITE public release-channel provenance screen — attempt 001

**Status:** `PASS_BOUNDED_PUBLIC_METADATA_SCREEN`; no additional provenance artifact was found in the queried public GitHub channels.

## H / T / D / C / U

- **H:** Public release attachments, tags, issue/PR discussions, or CI run metadata provide a source-to-subnetwork map or BN dataset-generation artifact not present in tracked code history.
- **T:** Query the official repository's public GitHub REST API endpoints for releases, tags, issues, pull requests, and Actions workflow runs, recording counts and identifying metadata.
- **D:** Pass this bounded screen if all collections are completely enumerated and empty; fail if any potentially relevant artifact appears. The observed counts are 0 for all five collections.
- **C:** Provenance may live in external or private repositories, deleted content, author workspaces, non-GitHub archives, or unpublished files.
- **U:** This dated API snapshot cannot establish absence beyond the queried public collections. Release assets and discussion bodies were not fetched because there were no release, issue, or PR records.

## Result

The official repository `boschresearch/quite-emnlp24` returned zero releases, tags, issues (including PRs), pull requests, and workflow runs. This adds no authoritative mapping for BNMA Alarm #79 to QUITE `alarm0`, and does not resolve the QE2 gold discrepancy. No dataset payload, BN asset, model, or held-out data was accessed. This is provenance research only: no H1/H2/H3, efficiency, or historical-cause claim.

## Reproduction

```bash
python scripts/audit_quite_public_release_channels.py \
  --output /tmp/quite_release_channels.json
```

The detailed dated API response summary is in `release_channels.json`. The raw contents of repository discussions/releases were not accessed because every queried collection was empty. Network access and the public GitHub API are required.
