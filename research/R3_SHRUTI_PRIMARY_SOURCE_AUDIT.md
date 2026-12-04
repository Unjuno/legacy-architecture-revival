# SHRUTI primary-source audit

Review date: 2026-12-04. This is a candidate-screening audit, not an experiment and not evidence about SHRUTI's original historical performance.

## Primary sources

1. Shastri, L. & Ajjanagadde, V. (1990; revised 1992), *From Simple Associations to Systemic Reasoning: A Connectionist Representation of Rules, Variables and Dynamic Bindings*, University of Pennsylvania CIS Technical Report MS-CIS-90-05 (LINC Lab 162). Author institution repository record and extracted report: https://repository.upenn.edu/cgi/viewcontent.cgi?article=1860&context=cis_reports ; stable record https://repository.upenn.edu/cis_reports/819. The report’s sections 1.2, 3, 3.2 and 3.4 are especially relevant.
2. Shastri, L. & Ajjanagadde, V. (1993), “From simple associations to systematic reasoning: A connectionist representation of rules, variables and dynamic bindings using temporal synchrony,” *Behavioral and Brain Sciences* 16(3), 417–451. DOI: https://doi.org/10.1017/S0140525X00030910. Cambridge abstract and publication record: https://www.cambridge.org/core/journals/behavioral-and-brain-sciences/article/abs/from-simple-associations-to-systematic-reasoning-a-connectionist-representation-of-rules-variables-and-dynamic-bindings-using-temporal-synchrony/A00CC41AFE06B361E644DAC5ED8F65A3

The 1990 report was located through the University of Pennsylvania’s own technical-report record, which identifies MS-CIS-90-05 and its authors. Its indexed full-text extract includes section labels and technical passages; the Cambridge record supplies the final journal metadata and abstract. The precise numerical claims below are the authors’ design/analysis claims, not independent measurements by this repository.

## Original purpose and computation

The work addresses how a connectionist system of simple, slow neuron-like elements might encode relational rules and facts and perform a restricted class of reflexive inferences rapidly. The report’s §1.2 frames both representational adequacy and fast reasoning, and describes rule-governed reasoning as transient propagation rather than explicit symbol rewriting.

Its core representational choices (§3) are:

- An object in a reasoning episode occupies a phase/time-slice in a rhythmic activity pattern.
- A variable–filler binding is represented by in-phase firing of the corresponding argument and filler nodes (temporal synchrony).
- Predicate and argument nodes have distinct representations; rule subnetworks encode inferential dependencies and argument correspondences.
- Long-term facts are temporal pattern-matching subnetworks; rules are interconnection patterns that propagate and transform activation.

The report claims that, for the intended restricted inference class, inference time grows with inference-chain length and is independent of the count of stored rules/facts, conditional on simultaneous parallel rule application. It claims node/link storage proportional to encoded facts and rules. These are architecture-level complexity claims under the paper’s connectionist/parallel execution assumptions, not measured CPU speed claims. The 1993 abstract similarly reports “millions” of facts/rules and “a few hundred milliseconds”; those figures must not be presented as modern benchmark results.

## Explicit scope limits and likely computational bottlenecks

- **Bounded active entities:** §1.2 explicitly conditions simultaneous bindings on the number of distinct individuals in an inference episode remaining bounded, and points to a psychologically/biologically motivated value of about seven or eight (details referenced to §§3.2 and 3.4). This is a working-memory representational bound in the design, not a feature-extraction deficiency.
- **Restricted inference class:** the authors characterize the system as a limited class of reflexive reasoning. It should not be evaluated as a general theorem prover or broad language model.
- **Parallel hardware assumption:** the claimed independence from total stored rules/facts depends on many relevant rule subnetworks being able to operate simultaneously. A commodity serial implementation may lose that advantage. The repository must measure matching work and end-to-end time on declared backends instead of inferring speed from the theoretical claim.
- **Knowledge encoding cost:** rules and facts are encoded as network structure. The report’s proportional storage claim does not include a modern language-to-rule compiler, curation, consistency checking, or update/index cost.
- **Extension requirements:** the report lists handling multiple dynamic instantiations of the same predicate and extracting bindings for wh-queries among extensions. These extensions signal scope boundaries, not proof that the basic system failed them. A faithful replication must distinguish the baseline paper’s implemented core from any extension.
- **No historical-failure explanation:** these sources describe intended capabilities and limitations; they do not establish that SHRUTI later underperformed because representation learning was absent. No such causal conclusion follows from the present project’s unrelated pilots.

## Revival opportunity and falsifiable boundary

Modern models could help author or validate a symbolic relational rule/fact store offline. But once query facts are mapped into the network vocabulary, SHRUTI’s synchrony and binding mechanism remains the runtime under test. Offline extraction quality and runtime computation must be measured separately. Modern feature learning cannot remove the explicitly bounded number of active object phases without changing the mechanism; nor can it make serial hardware execute simultaneous rule firing for free.

Before any H1/H2/H3 claim, a small faithful reference implementation can test the mechanistic boundary on synthetic, project-generated relational theories: compare its binding/rule activation sets with a declarative reference across one to eight distinct entities; verify expected operation growth with chain length and compare at fixed knowledge-base size while varying irrelevant stored rules/facts. Then increase active entities beyond the stated bound as a diagnostic, not as an expected pass. Record simulator event counts and storage separately from wall-clock time. This would test code-level mechanics, not reproduce neurophysiology or the original hardware claim.

**Candidate decision:** SHRUTI is suitable for a narrow mechanistic reproduction and scaling-boundary audit. It is not yet selected for a representation-transfer experiment: the first task is to recover the complete baseline circuit specification and make an auditable distinction between paper-defined core, reported extensions, and our implementation. Any future quality benchmark needs an independently licensed relational-inference task, a predeclared lightweight baseline, and end-to-end costs. H1, H2, H3 and historical causation remain separate.
