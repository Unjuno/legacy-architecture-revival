# R7 candidate audit: offline teacher for HotpotQA knowledge extraction

Reviewed: 2026-12-04. Status: **candidate/resource audit only; NOT_RUN**. No model weights, train split, or new dataset members were downloaded or scored in this audit. The one-byte ranged HTTP request used to read the model file's published total size did not retrieve model weights.

## Data provenance and prior use

The existing [HotpotQA dataset audit](R1_HOTPOTQA_DATASET_AUDIT.md) records that the official dataset homepage and repository identify the released QA data as CC BY-SA 4.0; it distinguishes data terms from Apache-2.0 code and processed-Wikipedia resources. The existing [evidence retrieval pilot](R1_HOTPOTQA_EVIDENCE_RETRIEVAL_PLAN.md) used only a pinned creator-published distractor validation Parquet artifact and evaluated supporting-document retrieval, not full QA or learned extraction. That validation has already been viewed and is not a blind holdout for the next study. Do not retrieve test labels or the full-Wikipedia processed corpus. A future H1 study could use the licensed training questions/contexts and create an article-title-grouped reserved partition before model fitting; preserve the fixed article split, no copied validation text, and no cross-group title overlap. CC BY-SA attribution/share-alike requirements apply to any adapted dataset material.

## Teacher candidate

- Candidate: Google `google/flan-t5-small`, a text-to-text instruction-tuned encoder-decoder documented for language-model and QA research.
- Official Hugging Face model API reports Apache-2.0 at immutable repository revision [`0fc9ddf78a1e988dac52e2dac162b0ede4fd74ab`](https://huggingface.co/google/flan-t5-small/tree/0fc9ddf78a1e988dac52e2dac162b0ede4fd74ab). The pinned model card explicitly states Apache 2.0 and research use. Model card: https://huggingface.co/google/flan-t5-small/blob/0fc9ddf78a1e988dac52e2dac162b0ede4fd74ab/README.md.
- The pinned `model.safetensors` artifact advertises 307,867,048 bytes (about 294 MiB); only metadata and total size were read. It is not installed in the workspace.
- Model architecture metadata: `d_model=512`, `d_ff=1024`, 8 encoder layers, 8 decoder layers, 6 attention heads, vocabulary 32,128. This is teacher-only and uses attention; no runtime-attention claim follows.
- Primary model paper: Chung et al. (2022), “Scaling Instruction-Finetuned Language Models,” arXiv:2210.11416, https://arxiv.org/abs/2210.11416. It describes FLAN instruction finetuning; it does not establish quality on our extraction task. Check the paper/model card task mixture for possible benchmark exposure before selecting a task.

## Compute and dependency check

The current executor reports Linux x86_64, 5 visible CPU cores, about 17 GiB RAM, about 28 GiB free workspace disk and working network. `torch`, `transformers`, `huggingface_hub`, and `sentence_transformers` are not installed, and no local Hugging Face model cache was found. Installing CPU PyTorch/Transformers plus a 308 MB weight file appears feasible within the visible disk/RAM budget, but inference throughput is unmeasured. No paid API, GPU, external compute or model endpoint is authorized or needed for the candidate check.

## Scientific fit and limits

A possible H1 study would hold the downstream marker-passing ranker/search fixed and compare (A) a compact lexical/hand-authored representation, (B) triples extracted offline by the pinned teacher, and (O) gold support structure as a diagnostic. Primary outcome must be answer/support retrieval quality on article-grouped held-out HotpotQA training examples. H1 concerns representation change only; it does not itself establish deployment efficiency or H2. Every parser/extraction step used to process a new question/context must be included in the operational path when evaluating H2.

The teacher is much smaller than frontier models and may omit or hallucinate relations. The same model cannot be treated as a strong accuracy ceiling without an adequacy check. Its broad pretraining and instruction-tuning corpus may contain Wikipedia or HotpotQA-like material; check the training details and report possible benchmark contamination. The previously viewed validation retrieval pilot must not be reused as confirmatory data. Use the same teacher prompt/revision for the pre-registered run; do not tune against any reserved article group.

### Contamination-source check (2026-12-04)

The primary FLAN paper (Chung et al., arXiv:2210.11416, §2.1, p. 3) says its 1,836-task instruction mixture combines Muffin, T0-SF, NIV2 and CoT; Appendix Table 24 lists source collections and QA datasets. A text search of the paper does not find the string “HotpotQA”, but the paper does not publish a complete example-level manifest in this source and absence of that string is not evidence that HotpotQA or related Wikipedia QA examples were excluded. The model card does not give a complete sample-level training manifest either. Therefore HotpotQA cannot be treated as a contamination-free confirmatory task for this teacher. This audit does not claim confirmed HotpotQA exposure; the status is **UNRESOLVED / material risk**. A future real-data transfer claim needs a teacher and data provenance that permit a stronger overlap audit. The current next H1 protocol uses newly generated nonce-entity records and held-out surface templates so exact benchmark-instance leakage is not possible; its synthetic scope must remain explicit.

## Decision

**Conditional candidate** for an offline extraction feasibility/H1 study, not yet an adequate teacher or an H2 path. HotpotQA is unsuitable as a contamination-free confirmatory set for this teacher absent a better training-data audit. A bounded synthetic H1 study with newly generated nonce entities and held-out templates may test the mechanism/representation separation, but cannot establish external-task generalization or historical failure causes. Before downloading model weights, preregister extraction prompts, parser A, fixed downstream mechanism, O diagnostic, adequacy criterion, full-path costs, seeds and uncertainty method. If the model cannot meet the frozen extraction-quality gate, report FAIL/UNCERTAIN and choose a new candidate. The bAbI Task 19 test set remains unopened; its source archive is separately rights-cleared but its current parser baseline is at ceiling on the viewed validation task.
