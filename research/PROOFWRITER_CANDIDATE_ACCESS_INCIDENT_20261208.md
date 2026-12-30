# ProofWriter candidate access incident (2026-12-08)

Status: **QUARANTINED; NO CANDIDATE AUDIT OR EXPERIMENT; DO NOT USE ACCESSED BYTES.** While checking the official dataset page's terms and metadata, an HTTP request to `https://allenai.org/data/proofwriter` followed a redirect to the dataset ZIP itself. This exceeded the intended metadata-only scope and bypassed the pre-access protocol required for any new candidate.

## What happened

- Requested URL: `https://allenai.org/data/proofwriter`.
- Final URL: `https://aristo-data-public.s3.amazonaws.com/proofwriter/proofwriter-dataset-V2020.12.3.zip`.
- Response: HTTP 200, `application/zip`, declared size 214,185,889 bytes.
- The one-off Python request read 200,000 response bytes into process memory and printed the beginning of the response; it did not write a local file, extract an archive member, decode a record, or run a dataset parser/model. The observed bytes included ZIP path headers (including a `meta-train.jsonl` filename) and compressed archive stream. No question, label, proof, or row was decoded or used; a split-like filename was visible in archive metadata.
- A SHA-256 was computed over that 200,000-byte prefix in memory: `4f323eb1f2f2c0d076d87abee383e746dd4065141744b337ee608ae99cae027f`. This is a prefix fingerprint only, not the dataset's full-file hash. No payload file or prefix was persisted.

This report preserves the access event, not the data. The retrieved bytes have not been copied into the repository or used to plan, fit, tune, or score anything. The filename exposure is disclosed here; no split membership was inferred beyond that path text.

## Source facts known before and after the incident

The primary paper is Tafjord, Dalvi Mishra, and Clark, “ProofWriter: Generating Implications, Proofs, and Abductive Statements over Natural Language,” *Findings of ACL-IJCNLP 2021*, DOI [10.18653/v1/2021.findings-acl.317](https://doi.org/10.18653/v1/2021.findings-acl.317), arXiv [2012.13048](https://arxiv.org/abs/2012.13048). It describes Datalog-style reasoning, answer-plus-proof generation, exhaustive all-proof annotations, and iterative one-step inference; D0/D1/D2/D3/D5 each have 100,000 questions with train/dev/test splits, while ParaRules and hand-authored Birds-Electricity provide distinct generalization settings. This task fit is promising for bounded multi-step reasoning but generated English is templated and the paper reports substantial variation by depth and transfer setting.

The official [AllenAI RuleTaker repository](https://github.com/allenai/ruletaker) displays an Apache-2.0 **code** license. Its README points to a separate dataset download, but the inspected repository text does not itself establish a dataset-specific license for that archive. A third-party search result asserts CC BY 4.0, but this is not treated as authoritative. The arXiv paper's distribution license also does not license the dataset. Dataset-specific terms therefore remain unresolved.

## Decision and safeguards

- Candidate status: `QUARANTINED_PENDING_ACCESS_REVIEW`.
- Study status: `NOT_RUN`; there is no preregistration, payload audit, model run, or research result.
- Do not make further requests to the dataset URL or use/recover the in-memory prefix. Do not claim the candidate's data license from the code license, paper, or third-party statement.
- Before reopening, write a reviewed data-access protocol binding exact source/version, dataset-specific terms, split policy and contamination boundary; use an HTTP operation that does not follow redirects to large payloads while checking metadata; verify response type and final host before any permitted body read. Separate permission to inspect from permission to redistribute.
- Since some bytes were read unintentionally, preserve this incident and disclose it in subsequent candidate reports. Never use accessed content as evidence or silently treat the access as an approved preflight.

## H/T/D/C/U

- **H:** ProofWriter's task design may fit a future FAUSTUS-like structured proof study, but no claim about its data or feasibility is tested here.
- **T:** Source literature/repository search followed by one accidental HTTP redirect and a 200,000-byte in-memory read; no decompression, record parsing, or model operation.
- **D:** No pass/fail on benchmark feasibility. Quarantine the lead and require a new reviewed pre-access protocol before any further access.
- **C:** The redirect behavior and disputed dataset-license provenance may reflect hosting/documentation choices; they do not establish a defect in the dataset itself.
- **U:** Dataset contents, full archive integrity, exact artifact license, source lineages, split independence, annotation quality, proof coverage, and executor compatibility remain unknown. The partial response fingerprint is not a usable data artifact.
