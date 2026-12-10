# R96 certified proof-structure candidate audit

Reviewed 2026-12-07. Status: **PARKED AS A STANDALONE ARCHITECTURE TASK; RETAINED AS A METHOD LEAD; NO GENERATOR OR DATA PAYLOAD USED; H1/H2/H3 NOT_RUN.** Overall objective remains active. This paper/repository screen is not a reproduced result.

## H / T / D / C / U

- **H (candidate only):** A source-grounded classical rule/path executor may have a conditional end-to-end advantage over an adequate lightweight neural model on a bounded, multi-step, branch-rich proof workload when every declared proof step is certified as necessary. This would be an H3 structured-input hypothesis only; it says nothing about text-to-structure H1, attention-free knowledge transfer H2, or historical failure causes.
- **T:** First perform a data-free crosswalk from one bounded calculus (initially propositional definite Horn with modus ponens) to the project's marker/forward rule engine. Independently encode a tiny set of edge cases and truth-table/oracle checks without importing generated examples. Then assess whether the rule/path workload is meaningfully different from R63 reachability and whether a simple MLP/R-GCN can meet a frozen development adequacy floor. Do not generate a corpus or train a model until this design gate is reviewed and registered.
- **D:** Advance only if (a) semantics and proof labels can be independently checked, (b) no shortcut or trivial lexical label rule determines outcomes, (c) the task tests a distinct computational structure beyond plain reachability, (d) source-group independence is replaced by deterministic held-out theory/topology seeds, (e) a lightweight neural comparator has a credible path to adequacy, and (f) all online graph construction/inference/readout costs can be charged on matched CPU backends. Otherwise park before data.
- **C:** H3 may reproduce a narrow graph algorithm advantage rather than reveal a useful revived architecture; the source calculus can make mandatory proof depth expensive to analyze but easy to answer; a small model may be inadequate or may exploit proof-length/label correlations; implementation and backend choices can dominate; generated formal problems do not test language understanding.
- **U:** No project code, generator, data, model, benchmark, or timing was run. The paper does not establish that a marker-passing architecture is appropriate for its rule sets. The Apache-2.0 repository license is clear for code; licensing/redistribution terms for generated natural-language output are not explicitly established here. The independently designed project artifact must therefore avoid copying the paper/repository's example strings and should use project-authored examples/terms unless rights are separately reviewed.

## Primary source and reported findings

Juran, Baptiste, Dimitri Kachler, and Damien Sileo. 2026. “Certify What You Plant: Shortcut-Free Proof Depth in Logical Reasoning Data.” arXiv:2611.33303v1, submitted 2026-11-24. [arXiv](https://arxiv.org/abs/2611.33303). Relevant paper sections: §§3–6 for realized proof structure, proof certificates and PROOFPLANT; §7 for training experiments; Appendix/Table 4 for FLD×2 claimed versus realized depths; conclusion/limitations for calculus expressivity.

The paper argues that planted proof length may overstate what a problem requires. Relative to a declared calculus it measures mandatory rule applications, shallowest proof, number of minimal proofs, and indispensable premises. It reports audits across eight datasets and 15 declared rule systems. Examples include FLD×2 problems labelled depth 5 with average minimum proof depth 2.38 and 2.08 mandatory steps; its constructed propositional set reports 400 problems averaging 13.3 planted and mandatory steps. The authors report a certificate checker implemented separately from the generator, and corruption tests over 540 certificates across nine calculi. These are author-reported results, not reproduced here.

The paper's expressivity boundary matters: its rule calculus has no scoped assumptions, conditional proof, reductio, case splits, computed terms, or side conditions. Some generated shape classes are not reached; failure to construct does not show impossibility. The authors state that construction success depends on shortcut redundancy and rule set. Their model-training study uses Qwen3 0.6B–8B; those model results are unrelated to this project's classical architecture claims.

## Code and rights screen

Official repository: [`sileod/semforge`](https://github.com/sileod/semforge), default branch `main`, branch metadata commit `8ad18a13a4aa7f18bf267dd8eaabba06d17d5fac` observed 2026-12-07. GitHub reports Apache-2.0; root `LICENSE` contains the Apache License 2.0 text, and `pyproject.toml` declares Apache-2.0 with runtime dependency `z3-solver`. README describes 15 supported logics, proof-structure certification, and independent certificate checking. The public README includes one generated example; that example is source documentation and is excluded from any future project corpus, template, or evaluation.

The code repository's license does not itself state a license for arbitrary generated English text or for the arXiv paper. No code was cloned, installed, or invoked in this screen. Any later use must pin commit, preserve attribution/notices, audit dependency licenses, and separately settle the project-authored output license and provenance.

## Candidate decision

`PARK_SEMFORGE_AS_STANDALONE_H3_TASK_SOURCE`. It remains useful as a proof-structure method reference, but plain propositional paths duplicate R63 and conjunctive joins would require extending the current partial FAUSTUS mechanism. The next gate is an independent historical architecture/source audit for a matcher designed around conjunctive multi-rule matching, then a data-free workload crosswalk. No source examples, benchmark splits, model outputs, or train/test rows are authorized by this audit. Overall goal remains ACTIVE.

## Addendum 001: project mechanism crosswalk (2026-12-07)

A read-only comparison with the existing R63 confirmation shows that R63 already evaluates exact two-step relation-path reachability on structured graphs against an adequate R-GCN, with a narrow H3 PASS. Recasting semforge propositional chains as another graph path would duplicate that result. The potentially distinct case is multi-premise rule firing with conjunctive joins and repeated working-memory updates. The current partial FAUSTUS Figure-8 mechanism has no general AND-join operator for arbitrary rule antecedents, so adding such a join to marker propagation would no longer be the already-audited source mechanism. This makes generic semforge-propositional H3 a poor immediate fit.

Decision refinement: `PARK_SEMFORGE_AS_STANDALONE_H3_TASK_SOURCE`; retain it only as a possible proof-structure generator/method reference. Before revisiting it, audit a historical production-system architecture designed for many-pattern/many-object matching and incremental updates (RETE is a candidate), verify an independent query workload with conjunctive rule matches, and show that this tests a distinct efficiency regime. No corpus was generated and no benchmark or model was run. This remains a candidate-selection decision, not evidence against semforge, RETE, FAUSTUS, or the overall hypothesis.


## Addendum 002: RETE follow-up already exists

The R97 follow-up source audit duplicated completed RETE/TREAT experiments R6 and R6b. Those registered cycles already implement the core incremental conflict-set workload and update-locality/scale comparisons, so there is no need to start a new RETE candidate cycle. R96 remains parked as a standalone H3 dataset source; its proof-structure method can be revisited only if it enables a distinct H1/H2 question or a materially new execution condition.
