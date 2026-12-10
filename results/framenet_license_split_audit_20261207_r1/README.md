# FrameNet license and split metadata audit

Date: 2026-12-07. Status: **metadata and public-site-code audit only; no corpus data or examples accessed.** This is an additive R88 audit, not an experiment.

## Finding

FrameNet remains **PARKED_PENDING_UPSTREAM_TERMS_AND_SPLIT_VALIDATION**. Berkeley's current public app provides a FrameNet Data Licensing Request at <https://framenet.icsi.berkeley.edu/data-request>. The app code shows a request form requiring identity/institution/research information, a token-mediated download flow for `framenet_v17.zip`, and a Terms view that currently says the terms information will go there (TODO). We did not submit the form, contact the project, obtain a token, or invoke the protected download route. The site therefore does not currently document the reuse, redistribution, commercial-use, or derivative-output conditions needed for this public reproducibility project.

Third-party metadata conflicts: NLTK's current [package index](https://github.com/nltk/nltk_data/blob/gh-pages/index.xml) labels `framenet_v17` “Creative Commons Attribution 3.0 Unported License”; a public [Hugging Face mirror](https://huggingface.co/datasets/liyucheng/FrameNet_v17) declares `cc-by-2.0`. NLTK's own [license summary](https://github.com/nltk/nltk_data/blob/gh-pages/DATASET-LICENSES.md) says it is a convenience summary, not legal advice, and asks users to verify with the source. These declarations disagree and neither is an upstream Berkeley grant. The mirror has visible `fulltext.train`, `dev`, and `test` CoNLL filenames. Metadata alone does not verify that those sets are document-disjoint, that its files are authorized derivatives of FrameNet 1.7, or that they reproduce the paper's evaluation setup.

FrameNetBrasil candidates are also not adopted: FM30K and FramedNews metadata declare CC BY-NC 4.0; FM30K is access-gated and uses image/caption/visual-entity tasks, while FramedNews is multimodal and not a direct text-to-frame/role parsing benchmark. Frame2's metadata license is only `cc`, which is insufficiently specific; the reviewed FrameNetBrasil repositories include access-gated releases. No repository README/data payloads were fetched.

## Reproduction and evidence boundary

Run:

```bash
python scripts/audit_framenet_source_metadata.py --output /tmp/framenet_metadata.json
```

The script fetches only public app HTML/JS, NLTK license/index metadata, and Hugging Face repo/card/tree metadata. It never submits a data request, follows a file-resolve URL, or accesses a dataset payload. `metadata.json` captures the observed app text indicators, third-party license fields, pinned repository revisions, and the FrameNet mirror's file names, sizes, and object IDs. The Hugging Face API's displayed `cc-by-2.0` card field is not independently license-verified. `SHA256SUMS` covers the output and script copy used for this run.

Primary task source remains Garat, Moncecchi & Wonsever (2025), [arXiv:2507.23082v1](https://arxiv.org/abs/2507.23082). Its frame/target/role annotations could support a broader text-to-typed-graph study, but this is not full FAUSTUS View Application. No H1, H2, H3 hypothesis or performance result was run here.
