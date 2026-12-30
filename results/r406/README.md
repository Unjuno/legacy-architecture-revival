# R406 · Wider coverage did not improve recovery

[Protocol](../../research/R406.md) · [Environment](meta.json) · [Raw](tasks.jsonl)
· [Independent checks](audit.jsonl) · [Summary](summary.json)

Run `bash scripts/replay_r406.sh /tmp/new-r406` from a complete checkout.
Collection cf88c1d. Exploratory R404 replay, synthetic seeds 40401–3.
Use only 42 replies and the identities of the planned questions. Score
the existing 1024 retrieved tables per task by weighted disagreement.
Expand bank minima by one maximum weight. T counts separated pairs
within groups predicting identical answers to slots 43–47. U counts
all separated pairs. Both multiply by squared reliability as in R402.
M restricts T to bank minima. R samples uniformly when T has positive
score. Keep B on zero score. Each uses three rounds and 48 replies,
common positional noise and the same unrestricted final refit.

## Coverage and transfer

|Stage|Gold present /384|Gold present among 34 B errors|
|---|---:|---:|
|Retrieved bank|373|25|
|Bank minima|319|8|
|Expanded|368|21|

Retrieval missed 11 gold tables. Expansion lost five more relative
to the bank, but retained 49 more than minima alone. Median set
size grew from one to three, maximum from 97 to 774. The final
solver can leave the bank, so coverage is not a recovery bound.

|Policy|Changes|Exact|Wins / losses vs B|Choice ms|Refit ms|
|---|---:|---:|---:|---:|---:|
|B original|0|350|0 / 0|2.41|1388.44|
|M minima|5|350|0 / 0|42.01|1603.75|
|T conditional|104|347|1 / 4|63.76|1255.47|
|U unconditional|246|343|0 / 7|49.40|1229.08|
|R random|121|344|1 / 7|101.07|1370.87|

H06 local **FAIL**. T minus B −0.781 pp [−2.083, 0.260],
below the +1 pp target even at the upper endpoint. T minus U
+1.042 pp [0, 2.344] UNCERTAIN. Central 97.5% paired intervals
from 10,000 cohort draws within seeds. Few discordant outcomes,
one sampled noise stream and panel reuse limit interpretation.
R can change more questions because T can reselect the original.

Add 2847.99 ms per non-B arm for the common screen. T measured
components total 4167.22 ms vs B 1390.85 ms. Single pass on CPU 0,
2300 MHz snapshot, uncontrolled clock, batch one, integer costs,
NumPy and GCC -O3. Excludes original acquisition, simulated replies,
execution, independent verification, power and memory. This Python
implementation recomputes bank predictions. No intrinsic speed claim.
Independent vectorized replay checked all losses and choices. R177
enumeration checked 850 distinct final task/query fits and product
traversal scored exact language recovery. No generator calls or
H1/H2/H3 decisions.

Keep B. Next test whether a learned selector can rank the expanded
tables better than calibrated weighted loss, using separate training
graphs and measuring oracle headroom before further acquisition work.
