# Classical mechanism comparison audit (2026-12-08)

Status: **RESULT-ARCHIVE REVIEW ONLY.** No archived inputs were rerun or opened; no new measurement or hypothesis test is reported. The purpose is to distinguish evidence about implementations from evidence about historical architectures.

## Marker passing vs. equivalent search: R21b/R21c

R21b compared the Figure-8 combined-DFA marker executor with a separately coded Table-2 regex-position BFS over 60 generated graphs. Its registered equally weighted full-route statistic gave marker a small aggregate advantage: Q/M = 1.0306 (95% CI 1.0238–1.0376). By graph degree, marker was faster at degree 2 (Q/M 1.223), while BFS was faster at degrees 8 and 32 (0.973 and 0.896). A post-hoc compute-time-weighted summary favored BFS (Q/M 0.8889). Thus the aggregate winner changes with workload weighting. This was output-equivalence and timing evidence, not H1/H2/H3: there was no semantic inference acceptance, modern neural baseline, language extraction, or twofold target.

Static review found an implementation asymmetry: R21b marker copied path tuples that its measured output discarded, while BFS did not retain paths. R21c preregistered a fresh path-free marker M0 and compared it to path-free BFS Q0, retaining old path-carrying Mpath only as a secondary diagnostic. Independent verifier parity passed 60/60. The registered Q0/M0 full-route ratio was 1.1383 (95% CI 1.1278–1.1477), so M0 was about 12% faster in this particular Python workload. The secondary Mpath/M0 ratio was 1.1022 (1.0938–1.1106). Post-hoc degree-32 Q0/Mpath was 0.911, consistent with the old dense-stratum direction; path-free Q0/M0 at degree 32 was 1.102. This indicates retained provenance work contributed to R21b's crossover, but cannot attribute all timing differences or prove an abstract Marker Passing advantage. R21c omitted RSS and energy and had no neural baseline.

Norvig (1989), §12, printed pp. 617–618, explicitly says marker passing was not crucial if BFS found the same inference types. The present finite tests align with that caution: the combined DFA has a modest measured edge over one BFS implementation under one synthetic workload, not a universal architectural win. The partial implementation remains unlike a full KODIAK semantic agenda.

## Weighted finite automata: R27

The R27 slot-annotated structure study is an oracle-conditioned AST-skeleton prediction task: gold entity linking and typed spans are supplied. Its weighted linear n-gram readout missed noninferiority to a converged MLP by a mean 1.56 pp (95% CI −3.03 to −0.10), was about 160–178× slower end-to-end at batch one, and stored 3.44× more inference parameters. The measured path included input feature construction/scoring and output-label decoding, but not raw language parsing, entity linking or graph execution. Offline fit costs were separately reported. This is `FAIL` for that WFA-compatible linear realization/task, not an inherent limit of WFA or formal languages; the implementation is a dense 400-class linear classifier rather than a compiled weighted automaton.

## What this says about the research program

1. **Mechanism choice alone is not enough.** Equivalent or near-equivalent executors can trade off with path shape, degree, output representation and bookkeeping. A 1.14× local runtime edge does not satisfy the project's 2× threshold.
2. **Representation construction is still the missing bridge.** R21 inputs are already typed graphs; R27 inputs include oracle slots; R67/R70 begin from structured rule graphs. None tests reliable language-to-knowledge construction as a timed and audited online stage.
3. **A useful next test is not another generic marker/BFS/WFA comparison.** It must freeze a semantically meaningful, independently judged input-to-structure task; vary representation/transfer routes while fixing execution for H1/H2; compare classical with an adequate light neural executor for H3; and charge parsing, structure generation/normalization, search, decoding and updates over declared query-volume and update-rate strata.
4. **Historical failure remains unproven.** Source audit of Norvig documents representation/knowledge and integration concerns alongside deterministic selection, incomplete global coherence, and bounded inference. Modern task wins cannot identify which issue caused the historical system's performance.

## H/T/D/C/U summary

- **H:** The apparent mechanism winner depends on the full request workload and implementation details; representation-boundary accounting, rather than executor-only timing, is needed to determine whether a revival meets the project's objective.
- **T:** Read the committed R21b/R21c/R27 protocols and archived reports; inspect no new data; compare their input/output and cost boundaries against the project success criteria.
- **D:** No new pass/fail decision. Descriptive conclusions above are restricted to each preregistered archive; overall target remains unachieved.
- **C:** These studies use distinct synthetic/oracle-conditioned tasks, different output contracts and implementations. Their ratios cannot be pooled or ranked as a single benchmark.
- **U:** Source and archive review only; no new runs, seeds, or independently gathered semantic judgments.

## Next gate

R75 remains the closest FAUSTUS semantic bridge but is pre-data until its 140 independent semantic reviews and separate trigger/tag review pass. R101 is deeper but also requires independent source review and adequate extraction. FOL-NLI remains conditional and is not yet an alternative benchmark. If none becomes available, design a project-authored CC0 task only after obtaining independent semantic review capacity; otherwise no confirmatory semantic claim can be made. The objective stays **ACTIVE / NOT COMPLETE**.

## Sources

- Norvig (1989), “Marker Passing as a Weak Method for Text Inferencing,” *Cognitive Science* 13(4):569–620, DOI [10.1207/s15516709cog1304_4](https://doi.org/10.1207/s15516709cog1304_4), §12, pp. 617–618.
- [R21b result](../results/faustus_r21b_search_comparison_20261205_r1/README.md); [R21c result](../results/faustus_r21c_provenance_symmetry_20261207_r1/README.md); [R21c preregistration](R21C_PROVENANCE_SYMMETRY_PLAN.md).
- [R27 WFA-compatible H3 result](../results/zograscope_slot_structure_h3_20261205_r1/README.md).
- [Overall evidence synthesis](PROGRAM_SYNTHESIS_20261207.md).
