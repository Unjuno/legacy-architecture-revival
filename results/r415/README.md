# R415 · Exact stopping trades requests for rounds

[Protocol](../../research/R415.md) · [Host and compilation](meta.json)
· [Table](schedule.bin) · [Trials](runs.jsonl.gz) · [Stream replay](sampled.jsonl)
· [Exact expectations](summary.json)

Run `bash scripts/replay_r415.sh /tmp/new-r415` from a full checkout.
Registration 88e7751, collection 9c290f0. Inherit [R414](../r414/README.md)
probe order, mismatch threshold, six 128-task blocks and downstream
policies. All ten potential replies are binary. Two errors force stop,
nine matches force continuation. Neither outcome can be reversed by
the unread suffix. These rules preserve the full-batch decision on
every pattern regardless of its probability, assuming timing does
not change the replies. The two stopping boundaries also establish
the earliest exact decision for this order. Before either boundary,
both decisions are possible.

## Outcomes

|Schedule|30% probes/block|30% rounds/block|30% total extra requests|Nominal total extra requests|Equal-mixture objective|
|---|---:|---:|---:|---:|---:|
|F ten|10.000|1.000|75.68|162.59|11.000|
|S one at a time|6.034|6.034|51.88|157.44|15.914|
|P pairs|6.474|3.237|54.52|162.53|12.798|
|B five at a time|7.641|1.528|61.52|162.56|10.863|
|D adaptive table|6.991|1.774|57.62|157.48|10.472|

**Local H06 PASS.** S reduces incremental requests by 31.44% vs F
at 30/30% noise including the downstream replies. At nominal 1/9%
noise it saves only 3.16%, still exceeding G's 105 requests without
checks. All schedules inherit exactly 696.60 and 712.66 expected
recoveries respectively on 768 synthetic tasks. Initial 36,864
replies are common. Both intermediate channels are in the summary.

## Cost model and execution

D assumes equal prior probability for the four R414 channels.
Each block draws one channel. Given the channel, probe flips are
independent. For each prefix the compiler minimizes expected
remaining probes plus rounds. A batch of k costs k+1 plus the
conditional expected remaining optimum over its possible replies.
Terminal cost is zero. Integer joint masses avoid division during
backward induction. Smaller k wins ties. At runtime start at byte
index 1, read the batch size, then append each mismatch bit to the
binary index. Stop at a boundary before reading again. The first
batch contains five probes. The 1024-byte table needs no model calls.
This is an exact classical compiler for the specified prior and
order. No neural generation or teacher comparison was tested.

If each probe costs c seconds of serial service and each round adds
w seconds of latency, estimated time per block excluding local CPU
is c times expected probes plus w times expected rounds. For example
at c = w = 3 ms the equal-mixture estimates are 33.00 ms F,
47.74 ms S and 31.42 ms D. D beats F at this fixed schedule when
w/c < (10−8.364)/(2.108−1), about 1.48 for positive c. If service
is fully parallel and only round latency matters, F wins. The
registered objective assumes w/c = 1. Actual network waits, energy,
memory peaks and service prices were not measured.

## Verification

An independent rational recurrence over observed short and long error
counts verified every internal table entry. Invalid root batch sizes
were rejected. All 15,360 trials (1024 patterns × five policies ×
three shuffled passes) agreed on decision and verified batch counts.
R414 sampled replay covered 72 block/channel/stream cases. A fresh
rerun reproduced the binary table, sampled records and non-timing
summary. Exact probabilities need no sampling intervals. No inference
to unknown channel mixtures follows.

CPython 3.12.14, Xeon Platinum 8573C core 0, uncontrolled 2300 MHz
snapshot, integer compilation 7.03 ms once. Median local execution
over uniformly enumerated replies was 2.81 µs F, 3.27 µs S,
2.31 µs P, 1.83 µs B and 1.62 µs D. These include tuple slicing
and Python dispatch with different overheads. Min/median/max in
summary. Trials store reply pattern ID, repeat, policy, stop flag,
probe count, round count and ns. Next compare the classical compiled
table with direct prediction of schedules on unseen task families
using the exact recurrence as an offline teacher.
