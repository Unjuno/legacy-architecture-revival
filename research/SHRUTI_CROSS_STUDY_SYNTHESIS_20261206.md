# SHRUTI cross-study synthesis and continuation decision

Review date: 2026-12-06. This is a secondary synthesis of archived source audits and experiments. It generates no new measurements, reopens no evaluation data, and changes no individual preregistered decision.

## Executive assessment

SHRUTI should not be described as a historically unsuccessful architecture. The primary source record documents a positive software-system demonstration on specialized CM-2/CM-5 hardware. The modern repository's project-defined, commodity-CPU unary-Horn and join operationalizations mostly fail their narrow efficiency comparisons. Those failures are useful evidence about the tested implementations; they neither reproduce nor refute the original architecture's hardware-specific claims.

The most consequential source limitation is explicit in Shastri (1993, IJCAI §3.1, p. 204): the claimed knowledge-base-size-independent inference time applies to reflexive yes/no queries with balanced rules and a threaded proof, bounded predicate arity `V`, and a bounded query entity set `|I|`; the stated bound is proportional to `V·|I|^V·d`, where `d` is shallowest proof depth. Space is linear in LTKB size plus a polynomial in `|I|`. The same section says unbalanced or unthreaded derivations cannot generally retain both this time independence and linear LTKB space. This is a source-stated complexity boundary, not a feature-extraction gap that modern representation learning can remove while keeping the same guarantee.

## Primary-source basis

The prior source audit checked the following papers and exact sections; citations, links, retrieval provenance and source-specific caveats are recorded in [`R3_SHRUTI_PRIMARY_SOURCE_AUDIT.md`](R3_SHRUTI_PRIMARY_SOURCE_AUDIT.md).

