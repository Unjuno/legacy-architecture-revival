# R237 · Grouped teacher transitions reduce the observed transfer speedup

**H2 UNCERTAIN** under [448bbe5](../../research/R237.md). Two resident timing runs on 768 new five-state tasks gave 1.544× and 1.533×. Combined speed was 1.539× against the fastest teacher in each block. The [R236](../r236/README.md) 2.165× point estimate did not replicate. Both the population and the teacher controls changed. Within this run, using I alone instead of G would give 2.43×, demonstrating sensitivity to baseline implementation.

|Route|Accuracy, 49,152 words|Exact /768|Mean µs per 64|Bytes|Median peak KiB by block|
|---|---:|---:|---:|---:|---|
|D minimum loss|95.036%|522|5.751|11|632, 634, 632|
|A original adaptive|95.894%|unassessed|21.880|306|704, 704, 704|
|I eight-word votes|95.894%|unassessed|13.792|306|704, 704, 704|
|P paired symbols|95.894%|unassessed|13.870|306|704, 704, 704|
|G triples|95.894%|unassessed|8.722|306|704, 704, 704|
|C compiled|95.695%|515|5.668|11|632, 636, 632|

G won all three blocks. For 560 majority tasks G, I and P dispatch directly to the same interleaved executor as C. For the remaining 208, G builds a 40-byte three-symbol table per candidate on the stack at request time. It reads one leading symbol and 23 triples, sharing decoded symbols across candidates, stopping when all eight lanes are decided even under adverse remaining votes. Its unresolved mean was 16.90 µs versus I's 35.79 µs. C took 6.12 µs there. This subgroup does not establish population performance.

|Block|C / fastest time [98.75%]|Teacher accuracy lower %|Teacher gain lower pp|Transfer lower pp|
|---|---|---:|---:|---:|
|23701|0.631 [0.502, 0.784]|94.32|0.38|−0.89|
|23702|0.614 [0.497, 0.766]|93.75|−0.46|−0.62|
|23703|0.714 [0.567, 0.914]|95.48|−0.22|−0.21|

Two blocks excluded the speed target. The middle interval crossed 0.5, preventing the registered all-block failure. Transfer accuracy, payload and peak passed throughout. Neither absolute teacher quality nor gain over D cleared all blocks. C lost 98 word labels net versus G. It improved sampled accuracy over D but recovered seven fewer languages. Keep D for exact recovery. H1 and H3 were not retested.

## Accounting and reproduction

Shared search and active simulation averaged 14.203 ms per task after initial observations, teacher assembly 0.908 ms more and compilation another 2.030 ms. At constant means 2,030 µs divided by 3.053 µs saved per batch suggests roughly 665 batches against G, conditional on accepting this quality. No qualified break-even. Shared initialization took 4.101 s. [Metadata](meta.json) separates synthesis and acquisition memory. Resident timings exclude process startup. No energy measurement.

Run `bash scripts/replay_r237.sh "$(mktemp -d)/run"` from root. R232 generator plus exclusion of R232 topologies, same 40 initial and four active observations. Linux Xeon Platinum 8573C, uncontrolled clock, one benchmark thread, GCC 14.2.0 -O3, byte transitions and int64 votes. Inputs are ASCII batches of 64 length-70 words through labels. Two processes used different rotation seeds. Six groups of 16 calls per arm in each run. Peak is the median across six fresh processes per block and arm loading 256 models. Numbered JSONL files and [repeat](repeat/) store group ns and predictions. [Scores](scores.jsonl) contain first-run results. [Audit](audit.json) averages times by task before paired resampling, recomputing the fastest comparator per draw.

Independent three-worker verification rebuilt candidate lists, adaptive questions, teacher banks and probe selection and checked all predictions. Repeated labels matched. Dispatch checks covered 378 small banks, plus 1,024 random comparisons against unconditional voting and 1,024 invalid inputs. Reanalysis matched byte for byte. Next test the same triple lookup for C, D and the teacher majority path to separate symbol grouping from vote removal.
