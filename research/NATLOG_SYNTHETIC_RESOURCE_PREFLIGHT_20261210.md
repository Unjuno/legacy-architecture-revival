# NatLog data-free resource preflight registration

Date: 2026-12-10. Status before run: **PREREGISTERED_SYNTHETIC_ONLY**.

## H / T / D / C / U

- **H:** The draft's linear heads and static set-membership lookup can be profiled cheaply on synthetic inputs, but these measurements will not include the MiniLM encoder's cost or establish a complete experiment budget.
- **T:** On the available CPU-only environment, measure (1) cold and warm spaCy parse+scope+align for two authored examples, (2) five independently seeded logistic-head fits on fixed-size synthetic 384-dimensional representations, (3) five independently seeded TF-IDF/logistic fits on synthetic four-field rows, and (4) exact set-membership lookup at 10k, 100k and 1M entries. Use 5 intra-op threads, fixed seeds 7301–7305, one fresh process per arm/seed for peak RSS. No external model, corpus, WordNet payload or paid API.
- **D:** Report wall times and per-process peak RSS from `/usr/bin/time`; preserve all attempts. Pass only means all planned synthetic runs finish and outputs are finite/reproducible. It cannot clear the real five-seed budget gate.
- **C:** Synthetic feature distributions and text differ from WHiC; fit time depends on convergence and the released dataset's size/sparsity. Set lookup omits WordNet parsing/index creation. Environment contention and virtualized CPU clocks affect timings.
- **U:** No representation extraction, model download/load, real data, licensing review, quality evaluation or end-to-end inference is measured.

## Frozen workload

- Dense head: 12,000 rows × 384 float32 values, binary labels balanced by deterministic synthetic generator, scikit-learn `LogisticRegression(solver="lbfgs", max_iter=200, C=1.0)`.
- Sparse head: 12,000 synthetic rows, each two contexts of 20 deterministic tokens and two target strings; `TfidfVectorizer(ngram_range=(1,2), min_df=1, max_features=50_000)` over left/right target+context concatenations; same binary head.
- Lookup: deterministic integer-set subset/equality checks at 10k/100k/1M entries; 2,000 query pairs per size, fixed query generation.
- Parser: pinned spaCy 3.8.0 model, same two synthetic sentence pairs as fullpath attempt002, report cold initialization separately from repeated warm calls.

No benchmark payload may be read during this preflight. Changes to workload require an amendment before execution.
