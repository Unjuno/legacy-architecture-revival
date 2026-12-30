# R791–793 | Count at the teacher, project at the consumer

**Use direct projection when the caller needs only the R787 event set.** In R792 it accounted for most of the observed reduction in full graph time. A direct teacher sensor alone cut acquisition time by 58.8%, but its total time ratio was 0.979 [0.938, 1.012]. If labels and paths are required, keep the full executor. These results are for synthetic marker proposals, not semantic judgments or comparisons to a neural teacher.

## Scope and equivalence

[Historical source boundary](../r595/README.md) · [R786 observation model](../r784/README.md) · [R788 error guarantee](../r788/README.md). The new optional [collision_sensor.py](../../experiments/faustus_minimal/collision_sensor.py) reuses compile_table validation. Existing labeled execution is unchanged.

* **R791 PASS.** A request has five distinct marker IDs at one concept, one shape per ID. Every unordered position pair therefore identifies one marker pair. Count how many of the ten shape pairs have an active rule, ignoring label multiplicity, and return whether at least five do. This avoids generating proposal dictionaries at the sensor. The caller still obtains one bit. This optimization requires modifying the teacher locally. If only an external proposal API is available, the caller cannot claim these sensor savings. If the table itself is already available to the caller, skip acquisition.
* All 32768 supports × 126 bags matched independently calculated multiplicities. Each active pair had two labels in this sweep. [Positive counts](parity.json) follow integer mask order from R785. All 252 stock order checks, 32 clean/padded one-flip cases and four malformed request checks passed. R789 saved analysis was reproduced before registration.
* The executor returns a set of (concept, sorted marker IDs, sorted shape names). Repeated witnesses collapse. No path, label, ordering, multiplicity or correspondence between sorted ID and shape positions is retained. This matches R787's projection. A separate 1000-case test includes markers with multiple shapes, repeated IDs, multiple concepts and multi-label rules.

## R792 · Factorial comparison

[Raw](../r792/runs.jsonl) · [summary](../r792/summary.json). The R788 controller used 31 calls in every arm, including one inverted reply in the first 30. All recorded outputs matched the stock projection on 512 graph batches containing 117359 target events. Values in ms are means of per-tape medians. Every tape has 16 graph batches. Both teachers and both executors receive identical inputs within the comparison.

Teacher bit | Executor output path | Acquisition + compilation | Copies total | Dense total | Overall total
---|---|---:|---:|---:|---:
Materialize and deduplicate | Dictionaries then project |0.247|3.822|25.582|14.702
Direct | Dictionaries then project |0.102|3.582|25.216|14.399
Materialize and deduplicate | Direct set |0.259|3.796|17.335|10.566
Direct | Direct set |0.112|3.474|16.186|9.830

**PASS** for the sensor-only acquisition gate (ratio 0.412, paired 97.5% interval [0.383, 0.444], ceiling 0.80). **PASS** for combined complete time (0.669 [0.638, 0.703], ceiling 0.95). The direct-set-only ratio was 0.719 [0.691, 0.748]. Do not sum the two single-arm savings or interpret the combined result as a sensor-only gain. Copies and dense graphs differ sharply in output volume and cost.

## R793 · Same labeled acquisition on both sides

[Raw](../r793/runs.jsonl) · [summary](../r793/summary.json). All arms received the same R595 labeled demonstration. Held-out graph seeds produced 119181 projected target events. Each submitted set matched stock. Full ordered output was checked separately including labels and paths.

Output | Mean total ms | Copies ms | Dense ms | Mean traced peak bytes
---|---:|---:|---:|---:
Dictionaries then set |16.569|3.530|29.609|3746441
Direct set |10.322|3.281|17.362|1638081
Full ordered dictionaries, no set conversion |12.067|3.468|20.667|2997165

**PASS** on the matched set comparison (ratio 0.623, paired 95% interval [0.606, 0.639], ceiling 0.80). The full arm is a different task. Traced peaks include the timed graph pipeline, measured in an additional untimed run per arm and tape. They are not process RSS, model size or evidence for the overall teacher RAM gate. Memory entries in raw data are [peak traced bytes, protocol-5 pickle bytes of returned outputs]. Pickle sizes depend on object identity sharing, not just values.

[Counterexample](../r793/counterexample.json). Renaming every label leaves all 126 threshold bits unchanged while changing all 18 proposal rows on a two-witness-per-shape demonstration. A support decoder alone cannot restore labels. A richer teacher or separate dictionary is required.

## Reproduction

[Protocol R791](../../research/R791.md) · [R792](../../research/R792.md) · [R793](../../research/R793.md). CPython 3.12.14, NumPy 2.3.5, SciPy 1.17.0 and scikit-learn 1.8.0 via existing imports, AMD EPYC 9V74 CPU 2, uncontrolled frequency, one process, integer execution. Timed from prepared graph inputs through R594 early setup, sensing, compilation, edits, propagation, proposal production and requested projection. No imports, input generation, reference checks or network latency. Cyclic GC disabled within timed calls, reference counting active. R792 seeds 79201–79216 and R793 seeds 79301–79316, j=0, both fixtures per seed, five shuffled repetitions. Ratios of means with 10000 paired bootstrap draws resampling whole seeds, RNG 792 and 793. Graph means are ordered copies then dense. Timings in raw logs are ns. No generalization to different output contracts or hardware.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
mkdir "$D"/{a,b}
taskset -c 2 python scripts/r791.py "$D/parity.json"
cmp "$D/parity.json" results/r791/parity.json
taskset -c 2 python scripts/r792.py "$D/a"
python scripts/check_r792.py "$D/a"
taskset -c 2 python scripts/r793.py "$D/b"
python scripts/check_r793.py "$D/b"
```

Next challenge the projection result with a streaming baseline that releases each proposal before processing the next. Measure the benefit of avoiding dictionaries separately from retaining a whole tape of them. H2 and H3 remain open.
