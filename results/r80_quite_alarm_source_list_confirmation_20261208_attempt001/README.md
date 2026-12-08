# QUITE ALARM source-list confirmation — attempt 001

**Status:** `PASS_PAPER_LEVEL_SOURCE_LIST_CONFIRMATION`; exact `alarm0` file mapping remains `UNCERTAIN`.

## Research question

Does QUITE's primary paper identify bnlearn and BNMA as actual BN sources, and does that strengthen the fit-only BNMA ALARM candidate without resolving the subnetwork mapping?

## Source record

1. **Primary paper:** Schrader, Lange, Razniewski, and Friedrich (2024), [QUITE: Quantifying Uncertainty in Natural Language Text in Bayesian Reasoning Scenarios](https://doi.org/10.18653/v1/2024.emnlp-main.153), EMNLP 2024, §3.2, p. 2637. It says its first BN source is the bnlearn library and its second is the BNMA BN repository. Appendix E, p. 2649, presents the subnetwork example and printed marginalization expression; it does not enumerate an ALARM subnetwork-to-file mapping.
2. **Official dataset card:** [timo-pierre-schrader/QUITE](https://huggingface.co/datasets/timo-pierre-schrader/QUITE), “Source Data” section. It says original networks can be obtained from bnlearn and BNMA, and thanks bnlearn author Marco Scutari for permission to use bnlearn networks. It does not state which of those two sources supplied `alarm0`, nor provide an asset hash or node-boundary manifest.
3. **bnlearn repository:** [ALARM entry](https://www.bnlearn.com/bnrepository/discrete-medium.html#alarm) lists 37 nodes, 46 arcs, and 509 parameters, attributes the network to Beinlich et al. (1989), and the repository page links CC BY-SA 3.0 terms. The ALARM BIF and the explicitly CC-BY-SA BNMA record-79 DNE were already compared in [cross-check attempt 001](../r80_bnma_bnlearn_alarm_crosscheck_20261208_attempt001/README.md): 37/37 node structures and 752/752 probability cells match exactly.

## Interpretation and boundary

This paper-level evidence confirms that both repositories are within QUITE's declared source pool. Since the examined bnlearn and BNMA ALARM assets are identical across the full network, the four `alarm0` fit-cell discrepancies cannot be explained by choosing between these two particular copies alone, assuming no post-download modification. QUITE may have altered, transformed, manually corrected, or separately derived its seven-node fit network; that provenance is undocumented in the public materials reviewed. The source candidates are now well grounded, but their exact assignment to `alarm0` remains unproven.

This does not identify the cause of the QE2 fit-gold mismatch, establish that the gold is erroneous, or show that Appendix E's formula was applied to ALARM. The selected seven nodes are parent-closed, so this candidate comparison does not require marginalization at the boundary. The official Hugging Face page fetch also returned embedded dataset-viewer examples labelled `train`; they were incidental to reading its source-data statement and were not used for inference, scoring, or mapping. The returned excerpt showed training rows only; no validation/test content was retrieved. No new network asset or model output was accessed. No H1/H2/H3 or architecture-efficiency claim is made.

## H / T / D / C / U

- **H:** The QUITE paper's declared source list includes bnlearn and BNMA; candidate ALARM copies from those repositories are the same full-network asset under this comparison.
- **T:** Verify the primary-paper source statement and official dataset-card source statement, then relate them to the previously hash-bound network comparison.
- **D:** Pass for source-list confirmation if both official statements identify both repositories. Exact `alarm0` mapping would require a separate file-level map or author artifact and is not passed here.
- **C:** The paper may have applied post-download edits, selected a different revision, or generated the subnetwork via unpublished code.
- **U:** The asset-to-subnetwork map, any post-download edits, and the cause of the existing fit/gold discrepancy remain unknown.

## Next step

Do not repeat public repository scans that already returned no map. Continue with independent source-grounded work while the exact mapping remains unresolved; if direct author confirmation becomes necessary, obtain authorization before contacting anyone.
