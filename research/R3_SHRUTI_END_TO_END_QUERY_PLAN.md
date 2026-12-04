# SHRUTI-inspired end-to-end multi-argument query screen

Status: preregistered 2026-12-04, before implementation, workload generation, or outcome inspection. This is a synthetic runtime-mechanism comparison, not an H1/H2 result or historical reproduction.

## Motivation and primary-source constraints

Shastri, “A Computational Model of Tractable Reasoning Taking Inspiration from Cognition,” IJCAI-93, §§3.1 and 4.1, https://ijcai.org/proceedings/1993/0029.pdf, limits its knowledge-base-independent tractability claim to balanced rules and threaded proofs, with the query-entity factor `|I|^V`. Mani & Shastri, “A Connectionist Solution to the Multiple Instantiation Problem Using Temporal Synchrony” (1992), §§3 and 6, describes predicate banks, duplicate collapse, bank capacity, and multi-antecedent matching. Mani & Shastri (1994), MS-CIS-94-10, §5.3, describes integer phase markers and asynchronous interprocessor propagation in the CM-5 simulator, rather than repeated oscillator-cycle barriers. This screen uses these claims only to select a bounded semantic workload; it does not reproduce SHRUTI or validate CM-5 behavior.

## Hypotheses

- **H-mechanics:** For the registered acyclic positive relational rule set and query distribution, an integer-phase/bank marker executor returns exactly the same ground answers as independent relational evaluation when bank capacity is sufficient. At deliberately insufficient capacity, every lost answer must have a corresponding ignored bank event in its proof.
- **H-efficiency (narrow H3 candidate):** On a single fixed CPU/backend, the marker executor has lower end-to-end median latency or fewer primitive join/tuple operations than an optimized indexed relational executor while meeting the same answer set and using no more peak memory. No advantage is presumed; this is a falsifiable candidate screen on the declared synthetic workload only.
- **H1/H2:** NOT TESTED. No learned representation or teacher model is involved.

## Frozen task and comparisons

Use fixed seeds `{19, 31, 43, 59, 73}` and entities `e0..e19`; `e18,e19` are reserved and never occur in relation tuples. Generate three binary antecedent relations with exactly `k` unique rows each, `k ∈ {4,8,16,32,64}`. In both strata include the controlled path `P0(e0,e1), P1(e1,e2), P2(e2,e8)`. For sparse decoys, sample P0 left arguments from available entities and right arguments from `A={e1..e9}`, P1 left from `B={e1,e10..e17}` and right from `C={e2..e10}`, and P2 left from `D={e2,e0,e11..e17}` and right from available entities. The only A/B intersection is e1 and the only C/D intersection is e2, limiting compatible middle bindings to the controlled joins. For dense decoys, sample all relation pairs uniformly without replacement from available `e0..e17` pairs, retaining the controlled tuple in each relation. Use five seeds × five sizes × two strata = 50 theory cells. Each cell has the same 100 unique ordered source/target queries: `(e0,e8)`, `(e18,e19)`, then the first 98 remaining pairs in lexicographic Cartesian order. This yields 5,000 query cases; the first is guaranteed positive and the second negative in every cell.

Compare:

1. **Marker/bank executor:** integer phase labels for entity bindings; phase lookup table; per-predicate banks with duplicate collapse and explicit overflow events; indexed incremental partial joins; answer lookup and serialization included.
2. **Optimized relational baseline:** tuple/set relations with hash indexes on join keys, incremental multiway join, duplicate elimination, same answer API and serialization.
3. **Independent oracle:** exhaustive Cartesian bank-combination evaluation on the saved small theory, used only for correctness, never as a performance competitor.

Run with full capacity first (`k2=64`, sufficient for the maximum 64 unique rows in any antecedent relation); run an explicit bounded-capacity diagnostic with `k2 ∈ {2,4}` separately, and do not mix overflow rows into the speed comparison. The independent oracle enumerates the Cartesian antecedent bank product once per theory and checks all saved query pairs against its exact answer relation. For each method/cell measure input load/parse, index/bank construction, five paired query-batch timings over the same 100 queries after one warm-up, cold end-to-end time, returned answer count, tuple probes/partial extensions, serialized model/input bytes, and per-process peak RSS. Report paired seed/cell comparisons and bootstrap intervals; do not combine distinct operation categories as if they were a speed ratio.

## H/T/D/C/U and gates

- **T:** Freeze generator, runners and independent verifier, then save all inputs, queries, all result IDs/answers, counters, timings, environment and hashes. Use the same process/interpreter/CPU, no accelerator or network, and no optional dependencies. Record Python, OS, CPU model, logical cores, process affinity if available, batch size and warm/cold procedure. Use 5 seeds × 5 sizes × 2 strata = 50 cells; 100 queries/cell; 5 repeated timing batches/cell/method after one declared warm-up.
- **D-correctness:** `QUERY_AUDIT_PASS` only if both methods exactly match the independent oracle on every full-capacity answer and all archived hashes validate. Any mismatch is FAIL. The bounded diagnostic passes only if every difference is explained by the precise ignored event set.
- **D-efficiency:** Report evidence per measure; a narrow efficiency signal requires a paired 95% bootstrap interval below 1.0 for marker/baseline end-to-end latency or primitive join operations, with exact answer parity and no peak-RSS increase. This is `PASS_NARROW_SCREEN` only for the registered synthetic workload, `FAIL` if the competent baseline dominates all registered measures, and `UNCERTAIN` if intervals overlap or measurements are confounded. No 2× project target is claimed on this narrow screen.
- **C:** Project-generated acyclic positive rules; only three-antecedent chain joins; source-level SHRUTI supports richer rule/circuit constructs and parallel asynchronous messaging. Python data-structure comparisons do not model CM-5 SPMD, oscillator synchrony, active-message transport, neural representation construction, or real language extraction. Both methods share theory and query generation; the oracle shares data formats but has separate evaluation code.
- **U:** A pass cannot establish general H3 or overall project success. It is only an executable runtime candidate. H1/H2, real-task quality, out-of-distribution behavior, energy, scaling beyond declared sizes, broad SHRUTI fidelity and historical failure causes remain untested.

## Stop and interpretation rules

If correctness fails, stop performance interpretation, preserve the failure, and correct only under a new immutable run ID. Never change the workload or gate after inspecting timings. If the optimized relational baseline wins, retain that negative result and prioritize an architecture that has a genuine parallel or memory-access advantage rather than relabeling operation counts. If this screen passes, the next milestone is a rights-cleared real structured-reasoning task with modern offline extraction and a separately adequate lightweight neural baseline, so H1/H2/H3 remain independently testable.
