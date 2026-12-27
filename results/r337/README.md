# R337 · Rechecking noisy observations

[Registration](../../research/R337.md) · [Raw](tasks.jsonl) ·
[Intervals](summary.json) · [Post hoc reply pairs](replies.json) · [Host](meta.json)

Run `bash scripts/replay_r337.sh /tmp/new-r337` with R336 and its
exclusion dependencies. Three fresh synthetic blocks 33701–3 of
384 tasks after excluding 47629 canonical graphs. Same R336 lazy
voting, 36 initial and 12 adaptive questions. D uses each word
at most once. R allows one repeat if its weighted split is better
than every unused split. P applies R to a persistent oracle that
returns the first answer again. All consume one seeded 5% flip
per position, discarded for P repeats. P deliberately counts
duplicates as independent. D has the same behavior in both worlds.

Policy | Repeats | Exact /1152 | Word % | Mean ms
---|---:|---:|---:|---:
D unused | 0 | 1008 | 98.70 | 6.852
R independent | 367 | 1012 | 98.71 | 6.697
P persistent | 374 | 988 | 98.56 | 6.808

H06 and H09 local UNCERTAIN. R gained seven exact recoveries
and lost three versus D (+0.35 points). Every 99% paired time
ratio upper was below 1.05, but no block established the required
one-point accuracy gain. H03 local UNCERTAIN. R gained 25 and
lost one versus P (+2.08 points). All three intervals spanned
one point. Effects include later changes to question choice.
Keep D when error independence is unknown.

Both repeat policies revisited questions on 279 tasks. Post hoc,
110 of 367 first answers selected for rechecking by R were wrong.
106 of these were followed by the correct answer. Twelve initially
correct replies were followed by an error. The 118 conflicting
pairs each contribute exactly one mismatch to every deterministic
candidate, so neither answer wins the pair. The initial retrieval
still depends on the original answers. The pair counts cannot
establish how much of the small downstream gain is due to this
cancellation. Next test a third reply only on disagreements with
a remaining slot, against an unused question at the same budget.

Raw ns, pinned CPU, unmanaged clock, single task, GCC -O3 AVX2,
integer votes, shuffled run per arm. Means include index setup
per 384 tasks, shared acquisition prefix and scan, active questions,
validation and 128 scalar length-70 predictions. Exclude imports,
compilation, logging, evaluation and fixture generation. Full vote
buffers still reserve capacity. No power, peak RAM, teacher or H1–3
comparison. Independent full-list audit verified 41472 adaptive
choices, 3456 products and 442368 predictions.
