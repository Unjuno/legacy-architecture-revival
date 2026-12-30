# R310 · Leaving plateaus accounts for most of the observed gain

[Protocol](../../research/R310.md) · [Raw](tasks.jsonl) · [Analysis](summary.json)
· [Environment](meta.json)

Run `bash scripts/replay_r310.sh /tmp/fresh-r310` with R300, R307
and R309 artifacts. Reused synthetic tasks, three blocks of 128.
G includes one archived generated start and B substitutes a random
legal start. Three extra random starts are shared. I uses strict
independent descent, A independent walks excluding previously
expanded parents per lane, W a shared width-four frontier excluding
all expanded parents. Each scores 1312 candidates including repeats.
The final model is the first global minimum. Each path lists the
four selected zero-based indices per round in parent-major groups
of 41 (self then alternatives by slot and target). Integer NumPy
scoring, one pinned CPU, unmanaged clock, one task at a time.
Equal evaluation counts do not establish equal time. No generation
calls during search. No end-to-end cost or H1–3 test.

|Arm|Long-word %|Mean unique tables|Equivalent candidate present /384|Equivalent selected /384|
|---|---:|---:|---:|---:|
|GI|81.69|492.7|65|57|
|GA|86.42|1132.3|146|130|
|GW|86.53|1082.5|158|143|
|BI|80.85|495.2|51|43|
|BA|85.33|1131.6|122|105|
|BW|86.35|1084.8|148|134|

**H06 local UNCERTAIN.** GW gained 4.84 points over GI, improving
170 tasks, tying 144 and worsening 70. GA alone gained 4.73 points
over GI. Sharing added only 0.12 points over GA descriptively.
**H10 local UNCERTAIN.** GW led BW by 0.18 points. The third
block's 99% interval extended to +5.22 points, preventing rejection
under the registered all-block rule. Neither result establishes
equivalence. Shared starting points and transcripts limit scope.

The independent scalar audit replayed 18432 rounds and 3022848
candidate visits, checking coverage by product traversal and
294912 held-out predictions. GW selected an equivalent machine
in 143 of 158 covered tasks. Of 241 failures, 226 lacked any
equivalent fitted candidate and 15 lost at selection. Coverage
mixes edge discovery with accepting-bit errors. Next separate
these by testing whether visited graphs admit an equivalent
mask and measuring how often a tied endpoint label hides it.
