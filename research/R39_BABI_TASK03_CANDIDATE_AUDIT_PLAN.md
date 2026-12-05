# R39 bAbI Task 3 train-only candidate audit

Status: **PREREGISTERED — NOT_RUN** (2026-12-05). Candidate selection follows R38's source/schema park. This is a train-only mechanics and candidate-feasibility audit, not a model experiment. The official test member is closed.

Status note after execution: the first schema-valid run found all 900 questions/support references but zero template regex matches because trailing spaces remained in tab-delimited fields. After inspecting one train question, field-level whitespace trimming was committed and the same template gate was rerun. The gate itself was not changed; this corrected parser run is an adaptive feasibility result, while the original output remains preserved. It must not be treated as a fully preregistered confirmatory result.

## Primary source and candidate rationale

Weston et al. (2015), *Towards AI-Complete Question Answering: A Set of Prerequisite Toy Tasks*, arXiv [1502.05698](https://arxiv.org/abs/1502.05698), DOI [10.48550/arXiv.1502.05698](https://doi.org/10.48550/arXiv.1502.05698). §3, p. 4 and Table 1 describe Task 3 as requiring three supporting facts; the example asks where an object was before a location after pickup/movement/drop events. Table 3, p. 7 reports 7% for the n-gram classifier, 20% for LSTM, 17–20% for early MemNN variants, and 98–100% for later adaptive/nonlinear variants. The paper notes Task 3 needs more than two hops (§5, pp. 7–8), and warns that the tasks use a small vocabulary and synthetic simulation (§4, p. 6; §6, p. 9). The paper itself cautions these tasks complement, not substitute for, real data.

The archived bAbI v1.2 source is retained with Facebook attribution under CC BY 3.0; provenance and source archive checksum are in `data/third_party/babi_v1.2/README.md`. Only `tasks_1-20_v1-2/en-valid/qa3_train.txt` may be extracted in this audit. The initial filename guess `qa3_three-supporting-facts_train.txt` was rejected by the archive API before payload access; the corrected exact path is based only on the tar member listing. No validation/test member is to be read.

## H/T/D/C/U

- **H:** The official Task 3 train member contains enough well-formed three-support event chains and question/answer targets to support an independently verifiable event-graph executor and later distinct H1/H2/H3 comparisons.
- **T:** Verify the archived source archive SHA-256. Extract only the exact English train member. Parse line-indexed fact and question records, story boundaries, answer tokens, supporting-fact IDs, and relation between support IDs and preceding facts. Report row counts, query templates, support-count distribution, unique story count, answer vocabulary, support-reference integrity, and duplicate story/query identities. Freeze parser behavior with project-authored fixtures before accessing the member.
- **D:** Candidate advances only if there are at least 200 train questions and 50 stories; ≥80% questions have exactly three support IDs; ≥95% support IDs point to earlier facts in the same story; ≥90% questions match the documented “where was [object] before [location]” form; and all question rows have one nonempty answer. This gate tests task mechanics only, not model quality. Any source-format errors are reported, never silently repaired.
- **C:** The generated task may rely on lexical/template cues, so learned representation improvements could be weak; the gold support IDs may make a high-ceiling oracle; static event facts may need state-update rather than generic path inference; train/test template distributions may differ; synthetic results may not transfer to natural data.
- **U:** No model is fit and no validation/test member is accessed. Candidate advance does not show H1, H2, H3, real-world transfer, full-path efficiency, or historical failure causes. The later experiment protocol must separately define lexical A, modern-representation B, structured/compiled C, teacher D, direct-lightweight E/F, distilled G, and diagnostic oracle O; report all path costs and use fresh multi-seed evaluation.

## Freeze and follow-up

Commit this plan and `scripts/audit_r39_babi_task03_train.py` before extraction/parsing of the train member. Preserve the exact source member with CC BY 3.0 attribution and SHA-256. If the gate fails, park Task 3 and select another candidate; do not modify the gate after viewing its train profile. If it passes, write a separate H1/H2/H3 protocol before fitting models or opening validation. A positive H1 cannot be reported as H2/H3 evidence.
