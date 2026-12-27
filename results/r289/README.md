# R289 · Distinct inputs expose a packing cost

**Both timing gates UNCERTAIN.** In block 38702 the contiguous
duplicate / X mean was 1.108, outside the registered tolerance.
Keep every timing. The cause of this discrepancy is unresolved.

|Input|X mean µs|Speed pooled|Run 0|Run 1|
|---|---:|---:|---:|---:|
|1024 word buffers joined in call|4.129|1.707×|1.715×|1.700×|
|Contiguous|2.427|2.134×|2.254×|2.028×|

The observed X difference of 1.702 µs per 64 words is 41% of
packed time. This includes allocation and cache effects. Even ignoring
the failed control, every contiguous interval crosses 0.5 and the
first two packed intervals cross it. Block 38703 packed time ratio
was 0.640 [0.559, 0.732]. Neither format establishes twofold speed.
Next compare a pointer-based reader with joining under the same
word-buffer interface, charging pointer preparation. Record thread CPU
alongside wall time to diagnose scheduling without removing slow calls.

## Reproduction and limits

Run `bash scripts/replay_r289.sh /tmp/fresh289` from the repository root
with Python, NumPy and GCC on Linux. Use a new output directory.
See [protocol](../../research/R289.md), meta.json and the replay script
for revision, CPU, compiler and flags. Single pinned thread, uncontrolled
clock, uint8 transitions and signed 64-bit vote margins. No generator
calls. Source models are in [R287](../r287/inputs.jsonl). G/J use B
teachers, g/j X teachers, c/w compiled B/X and z repeats w. P includes
joining the words, C uses contiguous bytes. Raw durations are ns per
group of 16 batches. Summary times are µs per batch of 64 words.
Ratios are time fractions with point, lower and upper limits.
Speed divides summed block-best teacher means by summed w means.

Every timed group was compared with individual calls. A separate
scalar implementation checks every position on every 96th task.
The two runs share inputs and host. Task intervals cannot account
for host-to-host variation. No fresh accuracy, peak RAM, energy or
offline acquisition measurement. H1, H2 and H3 remain NOT_RUN here.

NumPy 2.3.5. Verified 451584 timings, 98304 scalar labels, 5616 vote cases,
26 rejection cases and 16 bad stream positions. Summary replay was byte-identical.
