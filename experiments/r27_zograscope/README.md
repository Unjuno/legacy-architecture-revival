# R27 ZOGRASCOPE bounded transducer candidate

Candidate stage only. No model has been trained; no validation/test examples or graph dump have been accessed. The candidate audit and train-only profile are in [`research/R27_ZOGRASCOPE_CANDIDATE_AUDIT.md`](../../research/R27_ZOGRASCOPE_CANDIDATE_AUDIT.md) and [`results/zograscope_candidate_audit_20261205_r1`](../../results/zograscope_candidate_audit_20261205_r1/README.md).

The proposed historical mechanism is a bounded weighted finite-state transducer from typed lexical/semantic slots to Cypher syntax. Any first model must be preceded by a frozen train-only protocol, deterministic query canonicalizer, independent fixture verifier, and strong lexical baseline. The published compositional test remains closed until a train-only adequacy screen passes. Pole graph execution is excluded until the assembled graph's provenance and reuse terms are verified.
