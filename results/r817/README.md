# R817–818 | Compile the reverse traversal itself

The [R816](../r814/README.md) audit replayed exactly. It limited gains from changing choices over fixed actions on one matrix. Here we change the cost of an action. The new optional [column compiler](../../experiments/faustus_minimal/column_queries.py) constructs a reverse adjacency column for each distinct allowed relation and direction in the supplied nine-state DFA. It binds each predecessor step to its column. Multiple steps may reference one column. Query execution indexes by concept alone, preserving neighbor order and duplicates. Channels absent from the grammar remain excluded as in R812.

For input edges internal to the graph with Boolean inverse flags, a column at a destination is the list of sources of exactly those edges, in input order. This is the same sequence returned by the old tuple key. Thus every reverse step returns the same predecessors. Marker identity, the two-origin early stop and Boolean collision logic are unchanged. The caller must provide valid node IDs, including queries and starts. Dense layouts require consecutive integers from zero. Sparse destination maps avoid this requirement. The static Table 3 grammar and its accepting-state assumptions still apply.

## R817 · Dense columns vs routed baseline

[Plan](../../research/R817.md) abd4fdfe, [results](summary.json). Mean cold µs per graph workload.

Method | One probe | Six | All prefix sizes equally weighted | Mean traced peak B at six
---|---:|---:|---:|---:
Selected forward |97.67|263.09|207.19|14816
Indexed forward |225.86|301.39|276.24|124113
Filtered reverse |175.61|214.47|223.79|59027
R814 pooled |129.28|208.33|191.21|53109
Sparse columns |168.00|203.97|210.03|57968
Dense columns |167.47|197.42|206.35|65528

**FAIL** for 10% savings against the best prior control. Dense / pooled 1.079 (95% interval 1.049–1.112). Binding columns helped against filtered reverse, but unconditionally building an index for one probe was costly. Dense columns create an empty list per channel and vertex even when no edge points there. Eight channels on 96 vertices require 768 list objects. R818 keeps the dense pointer arrays but uses shared immutable empty tuples until the first insertion.

## R818 · Replace only the reverse branch

[Plan](../../research/R818.md) 3e87b4e3. [Results](../r818/summary.json). Independent 96-node panel. The table, feature reads and other branches remain unchanged.

Reverse implementation | Always reverse µs | Pooled µs | Pooled mean traced peak B at six
---|---:|---:|---:
Filtered tuple keys |230.54|215.47|53458
Eager dense columns |202.40|198.99|58776
Lazy dense columns |196.93|198.42|41965

**PASS** for replacing tuple keys with lazy columns under pooled dispatch. Time ratio 0.921 (97.5% interval 0.902–0.940), traced peak ratio 0.785 (0.776–0.792). The eager comparison suggests most of the time saving came from changing layout. Lazy initialization chiefly reduced allocation. Always using lazy reverse had a slightly lower mean time than pooled lazy here. This experiment does not establish that routing is necessary.

## R819 · Size transfer

[Plan](../../research/R819.md) 7cdb7e54. [Results](../r819/summary.json). **UNCERTAIN** for the joint gate. Original pooled to lazy pooled fell from 153.94 to 145.75 µs, ratio 0.947 (0.937–0.956). The time interval straddles the required 0.95. Six-probe mean traced peak fell from 36986 to 28191 B, ratio 0.762 (0.750–0.775). At 48 vertices mean time fell from 123.61 to 117.27 µs and at 80 from 184.26 to 174.23 µs. These are descriptive strata.

[Branch audit](transfer.json). Only 18/32 routing slots use reverse, including 7/8 at six probes. For those affected workloads R818 saved 31.49 µs and R819 saved 14.00 µs on average. For the unchanged paths measured differences were −1.52 and +0.72 µs saved. The concentration of gains supports the branch explanation. No inference about real traffic frequencies. Keep the lazy layout optional and test it next on graphs with varied relation sparsity and a fixed prebuilt index reuse horizon.

## Audit and reproduction

CPython 3.12.14, AMD EPYC 9V74 CPU 2, uncontrolled clock and host load, requirements.txt scientific packages. Integer masks, one workload per timed call. Use the supplied graph and one R595 acquisition. Include per-call compilation, index construction and Boolean reads. Column code is deterministic compilation of the existing grammar. No learned generator is used to generate columns. R814 pooled table loading is offline. No added model call.

R817 and R818 each use 96 vertices and 1024 workload prefixes. R819 uses paired 48 and 80 vertices with 2048 prefixes. Seeds 81701–81716, 81801–81816 and 81901–81916. Mean outdegree 14/18, three or six origins, one hub or one low-degree origin, two target pools, shuffled rounds of six labels truncated at 1/3/6/24. Five interleaved repetitions with GC disabled in timed regions, mean of workload medians. Each panel has 16 seed clusters. Percentile bootstrap over 10000 paired draws retaining nested measurements. R817 uses a recomputed comparator minimum. The R818 and R819 joint gates require time ratio at most 0.95 and mean traced peak ratio at most one. Two-sided 97.5% intervals per metric. Raw timings in ns and allocation samples in bytes accompany summaries.

Allocation is a separate single tracemalloc pass per workload at six probes in fixed arm order, excluding preexisting inputs. This is neither RSS nor model capacity. The sample is more reverse-heavy than the overall timing mix. Allocator state can affect peaks. Profile whole-process resources separately before making deployment claims. No H1/H2/H3, natural language or neural teacher evidence here.

All timed calls matched stock output and independent path languages replayed successfully. Every layout preserved exact incoming neighbor lists. Added edge-case tests to scripts/test_boolean_queries.py. R817 summary replayed byte-identically after lazy support.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
for i in 817 818 819; do
  mkdir "$D/$i"
  taskset -c 2 python scripts/r$i.py "$D/$i"
  if [ "$i" = 819 ]; then
    python scripts/r819.py "$D/$i" --check
  else
    python scripts/check_r$i.py "$D/$i"
  fi
done
python scripts/test_boolean_queries.py
python scripts/audit_column_transfer.py
```

The last command reads the archived workloads.
