# R326 · Who benefits from better observations?

[Registration](../../research/R326.md) · [Raw](tasks.jsonl) ·
[Host](meta.json) · [Analysis](summary.json) · [Post hoc](diagnostics.json)

Run `bash scripts/replay_r326.sh /tmp/new-r326` with R181 weights
and metadata, R152 panel and R324 tasks. First 64 synthetic tasks
from each R324 block, paired with archived R181 fits in order.
Reused evidence, no new confirmation. F adds 12 random unused probes
to the common 36. A buys R325 native adaptive probes, which already
compute the catalogue answer. Every consumer pays for that supplier.
Five percent noise by position. Each row tests 128 fresh-to-the-log
length-70 words and checks language equivalence by product traversal.

C screens the indexed catalogue at 36 then scores the same frozen
tier on the remaining answers. F uses NumPy rescoring, A the native
loop, so supplier timing differences include backend effects.
D predicts ten transitions and five acceptance bits in one R181 MLP
pass with legal breadth-first greedy decoding. G replaces only the
first of four U random legal starts with D edges. Both use R310
shared search, 8 rounds of 164 evaluations with acceptance refitting.
Only the 11-byte DFA reaches the scalar executor.

Supplier / decoder | Word % | Exact /192 | Local ms | Charged ms at 64 | Single task ms
---|---:|---:|---:|---:|---:
F C | 93.77 | 106 | 6.78 | 9.32 | 169.30
F D | 62.64 | 0 | 1.40 | 125.05 | 7914.73
F G | 86.22 | 53 | 16.90 | 140.55 | 7930.23
F U | 84.13 | 44 | 17.05 | 17.05 | 17.05
A C | 98.21 | 163 | 5.92 | 8.46 | 168.44
A D | 62.96 | 0 | 6.31 | 132.49 | 8082.15
A G | 87.34 | 80 | 22.81 | 148.99 | 8098.65
A U | 85.92 | 63 | 21.64 | 24.17 | 184.15

Local includes observations, construction, format checks and 128
predictions. Raw ns, batch one, one pinned CPU, unmanaged clock,
GCC -O3 AVX2, NumPy and float32 model inputs. One shuffled run per
cell. Charged adds index setup for C or A, weight loading and
historical R181 data and fit for D/G, divided by 64 or one.
No imports, compilation, fixtures, evaluation, logging, human cost,
energy or peak memory. No price or break-even inference.

## Decisions and failure localization

Both suppliers give local H08 FAIL and H09 FAIL. D was executable
but lost over 31 points versus C. G lost 7.55 and 10.87 points
and was slower even excluding setup. H10 UNCERTAIN. G minus U
word accuracy intervals were [−0.47, 4.64] and [−1.03, 3.85]
points (paired 99%, conditional on these fits). G gained 20 and
lost 11 exact solutions on F, gained 32 and lost 15 on A.

Post hoc, changing F to A rescued 59 C solutions and broke two.
For G it rescued 45 and broke 18. For D no solution changed
exact status. Although 64 F and 73 A acceptance masks matched,
no D transition tuple matched. Both target and D use canonical
BFS numbering. A five-state realization equivalent to a minimal
five-state target must be isomorphic, hence changing only acceptance
bits cannot fix any of these tables. This limit concerns these
outputs. Training trace shift and independent slot prediction
remain confounded. Next compare a prefix-conditioned transition
decoder with matched training logs and an independent-slot control.

The first shell invocation reached verification before the test
file existed. The retained measurements passed standalone checks.
A full replay matched all 192 rows excluding timings. Independent
checks cover 384 logs, final fitted masks, 1536 product comparisons
and 196608 predictions. H1–3 and real semantic tasks remain open.
