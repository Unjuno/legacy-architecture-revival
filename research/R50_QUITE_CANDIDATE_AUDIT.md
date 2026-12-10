# R50 QUITE probabilistic-reasoning candidate audit

Status: **EXPLORATORY LITERATURE REVIEW; FOLLOW-UP METADATA AUDIT ONLY. NO EXAMPLE PAYLOAD OR EVALUATION DATA USED.** QUITE is a promising candidate for Bayesian-network / probabilistic-graphical-model revival because it pairs natural-language probabilistic premises with ProbLog targets and posterior-probability answers. The initial web review already exposed a possible contradiction between the paper's source-network split claim and the repository's metadata; the source audit is therefore diagnostic, not confirmatory.

## H/T/D/C/U for metadata audit

- **H:** The release's `Metadata.csv` assigns every subnetwork derived from one original Bayesian network to a single partition, consistent with the paper's stated group split.
- **T:** Fetch only `data/quite-corpus/Metadata.csv` from pinned official commit `2d5197b867452da937ab9cd44091ec962da8a0b4`. Verify its Git blob SHA `0d568d0e7d92151994e374c2ffc55a6e6d3de55d`, compute SHA-256, and count split memberships per `network_name`. Do not fetch JSON examples, ProbLog payloads, answer/query rows, or model checkpoints.
- **D:** Descriptive split audit supports the paper only if each original `network_name` occurs in one split. Any overlap is recorded as a source/version discrepancy; do not remap or silently repair official splits. The candidate remains conditional until this discrepancy and the dataset corpus-license evidence are reconciled.
- **C:** A repository metadata inconsistency may reflect a later split revision, a naming/grouping interpretation, or an error in either the paper or release; metadata alone cannot identify which source is authoritative.
- **U:** Whether the dataset's CC BY 4.0 grant covers all repackaged Bayesian-network assets, whether the three-way metadata split postdates the paper's train/test split, and whether enough group-disjoint data remain for a valid experiment.

## Source review

Primary paper: Schrader, Lange, Razniewski, and Friedrich (2024), *QUITE: Quantifying Uncertainty in Natural Language Text in Bayesian Reasoning Scenarios*, EMNLP 2024, pp. 2634–2652, DOI [10.18653/v1/2024.emnlp-main.153](https://doi.org/10.18653/v1/2024.emnlp-main.153), [ACL Anthology](https://aclanthology.org/2024.emnlp-main.153/), arXiv [2410.10449](https://arxiv.org/abs/2410.10449). Relevant sections: §3.2 for source networks, §3.3 for natural-language/ProbLog construction, §3.4 for split/statistics, and §4.2 for the parser-plus-ProbLog execution path.

The paper describes categorical Bayesian networks and three reasoning families (causal, evidential, explaining-away). It reports 30 subnetworks from 14 source networks, 1,192 numeric and 1,192 WEP premise statements, 577 query/evidence pairs, and a 20-network/10-network train/test split in its Table 2. Gold ProbLog premise programs and numerical posterior answers make H1/H2/H3 separable: freeze the ProbLog engine while changing only premise representation for H1; transfer extraction into an attention-free runtime for H2; compare a fixed probabilistic engine with an adequate neural baseline for H3.

The authors' official [repository](https://github.com/boschresearch/quite-emnlp24) says the corpus is CC BY 4.0, while code is AGPL-3.0. The official [Hugging Face card](https://huggingface.co/datasets/timo-pierre-schrader/QUITE) also says CC BY 4.0. The README refers to `LICENSE_CORPUS`, but that file is absent from the pinned repository tree; do not reuse its AGPL dataset reader. The paper acknowledges permission from bnlearn author Marco Scutari; the [BNMA repository](https://bnma.co/bnrepo/) marks the Phytophthora model used by QUITE as CC-BY. Record this license-file inconsistency and asset provenance in the candidate decision.

## Candidate hypotheses, not yet preregistered experiments

- **H1:** With a fixed ProbLog/Bayesian inference executor and identical network/query inputs, better modern text-to-ProbLog premise representations improve posterior-answer accuracy on source-network-disjoint data.
- **H2:** An offline-trained/extracted representation can be compiled into a compact attention-free parser plus probabilistic runtime, preserving teacher-level posterior accuracy while reducing full-path latency/memory.
- **H3:** On tasks where a lightweight neural comparator first clears a frozen adequacy gate, the exact probabilistic graphical-model executor has a targeted accuracy/resource advantage.

These are design directions only. No accuracy, efficiency, or historical-causation claim follows from the literature review. The official metadata split must be reconciled before any examples are loaded or any benchmark protocol is frozen.
