# DeReLab PMPM paper/code probe preregistration — 2026-12-10

## Scope

One data-free, hand-authored fixture tests the exact semantic branch difference observed between Algorithm 1 in Sadhu et al. (2026), Appendix A.3 (printed p. 30), and the pinned resolver source `path_relation_module/pmpm_algo.py` at commit `21d8e471005354859a4ff0947123a3a1d412b69e`. This is a code/specification probe only. It is not a test of Horty et al. (1990) semantics, a benchmark item, or H1/H2/H3.

## H / T / D / C / U

- **H:** For the graph below, the pinned resolver returns `False`, because a positive edge from an already defeated predecessor propagates defeat. A literal execution of Algorithm 1 returns `Unknown` at the target because it has no positive or negative parent whose state is True. This is falsifiable by exact outputs from both procedures.
- **T:** Use four nodes in the fixed order `x, b, p, y` and exactly these signed edges: `x→b +`, `b→p +`, `x→p −`, `p→y +`. Query `x` to `y`. No graph generator, data file, model, tuning, or additional graph is in scope.
- **D:** `PASS_DISCRIMINATING_FIXTURE` only if the pinned source returns `False`, the paper-Algorithm-1 transcription returns `Unknown`, and both output traces record the branch responsible. Any other result is `FAIL_FIXTURE`; inability to run the pinned source is `NOT_RUN` with the missing dependency named. Either outcome remains a source/specification result, never a semantic-validity result.
- **C:** The paper's pseudocode may omit a chain-blocking rule described in surrounding prose; propagating defeat may be intended and correct. Another possibility is that the implementation has a behavior not reflected in the paper's stated algorithm. Only an independently grounded formal oracle can distinguish these.
- **U:** The paper calls the method adapted from Horty et al. (1990), but the fixture does not formalize the original theory; no generator input constraints are applied; and no performance data are collected.

## Frozen fixture interpretation

1. `x` is initialized True. The direct positive link makes `b` True.
2. The direct negative link `x→p` makes `p` False despite the positive path through `b`.
3. The target `y` has only predecessor `p`, with a positive link.
4. The pinned implementation's final branch propagates False from `p` to `y`.
5. Algorithm 1 first filters inherited evidence to True parents; therefore neither its positive-parent nor negative-parent set for `y` is nonempty, so line 37 assigns Unknown.

## Execution and preservation

The runner loads the exact pinned upstream source file and verifies its SHA-256 against the downloaded bytes. It provides the tiny graph/topological-sort interface needed by this fixture, avoiding a package installation. The separate paper-spec interpreter implements only the stated Algorithm 1 behavior for this graph. Raw output, source URL/ref/hash, interpreter/version, and command are saved in the attempt archive. No dataset payload or external model is accessed.

## Decision rule

The preregistered divergence was reproduced. The pinned source returned `False`; the paper pseudocode interpreter returned `Skeptical/Unknown`. This passes only the discriminating fixture. Park DeReLab as a conditional method lead until the paper-to-code and formal-oracle questions are resolved. Do not repair upstream code, claim a paper error, or proceed to benchmark generation on this finding alone. No rule or threshold changes were made.
