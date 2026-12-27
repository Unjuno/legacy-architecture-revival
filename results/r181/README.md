# R181 · Learned proposals missed the target in 379 of 384 tasks

**FAIL** for the five-point H10 improvement and for replacing the R180 W scan. [Registration 9e81ed3](../../research/R181.md). This synthetic replay extends [R163](../r163/README.md) to five states. The learned sampler found five exact languages and selected all five. Even perfect reranking of the retained lists could do no better. Direct greedy decoding produced 384 executable tables, 266 minimal, zero equivalent. H08 executability alone is insufficient. H2 and H3 were not tested.

|Arm|Calls|Target retained|Exact /384|Uniform length-68 accuracy|Mean construction ms [min, median, max]|
|---|---:|---:|---:|---:|---|
|D greedy learned|40|0|0|63.26%|0.63 [0.21,0.38,5.30]|
|G learned proposals|56|5|5|76.00%|30.63 [22.73,29.73,62.67]|
|U uniform legal slots|56|0|0|71.63%|30.49 [21.08,29.41,109.63]|
|P zero-input model|56|0|0|71.55%|30.28 [22.43,29.26,86.10]|
|W exhaustive ranking, [R180](../r180/README.md)|56|375|368|99.64%|56.71 historical batch average|

|Fit / task block|G exact /128|G minus U pp [95%]|G minus W pp [95%]|
|---|---:|---|---|
|18101 / 18001|2|1.56 [0,3.91]|−92.97 [−96.88,−88.28]|
|18102 / 18002|2|1.56 [0,3.91]|−94.53 [−97.66,−90.63]|
|18103 / 18003|1|0.78 [0,2.34]|−96.09 [−99.22,−92.19]|

Paired task percentile intervals use 10000 draws per block conditional on a shared training sample and one fit per block. With only one or two discordant cases these intervals are discrete and can undercover. The registered decision applies to this design. It cannot reject other decoders, priors or training budgets. The R180 evaluation set was known before design and disjoint by topology from training. No claim of fresh confirmation.

## Construction and failure analysis

A 511-vector stores signed noisy answers and zero elsewhere. A single ReLU hidden layer predicts ten five-way transition slots and five acceptance bits with sigmoid outputs. Normalize each transition over legal next states in BFS discovery order and force discovery before a state needs outgoing edges. D uses argmax and threshold. G, U and P share uniforms for 4096 draws per task. U is uniform locally, not over languages. P suppresses the input. After minimality and deduplication, the first 1024 unique valid tables are ordered by initial mismatch, ties by draw order. All tasks filled the pool. The R178 policy asks 16 questions separating leading candidates, matching R180's initial observations, noise by index and permitted queries. Later words vary across methods. No full catalogue is used in G, U, P or D construction. The audit uses one.

Mean valid / distinct counts were 3049 / 2934 for G, 3164 / 3143 for U and 3177 / 3161 for P. A post hoc check computes each true table's single-draw probability by multiplying its conditional legal transition and bit probabilities. Mean negative log probability in bits fell from 24.49 for U to 21.10 for G (P 24.61). For a probability p in [0,1], missing all 4096 independent draws has probability (1−p)^4096. Summing the complementary probabilities over tasks gives just 7.93 expected hits for G even before truncation (U 0.28, P 0.28). This diagnostic assumes ideal uniforms and uses hidden targets only for evaluation. It suggests testing a decoder conditioned on previous edges and observed path consistency before spending more on final selection.

## Costs and reproducibility

Shared synthetic supervision took 2.455 s. Fit times 5.995, 5.276 and 5.086 s. All fits reached the fixed 20-epoch limit with a convergence warning. Each float32 weight set occupies 290524 bytes. A single fit charged in full with data costs 7.54–8.45 s before construction, or 7.54–8.45 ms per task over 1000 tasks. No quality-qualified break-even. G averaged 0.30 ms prediction, 10.95 ms drawing and filtering, 4.31 ms ranking and 14.97 ms active acquisition. Random arm order, one timing per arm per task. Timings start with 40 archived observations and end with a table, excluding initial observations, disk I/O, audit and deployment. W used another run and included subprocess startup. No speed inference across runs. Each integer table packs to 11 bytes with zero downstream model calls. Combined runner peak RSS 200880 KiB. Energy and per-arm peak unmeasured.

Xeon Platinum 8573C, uncontrolled clock, one CPU thread, batch one at construction, Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0. Adam with default automatic training batch size. train.npz stores supervision, numbered NPZs weights then biases, JSONL files selected tables, counts, query transcripts and stage times. Candidate streams regenerate from task keys. The independent checker verified training responses and topology separation, reconstructed probabilities, legal draws, minimality via partition refinement, candidate counts, all query choices and selected tables. Product equivalence agreed with canonical equality. scores.jsonl metrics are minimality, inclusion and length-68 agreement. audit.json contrasts store mean, bounds, wins and losses. mass.jsonl stores post hoc probabilities.

```sh
p=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python experiments/faustus_minimal/dfa_reconstruction/r181.py "$p/run"
python scripts/check_r181.py "$p/run" > "$p/run/audit.json"
python scripts/r181_mass.py "$p/run"
```
