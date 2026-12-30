# QUITE public repository history audit — attempt 001

**Status:** `NO_PUBLIC_CONSTRUCTION_ARTIFACT_FOUND_IN_INSPECTED_BRANCHES_OR_COMMIT_TREES`. Metadata/source-tree audit only.

## Question and method

Does the official QUITE repository history expose a source-network-to-subnetwork map, BN subsetting/CPD construction code, or answer-generation script omitted from the currently pinned tree?

The reproduction script queried GitHub's public REST API for branches, all commits, pull requests, recursive trees, and three relevant source files (`data/quite.py`, `src/utils/preprocess_dataset.py`, and `src/utils/quite_dataset_loaders.py`) at every commit where they existed. It fetched code files only; no corpus row, BN asset, model checkpoint, or held-out payload was accessed in this history audit.

## Result

- One public branch (`main`), currently at pinned commit `2d5197b867452da937ab9cd44091ec962da8a0b4`.
- Five commits from 2024-09-26 through 2025-02-21; zero pull requests.
- The four nonempty code-bearing commit trees each contain the same 31 code paths; the initial commit has none. No code path is named as a BN/subnetwork constructor or network marginalizer.
- In the current tree, `data/quite.py` contains `_generate_examples`, but source review shows this is the Hugging Face dataset reader: it loads the published JSON/ProbLog files and copies stored answers. `preprocess_dataset.py` formats loaded data for model training. Neither constructs source BNs or generates gold answers.

This increases confidence that the official repository does not publish the missing construction/provenance artifacts. It cannot rule out private author scripts, untracked notebooks, external files, or an author-held mapping. The BNMA record-79 ALARM candidate therefore remains strong but not authoritative. See the fit-only structural comparison and posterior replay in the adjacent R80 result folders.

## H / T / D / C / U

- **H:** Public official repo history contains no additional construction/provenance artifact for the BN subnetworks.
- **T:** Enumerate public branches/commits/PRs and inspect tracked code paths/source in every code-bearing commit.
- **D:** Pass for this bounded public-history claim if all public trees are enumerated and no builder/map is found; fail if an authoritative artifact appears. Observed status: `PASS_BOUNDED_PUBLIC_TREE_SCREEN`, not a proof that no private artifact exists.
- **C:** Construction may be in private scripts, author workspaces, or an external source repository.
- **U:** The authors' complete production environment and any unpublished documentation are not observable through this audit.

## Reproduction

From repository root:

```bash
python scripts/audit_quite_upstream_history.py --output /tmp/quite_history_audit.json
```

The archived JSON records branch/commit/tree IDs, code-path lists, file hashes and bounded keyword matches. Public GitHub history can change; this attempt is a dated snapshot.
