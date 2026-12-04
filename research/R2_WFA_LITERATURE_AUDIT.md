# R2 WFA literature and task-fit audit

Status: **primary-source/data-rights audit recorded; exact scoring and spectral reconstruction fixtures PASS; language-model/performance experiment NOT_RUN** (2026-12-04). This work follows the R1 synthetic surface-to-graph H1 failure but does not close R1 or the overall research goal. The 127-string scoring fixture is archived at [wfa_mechanics_20261204](../results/wfa_mechanics_20261204/README.md); exact Hankel/SVD recovery is archived at [wfa_spectral_reconstruction_20261204](../results/wfa_spectral_reconstruction_20261204/README.md).

## Primary-source findings

### Mechanism and learning

- Balle, Carreras, Luque, and Quattoni (2014), [“Spectral learning of weighted automata”](https://doi.org/10.1007/s10994-013-5416-x), *Machine Learning* 96, 33–63. A WFA maps a discrete sequence to a real-valued function using an initial vector, symbol-specific transition matrices, and a final vector. Their spectral method estimates Hankel matrices of substring expectations, factorizes a finite block, then recovers automaton parameters. The paper emphasizes statistical assumptions and singular-value/conditioning effects; low rank alone does not guarantee robust estimation from finite samples.
- Quattoni, Carreras, and Gallé (2017), [“A Maximum Matching Algorithm for Basis Selection in Spectral Learning”](https://proceedings.mlr.press/v54/quattoni17a.html), AISTATS 2017, PMLR 54, 1477–1485. Spectral learning needs a prefix/suffix basis for the Hankel matrix. Long-range dependencies require large bases and expensive SVD. Their maximum-bipartite-matching basis selector exploits sparse Hankel structure; the paper's nondegeneracy assumptions and sequence-function sparsity matter. This is a concrete acquisition/representation bottleneck, but does not establish that a large neural teacher fixes it.
- Quattoni and Carreras (2019), [“Interpolated Spectral NGram Language Models”](https://doi.org/10.18653/v1/P19-1594), ACL 2019, pp. 5926–5930. The authors identify two practical problems: large Hankel matrices for long context and a mismatch between spectral moment-matching loss and language-model perplexity. They combine basis selection with a WFA-derived substring-expectation model and tune interpolation weights against development perplexity. Their character-language results approach conventional n-gram models and come close to RNNs on two reported datasets. This is a useful primary baseline, not proof of general WFA efficiency.

### Existing comparisons and limits

- Quattoni and Carreras (2020), [“A comparison between CNNs and WFAs for sequence classification”](https://doi.org/10.18653/v1/2020.sustainlp-1.21), SustaiNLP, pp. 159–163. They report WFA/CNN mean accuracy of 84.1%/83.9% over five datasets (MR 77.3/76.1, SST-2 81.6/82.7, Subj 91.9/89.6, TREC 90.1/91.2, CR 79.5/79.8). The WFA uses a class-specific generative spectral model and aggregates scores over n-grams; the CNN is discriminatively trained. The paper states the comparison is “relatively unfair,” that neither model uses pretrained word embeddings, and that the linear WFA may need more states than nonlinear models. It does not report a matched end-to-end latency/memory benchmark. It is a useful feasibility result with known control gaps.
- Eyraud and Ayache (2021), [“Distillation of Weighted Automata from Recurrent Neural Networks using a Spectral Approach”](https://doi.org/10.1007/s10994-021-05948-1), *Machine Learning* 110, 1649–1672. This is a direct precedent for offline teacher queries followed by compact WFA execution and reports 62 synthetic and real tasks. Its result concerns approximation of the RNN distribution, so a new study must measure task quality and runtime of the full input-to-output path, not only agreement with the teacher.
- Weiss, Goldberg, and Yahav (2020), [“Learning Deterministic Weighted Automata with Queries and Counterexamples”](https://arxiv.org/abs/1910.13895), ICLR 2020. Their source contrasts probabilistic deterministic automata with spectrally learned nondeterministic WFAs and notes that WFA token processing uses matrix multiplications; they report cases where PDFA extraction yields better word-error metrics. This is an important architecture-level counterexample to assuming WFA deployment is automatically faster.

### Probability validity

- Bailly (2011), [“Quadratic Weighted Automata: Spectral Algorithm and Likelihood Maximization”](https://proceedings.mlr.press/v20/bailly11.html), COLT 2011, PMLR 20, 147–162. A real-valued WFA series can assign negative scores, and deciding nonnegativity is undecidable in general. The quadratic construction squares the series, yielding nonnegative scores; normalizing it as a distribution additionally requires convergence of the squared series. Bailly gives a spectral estimation route for the square-root series using empirical square-root probabilities and discusses basis completeness and likelihood refinement. This motivates a finite-sample validity check; it does not guarantee convergence or a compact useful fit for arbitrary data.
- Glaude, Enderli, and Pietquin (2015), [“Spectral learning with non negative probabilities for finite state automaton”](https://doi.org/10.1109/ASRU.2015.7404776), ASRU 2015. The paper uses nonnegative matrix factorization of Hankel blocks and nonnegative least squares to impose nonnegative parameters. NMF is nonconvex, nonunique, and generally hard; the nonnegative model can require more states than an unconstrained spectral fit. It is a relevant alternate constraint family, not an automatically scalable solution.

## Candidate data and rights

WikiText-2 is the leading candidate for the next WFA language-modeling screen because the 2019 WFA study is character-language modeling, WikiText preserves case/punctuation and provides official article-level train/validation/test splits, and the dataset authors' [release page](https://www.salesforce.com/blog/the-wikitext-long-term-dependency-language-modeling-dataset/) says it is available under CC BY-SA. The Hugging Face [dataset card](https://huggingface.co/datasets/Salesforce/wikitext) records both CC BY-SA 3.0 and GFDL and identifies the source as verified Good/Featured Wikipedia articles. Do not commit the corpus payload; pin the source version and hashes, record required attribution/share-alike terms, and publish only our code and derived metrics/predictions if rights review confirms the exact release.

Sequence-classification datasets in the 2020 WFA comparison are not automatically usable for public reproduction: the official GLUE FAQ says original task licenses govern; SST-2's current card lists an unknown license. The official TREC question-classification site provides data but no explicit reuse license in the reviewed page; its secondary Hugging Face card also says unknown. These are **not adopted** until original corpus-level rights are resolved.

The author-collaboration [spectral-learn repository](https://github.com/ICML14MoMCompare/spectral-learn) accompanies Balle, Hamilton, and Pineau's ICML 2014 methods-of-moments paper. A repository search catalog reports Apache-2.0, but the repository README has no license notice and the root `LICENSE` fetch returned 404; explicit license scope is therefore **unverified**. It includes spectral WFA code and Penn Treebank POS-tag examples, but targets Python 2.7 and old SciPy/Sppy dependencies. Do not import or redistribute that code until the license is confirmed; a clean implementation from the paper equations is an alternative. The NLP text in Penn Treebank is not selected because its redistribution terms are restrictive/unclear for this public project.

## Next experiment candidate

The strongest fit is an **attention-free character language model** on WikiText-2. Start with a reproduction of the 2019 interpolated spectral WFA plus a 5-gram/Kneser–Ney baseline. Then, only after that implementation is reproduced, register a separate representation experiment comparing a fixed character alphabet with a train-only byte-pair/subword representation while holding WFA dimension, basis-selection policy, and evaluation text fixed. Score in bits per UTF-8 byte or character to avoid tokenization-dependent perplexity comparisons. Track vocabulary/alphabet, state count, Hankel basis dimensions, model bytes, peak RSS, training and per-token inference time.

Keep hypotheses independent:

- **H1:** a learned subword representation improves held-out text quality for a fixed spectral WFA execution mechanism relative to the character representation.
- **H2:** an offline distilled WFA path, including tokenizer and output distribution, approaches a local recurrent teacher within a predeclared quality margin while lowering end-to-end inference cost.
- **H3:** WFA beats or loses to tuned small n-gram and recurrent baselines on the predeclared quality/resource frontier. A result against the teacher does not establish H3.

The risks are material: WFA transition storage scales with alphabet size and state count; BPE may shorten sequences while increasing the number of symbol matrices; long-range basis selection may dominate training; the spectral objective may misalign with perplexity; and WikiText-2 is small and Wikipedia-specific. The mechanism may be more efficient only on certain alphabets, ranks, and sequence lengths.

Before a performance run, freeze the dataset version, tokenizer and fit split, model ranks, basis-size procedure, n-gram order/smoothing, teacher size, H/T/D/C/U, statistical unit, stopping rules, and end-to-end cost boundary. R2 now has exact mechanics fixtures, a signed spectral finite-sample study with negative outputs, a square-root QWA nonconvergence study, and a direct Baum–Welch stochastic-WFA PASS on one known synthetic source. These results address finite-sample estimation under controlled conditions but say nothing about useful NLP quality. The next milestone is an attention-free character language-model comparison on a rights-cleared, pinned corpus, with the stochastic-WFA and simple n-gram baselines matched on split, byte-level scoring, hardware, and complete inference cost. A separate representation-learning and teacher-transfer study should follow only if this baseline demonstrates a useful quality/resource frontier.

## References

1. Balle et al. 2014. DOI 10.1007/s10994-013-5416-x.
2. Quattoni et al. 2017. PMLR 54, 1477–1485.
3. Quattoni & Carreras 2019. DOI 10.18653/v1/P19-1594.
4. Quattoni & Carreras 2020. DOI 10.18653/v1/2020.sustainlp-1.21.
5. Eyraud & Ayache 2021. DOI 10.1007/s10994-021-05948-1.
6. Weiss et al. 2020. arXiv:1910.13895.
7. Bailly 2011. PMLR 20, 147–162.
8. Glaude et al. 2015. DOI 10.1109/ASRU.2015.7404776.
