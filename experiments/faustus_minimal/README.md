# Partial FAUSTUS path recognizer

Implements the five 1989 Table 2 path-half regular languages as finite-state sets and proposes inference class labels for the Table 3 path-pair combinations. Each marker retains its origin and predecessor path. This is a partial mechanical implementation, not a complete FAUSTUS/KODIAK recreation.

Run the deterministic hand-built fixtures from repository root:

```bash
python scripts/verify_faustus_minimal.py
```

The fixtures cover all five path halves with `D*` repeated zero, one, and two times, and all five unique Table 3 pairings (the Elaboration+Filler pair proposes both Concretion classes). They validate language recognition and collision proposal only. They do not test class-specific acceptance, graph property-list details, complete collision bookkeeping for multiple matching paths, or the nine-state minimization from Figure 8. A collision candidate is a suggestion, never an accepted inference.

The verifier also includes a reconvergent-path fixture: a marker reaches the same accepted Elaboration state by two routes while a second marker reaches a compatible Ref state; the cross-marker Elaboration proposal is retained. The PDF parser could not read Figure 8's state labels and transitions, so the implementation does not claim to reproduce its nine-state combined recognizer.
