# R312 · Continuing the frontier found more target graphs

[Protocol](../../research/R312.md) · [Raw](tasks.jsonl) · [Analysis](summary.json)
· [Environment](meta.json)

Run `bash scripts/replay_r312.sh /tmp/fresh-r312` with R181, R300,
R307, R309 and R310 artifacts. Synthetic replay of three blocks of
128 tasks, batch one task, one pinned CPU, clock unmanaged, NumPy
integer scoring and float32 MLP. Each arm reproduces the eight
R310 GW rounds and spends another 1312 visits, including repeats.
C continues the frontier. R restarts with four legal uniform-score
draws. L uses the same uniforms and R181 transition probabilities
conditioned on all 48 answers. Neither restart uses predicted
accepting bits. All arms keep the first global minimum across
both halves. Raw path indices follow R310 parent-major order.
R and L reset expanded sets and parents before round nine.

|Arm|Long-word %|Target graph|Fitted equivalent|Selected equivalent|New exact vs GW|
|---|---:|---:|---:|---:|---:|
|GW at eight rounds (R310/311)|86.53|160|158|143|—|
|C|92.02|254|251|228|85|
|R|89.04|212|209|185|42|
|L|91.43|239|235|209|66|

All counts are tasks out of 384. No arm lost a previously exact
solution on this sample. Retaining the lowest observation loss
does not guarantee this under noisy replies.

**H06 local FAIL.** R minus C averaged -2.99 points (47 better,
253 tied, 84 worse). All three 99% upper bounds were below +2
points. This rejects the proposed gain. Two intervals include zero.
R visited more distinct tables on average (2146 vs 2069) but
reached the target graph on 42 fewer tasks.

**H10 local UNCERTAIN.** L minus R averaged +2.40 points (71
better, 275 tied, 38 worse). None of the three block intervals
excluded +2 points. L remained 0.59 points below C descriptively.
The common prefix already includes a generated start. These data
isolate the restart proposal only. No equal-time, deployment,
independent generalization or H1–3 claim.

Next test whether continuation gains saturate by recording nested
budgets on fresh graphs against the strong R307 indexed selector.

Independent scalar replay checked 18432 rounds, 3022848 candidate
visits and 147456 labels from the recorded starts. The R310
regression also passed (18432 rounds and 294912 labels).
