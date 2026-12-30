# LARS-VSA candidate screen — attempt001

Status: **PARK_AS_EXECUTOR; REPRESENTATION REFERENCE.** Paper-text screen only. No code, payload, weights, or experiment was run. This attempt records source claims and our scope decision; it is not a reproduced result.

## H / T / D / C / U

- **H:** LARS-VSA might provide a useful lightweight executor for the project if its high-dimensional operator can run without attention or a large neural inference path.
- **T:** Read the primary paper's abstract, Sections 1–7, Algorithm 1, Figure 12, and Appendix A.1–A.3; classify its learned and runtime components against the project's full-path rule.
- **D:** **PARK_AS_EXECUTOR.** The paper explicitly contains learned bipolar projections/symbol vectors, softmax, and self-attention decoders for sequence-to-sequence tasks. The reported elementary-score and selected memory comparisons do not demonstrate an attention-free, matched end-to-end executor. It does not evaluate a classical fixed executor or historical failure causes.
- **C:** A restricted LARS-VSA-derived representational module might still be useful if separated from training and paired with a new fixed executor. Such a system would be a new design, not a result established by this paper.
- **U:** No source code or model was inspected; no benchmark or hardware setup was reproduced. The paper's 25× elementary operation latency and 3×–17× selected memory comparisons are author-reported and scoped to the paper's stated comparisons. The retrieved paper text does not provide a matched full input-to-output attention-free benchmark.

## Primary source

Mejri, Mohamed; Amarnath, Chandramouli; Chatterjee, Abhijit. “LARS-VSA: A Vector Symbolic Architecture For Learning with Abstract Rules.” arXiv:2405.14436v1, 2024-05-23. https://arxiv.org/abs/2405.14436. Relevant locations: §§1–2 (motivation/contributions), §§4–6 and Algorithm 1 (method), §7.3 and Figure 12 (math-task comparison and reported efficiency), Appendix A.1 (hardware), A.3 (sequence decoder and training setup).

No DOI was identified in the paper record. No H1/H2/H3 result, efficiency result for this project, or historical-cause evidence follows. Overall objective remains **ACTIVE / NOT COMPLETE**.
