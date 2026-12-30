# LARS-VSA candidate screen (2026-12-26)

Status: **PARK_AS_EXECUTOR; REPRESENTATION METHOD MAY INFORM FUTURE WORK.** This is a paper-only screen. No author code, datasets, model weights, or benchmark payloads were fetched or run.

## Primary source and original aim

Mejri, Amarnath, and Chatterjee, “LARS-VSA: A Vector Symbolic Architecture For Learning with Abstract Rules,” arXiv:2405.14436v1 (2024-05-23), https://arxiv.org/abs/2405.14436. The paper proposes a high-dimensional relational bottleneck for learning abstract rules from limited examples. It claims lower operation cost for hyperdimensional symbolic attention and compares its learned architecture with Abstractor, Transformer, CoRelNet, PrediNet, and MLP baselines. The authors link code at https://github.com/mmejri3/LARS-VSA (paper appendix, “Code and Reproducibility”).

## Mechanism and evidence in the paper

The method projects each object into a learned bipolar hypervector, builds a pairwise relational score using bundling and cosine similarity to a local context, applies softmax-weighted aggregation, binds the result with learned symbol hypervectors, then uses batch normalization, summation across heads, and global average pooling (Secs. 4–6, Algorithm 1). Its binarized cosine identity rewrites a score using Boolean AND and zero-norm counts (Sec. 5, Eq. 5). Thus the proposed operator is compactly described, but the paper’s full learner is not a fixed classical executor with a separately prepared representation.

The evaluated system remains trainable neural machinery: learned projection matrices and symbols, softmax, batch normalization, task heads, and, for sequence-to-sequence cases, a decoder with self-attention (Secs. 6–7; Appendix A.3). The math tasks use 2 million training examples per task; the object-sorting and discriminative studies use their own generated/specified datasets. The paper reports up to 25x faster elementary binarized attention scores and 3x–17x memory efficiency in selected encoder-decoder comparisons (Sec. 7.3, Fig. 12). Those are author-reported operation/model comparisons. The retrieved text does not establish matched end-to-end inference on a common hardware/backend with full input encoding and output decoding costs, nor an attention-free serving path.

## Fit against this project

| Criterion | Finding |
|---|---|
| Simple, potentially parallel primitive | Yes: bipolar binding/bundling and bitwise score calculation. |
| Representation/executor separation | Partial: high-dimensional symbolic representations are explicit, but projections, attention, symbols, and downstream decoder are trained as one architecture. |
| Historical underperformance explained by representation limits | Not addressed; this is a modern architecture proposal, not a causal re-evaluation of a failed classical system. |
| Potential efficiency evidence | Promising primitive-level result, but not yet comparable to this project’s full-path efficiency criterion. |
| Runtime without attention/large networks | No for the full reported system: it explicitly introduces HDSymbolicAttention and retains self-attention decoders on sequence-generation tasks. |
| Distinct from existing project evidence | Low as an HDC executor candidate: existing HDC/H3 work already covers fixed symbolic representation and matched implementation regimes. It may motivate representation constructions, but repeating its architecture benchmark would not resolve the open text/knowledge acquisition gap. |

## Decision and next action

Do not promote LARS-VSA as a revived classical executor or as evidence for the project’s attention-free target. Keep it as a modern representation-learning comparator/reference. A future source/code audit is warranted only if a specific frozen submodule can be isolated and tested under a new task where its representation construction is offline and the serving executor contains no softmax attention or large neural encoder/decoder. Any such study must count conversion, lookup, decoding, hardware, and complete inference path costs. No H1, H2, H3, or historical-cause status changes from this screen.

## Evidence boundary

This screen relies on the primary paper’s abstract, Sections 1–7, Algorithm 1, Figure 12, and Appendix A.1–A.3 as surfaced through the paper text. Quantitative speed and memory figures above are explicitly attributed to the authors and were not reproduced here. No DOI was identified in the paper record; arXiv identifier and version are recorded instead. Overall objective remains **ACTIVE / NOT COMPLETE**.
