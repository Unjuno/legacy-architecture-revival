# Frame-semantic corpus candidate audit

Status: **metadata and paper audit only; no benchmark data payload accessed or used.** This archive supports the successor-candidate review after the R87 controlled-language H1 design was rejected before data generation.

The primary FrameBench paper is Yano and Sasano (2026), Findings of EMNLP 2026, DOI 10.18653/2026.findings-emnlp.2012, arXiv 2609.03370v1. It reports 731 English items (599 in its high-quality filtered set), with question/sentence pairs and human answer/quality checks. It measures contextual frame discrimination rather than explicit typed links or View Application repairs. The English Hugging Face metadata has no license declaration, and the GitHub API reports no recognized repository license, so no English dataset payload was downloaded or inspected. The Japanese card declares Apache-2.0 and lists 549 items, but its metadata still exposes only question/sentence and annotator-judgment fields, not a semantic graph.

The FrameNet FSP paper by Garat et al. (2025), arXiv 2507.23082v1, uses FrameNet frame/target/role annotations and describes 150 prompt examples plus 100 evaluation examples (a separate 400-example Killing-frame setup for one experiment). It is more promising for a text-to-frame/role graph task, but corpus reuse rights and split leakage remain unresolved. No FrameNet source files or example rows were fetched.

Decision: park English FrameBench for license and target mismatch; keep Japanese FrameBench only as a possible contextual-semantic stress set; advance FrameNet FSP to **license/split audit only**. This is not a benchmark result. R87 H1/H2/H3 remain `NOT_RUN`.

Reproduce the metadata fetch (no dataset files):

```bash
python scripts/audit_framebench_metadata.py --output /tmp/framebench_metadata.json
```

The exact repository/card metadata response subset is saved in `metadata.json`; `SHA256SUMS` covers it and the fetch script's source copy. Links: [FrameBench paper](https://doi.org/10.18653/2026.findings-emnlp.2012), [FrameBench repository](https://github.com/SasanoLab/FrameBench), [English card](https://huggingface.co/datasets/cl-nagoya/FrameBench), [Japanese card](https://huggingface.co/datasets/cl-nagoya/jFrameBench), and [FrameNet FSP paper](https://arxiv.org/abs/2507.23082).
