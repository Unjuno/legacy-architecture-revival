# DeReLab candidate screen and PMPM paper/code fixture — attempt001

**Disposition:** `EXPLORATORY_PAPER_CODE_DIVERGENCE; CONDITIONAL_METHOD_LEAD; SEMANTIC VALIDITY UNRESOLVED`.

**Execution date:** 2026-12-26.

## Question and protocol

The source-only candidate screen and fixed four-node check are specified in [research screen](../../research/DERELAB_CANDIDATE_SCREEN_20261226.md) and [protocol](../../research/DERELAB_PMPM_SPEC_CODE_PROBE_PROTOCOL_20261226.md). The protocol was written in the worktree before calculation but first committed afterward, so this result is exploratory rather than publicly preregistered. It tests one branch difference between DeReLab Algorithm 1 and its pinned resolver; it does not test the formal correctness of PMPM or establish H1/H2/H3.

## Result

The exact pinned `pmpm_algo.py` source returned `False`. The separate literal reading of Algorithm 1 returned `Skeptical/Unknown` because the target has no predecessor whose state is True. The signed edges were `x→b +`, `b→p +`, `x→p −`, and `p→y +`. The direct negative edge makes `p` False; the pinned implementation propagates that state to `y` over the positive link. The observed result is `EXPLORATORY_PAPER_CODE_DIVERGENCE`.

The raw machine-readable output is [pmpm_fixture.json](pmpm_fixture.json). This difference may be intentional: the paper's surrounding discussion describes blocked inheritance and default-chain propagation. The fixture shows that the prose and literal Algorithm 1 branch need reconciliation; it does not establish an implementation bug or paper error.

## Reproduction

- Paper: Sadhu, Shahad & Marino (2026), arXiv:2608.30413 v1, Appendix A.3 and Algorithm 1 (printed p. 30); ACL Anthology DOI `10.18653/v1/2026.emnlp-main.1625`.
- Code: `Jayanta47/DeReLab`, commit `21d8e471005354859a4ff0947123a3a1d412b69e`.
- File: `path_relation_module/pmpm_algo.py`; GitHub blob SHA-1 `2484480355666a185e5057f9569606fa45922fb5`; downloaded source SHA-256 `43aa759695cea36d477b1e1199796c2da4c82f98ba00a2001a14ef74b2a7755c`.
- Environment: Python 3.12.14. No package was installed. A minimal in-memory graph and `topological_sort` adapter provided only the methods needed by the pinned function for this fixture; this is not a full NetworkX integration test.
- Command: `python experiments/derelab_semantics/compare_paper_and_pinned_resolver.py --source /tmp/derelab_pmpm_algo.py --output results/derelab_candidate_screen_20261226_attempt001/pmpm_fixture.json`.
- The source can be fetched from `https://raw.githubusercontent.com/Jayanta47/DeReLab/21d8e471005354859a4ff0947123a3a1d412b69e/path_relation_module/pmpm_algo.py`; the runner rejects a different SHA-256.

## Candidate findings

The paper's task is multi-turn defeasible updates over default and inheritance graphs, with fixed graph-to-text templates. The paper reports 900 canonical conversations and 18,390 question turns, plus a 1,200-example reseeding set; these are not project measurements. The resolver consumes a signed DAG, uses query trimming and topological propagation, and is not a language encoder. Running the paper's LLM evaluation path is not a lightweight inference path. No performance numbers were measured here.

The official code repo has an explicit CC BY 4.0 license. This screen read the primary paper, README, LICENSE and selected Python source only. It did not open generated conversations, data files, lexicons, knowledge-base contents, CSVs or model output. Source-specific rights/provenance of local lexical resources remain unresolved.

## H/T/D/C/U and next action

- **H:** The pinned code and literal Algorithm 1 interpretation return different labels on the fixed graph. **Observed: yes, for this fixture only; exploratory.**
- **T:** One four-node signed DAG, one query, no data or models. **Completed.**
- **D:** The planned discriminator was pinned code `False` plus paper interpreter `Unknown`. **Observed; not a public preregistered PASS.**
- **C:** The pseudocode may omit intended defeated-chain propagation; the code may also contain a behavior not fully documented in the paper.
- **U:** Formal equivalence to Horty et al. (1990), generator constraints, and natural-language route coverage remain unverified.

Next: the primary-source semantics audit remains `NOT_RUN` because no full Horty et al. paper was obtained from the checked routes. If an authorized copy becomes accessible, commit its new protocol before running a source-grounded case family. This fixture supplies no basis for dataset generation, model evaluation, or efficiency claims; the overall research program remains ACTIVE / NOT COMPLETE.