- Shastri & Ajjanagadde, *From Simple Associations to Systemic Reasoning* (UPenn MS-CIS-90-05 / LINC Lab 162; revised 1992), §§1.2, 3, 3.2, 3.4.
- Shastri & Ajjanagadde (1993), *Behavioral and Brain Sciences* 16(3), 417–451, DOI [10.1017/S0140525X00030910](https://doi.org/10.1017/S0140525X00030910).
- Shastri (1993), *A Computational Model of Tractable Reasoning Taking Inspiration from Cognition*, IJCAI-93, pp. 202–207; formal tractability conditions in §3.1, p. 204; [publisher PDF](https://ijcai.org/proceedings/1993/0029.pdf).
- Mani & Shastri (1992), *A Connectionist Solution to the Multiple Instantiation Problem Using Temporal Synchrony*, CogSci, pp. 974–980; [institutional PDF](https://escholarship.org/content/qt05p5532d/qt05p5532d.pdf).
- Mani & Shastri (1994), *Massively Parallel Simulation of Structured Connectionist Networks: An Interim Report*, UPenn MS-CIS-94-10 / LINC Lab 264, §§2, 4–5, Appendices A–B; [institutional record](https://repository.upenn.edu/cis_reports/492).

Mani & Shastri (1994) describe a complete system including parsing/preprocessing, KB partitioning/encoding, and CM-2/CM-5 execution. The CM-5 used random predicate/concept ownership, consequent-predicate rule placement, integer phase markers, asynchronous nonblocking active messages, and a synchronized fallback after an unspecified configured threshold. The report describes large random KBs and favorable specialized-platform timings, but its answered-query counts become very small at maximum depth (as few as one in a plotted condition), and the text warns that deep-query averages are statistically unreliable. These are source-reported system results, not modern benchmark measurements. Serial preprocessing and parallel KB loading are outside the quoted inference timing.

## Modern experiment synthesis

| Study | What was actually compared | Result | Scope |
|---|---|---|---|
| R3 query scale confirmation | phase-coded/indexed-tuple triple join on generated inputs | Correctness audit passed; phase-coded full path / tuple path 1.155 (95% CI 1.082–1.228), so the registered screen failed | Python synthetic join, not CM-5 replication; operation totals tied |
| R34 async runtime | Python owner-partitioned asynchronous event executor vs indexed sequential chaining | Sequential/async complete-path ratio 0.06942 (CI 0.06784–0.07101): async was about 14.4× slower; async/sequential sampled RSS 0.9409 (CI 0.9321–0.9510) | Project-defined unary-Horn runtime; process-tree RSS polling may miss peaks |
| R35 native runtime | C++20 owner-partitioned async executor vs indexed sequential chaining | Sequential/async ratio 0.32469 (CI 0.31089–0.33909); async/sequential RSS 3.89684 (CI 3.85677–3.94998) | Same-backend native comparison, but still unary-Horn and not source-faithful SHRUTI |
| R36 bitmap state | R35 async hash-set state vs per-worker dense activation bitmaps, with sequential comparator | Bitmap improved vs async hash (hash/bitmap speed 1.29818; bitmap/hash RSS 0.95760) but sequential/bitmap was 0.40565 (CI 0.38341–0.43632) and bitmap/sequential RSS 3.58034 (CI 3.52846–3.62572) | An implementation-state ablation, not evidence that the historical mechanism is dominated by this state representation |
| R15–R17 mechanics | Finite digital transition assertions, pulse/switch behavior | R15 19/19 assertions; R17 4/4 broad-pulse cases; independent checks pass | Source-bounded finite operationalization only; exact Appendix B node states and numeric phase transform remain unresolved; no performance/H1/H2/H3 |
| R3 KB scaling and joins | Query-directed/indexed joins against unindexed scan or set closure | Narrow operation-count/scaling gates pass in parts of the series; indexed backward route is competitive on the defined synthetic family | Baselines are not a jointly tuned symbolic/Datalog and neural comparison; no learned input, natural-language extraction or CM-5 SPMD |

The inputs, source revisions, confidence intervals, failures and reproduction commands are preserved in each linked result report and the SHRUTI experiment tree. The R34–R36 audits do not pool into one architecture estimate because their mechanisms, languages, workloads and estimands differ.

## H1, H2, H3 and historical causation

- **H1:** No SHRUTI study above demonstrates that modern learned representations improve SHRUTI's native computation on held-out language-derived knowledge. R7/R7b extraction attempts and the current FAUSTUS R75 study are separate research lines; do not infer an H1 result from synthetic rule mechanics.
- **H2:** No archived SHRUTI result demonstrates teacher-to-SHRUTI transfer with a complete attention-free serving path and retained quality. This remains open.
- **H3:** R34–R36 and the query scale study fail narrow efficiency gates for their specified operationalizations; KB-scaling results support only selected operation-count claims. None is a competent, source-faithful comparison against the full CM-5 mechanism or a comprehensive optimized lightweight symbolic baseline.
- **Historical cause:** The available primary sources do not establish that SHRUTI's historical performance deficit was caused by inadequate representations. In fact, they record a positive specialized-hardware demonstration. Representation learning cannot erase the theorem's stated unbalanced/unthreaded derivation boundary while preserving its complexity guarantee.

## Continuation decision

1. Keep SHRUTI's current commodity-CPU unary-Horn async family **parked for additional speed tuning**: R34–R36 already tested Python overhead, native implementation, and one plausible state-memory replacement, with the last two retaining large speed/RSS deficits.
2. Do not call this a rejection of SHRUTI. A materially new study would need either (a) recovered source-faithful multi-argument variable binding, multiple-instantiation banks, and routing/termination semantics on suitable parallel hardware, or (b) a narrowly preregistered mechanism designed around the source's balanced/threaded proof conditions, compared with a competent optimized symbolic baseline and reporting the preprocessing/encoding path.
3. Maintain R75 as the active representation-to-classical-executor H1 path, subject to its independent human review gate. The SHRUTI synthesis is parallel source/experiment bookkeeping and does not supersede that gate.
4. Historical evidence and modern CPU operationalizations must remain separate in future reporting. No new H1/H2/H3 or overall-goal decision is made here.

## Evidence pointers

- [Primary-source audit](R3_SHRUTI_PRIMARY_SOURCE_AUDIT.md)
- [R3 query confirmation](../results/shruti_query_confirmation_20261204_r1/README.md)
- [R34 asynchronous runtime](../results/shruti_async_runtime_20261205_r1/README.md)
- [R35 native runtime](../results/shruti_native_runtime_20261205_r1/README.md)
- [R36 bitmap state](../results/shruti_bitmap_state_20261205_r1/README.md)
- [R15 mechanics](../results/shruti_r15_mechanics_20261204_r1/README.md)
- [R17 broad-pulse screen](../results/shruti_r17_broad_pulse_20261204_r1/README.md)
- [R3 KB scaling](../results/shruti_kb_scaling_20261204_r3/README.md)
