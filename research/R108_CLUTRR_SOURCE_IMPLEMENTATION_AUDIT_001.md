# R108 implementation audit 001: CLUTRR is not an active experiment candidate

Date: 2026-12-08. Status: **source/code-only audit; candidate parked; no external data accessed and no experiment run.** This note supersedes the conditional-next-step language in the R108 draft. It does not supersede the historical R37 audit; it supplements it with generator implementation findings.

## H / T / D / C / U

- **H:** The pinned generator can support a cleanly specified story-to-relation intervention only if its source assets, label provenance, train/evaluation split unit, and allowed input fields are all defensible. Existing evidence suggests this is not presently true under the repository's public-research policy.
- **T:** Inspect pinned public implementation code and compare its asset/license/task path to R37. No template archive, pre-generated examples, generated story, or model was accessed.
- **D:** Continue R108 only if a future source/rights packet independently resolves R37's CC BY-NC constraint, external template availability/terms, and the data/label provenance. Otherwise keep it parked. No performance or efficiency decision is made here.
- **C:** A separately licensed clean-room task authored without CLUTRR code, text, templates, or assets could be a different candidate, but it would need its own task rationale and validation; calling it CLUTRR would be misleading.
- **U:** No live request was made for the remote archive. This audit verifies pinned code behavior, not current availability or permission for external files. No paraphrase quality, model accuracy, runtime, memory, H1/H2/H3 or historical-cause claim is tested.

## Source and implementation findings

The pinned source revision remains `d045fae289d3746503677ceed7631c999202501e`. In addition to the repository license and unresolved `cleaned_placeholders.zip` terms already recorded by [R37](../results/clutrr_candidate_audit_20261205_r1/README.md), the code path has several experiment-design consequences:

- `clutrr/main.py` downloads `cleaned_placeholders.zip` in `setup()` when the file is absent, then checks the hard-coded SHA-256 before extracting it. A normal generator invocation therefore has a remote-asset side effect; no invocation was performed.
- `clutrr/generator.py` selects MTurk or synthetic story templating from `use_mturk_template`. Synthetic mode derives text patterns from the relation store and rejects composition lengths above one. MTurk mode rejects combinations above three. Thus built-in synthetic templates do not provide the paraphrase diversity motivating the R108 hypothesis.
- If `template_split` is disabled, the generator loads the same template JSON as both train and test. If enabled, it loads separate train/test files, but this alone does not establish independent paraphrase lineage or source-disjointness.
- The generator constructs a row with `story`, query fields, target fields, `proof_state`, `f_comb`, `story_edges`, `edge_types`, `query_edge`, `genders`, `node_mapping`, and `task_split`. A model input contract would have to explicitly exclude target/proof/edge/pattern metadata; otherwise evaluation could leak the answer or the symbolic proof.
- `RelationBuilder` applies symmetry, inverse/equivalence, and sparse composition rules while constructing the family graph. The rules are generator semantics; using them as a hidden label oracle would make the evaluation oracle dependent on the same source implementation. A future independent oracle would need a separately specified bounded algebra and independently authored tests.

Pinned SHA-256 of inspected code: `clutrr/main.py` `67d49a9c72d774413b5fee3a75b6582bebd8bc3d1de8d51ab19ce37abe92c589`; `clutrr/generator.py` `fea26e498f1f826fe4559260e3794ea55ddef0489e26e6a8dae70c885e8627c6`; `clutrr/relations/builder.py` `285bc24a784050384266de4452905fa332e33864f689f42a5c826c65cb1e7446`; `clutrr/relations/puzzle.py` `70cd587c41b61b726d00086db89e86bc755d5c779617fad56ee97bff705dc7d2`; `clutrr/relations/templator.py` `892b49b8ddca4b49545239b8cf16c3bdfdd9b7e4a1abe04befafef5891f29ac6`; `clutrr/store/store.py` `6e4a50c08ff92de9f3d2bebc13178ca564f0e8d0ec2afe219b10b17e06b9857b`.

## Disposition

R37 already parked CLUTRR because its official CC BY-NC 4.0 terms conflict with the project's unresolved publication/license policy and the linked paraphrase asset returned 404 at the time of that audit. The R108 draft did not establish a new source, rights grant, or independent template lineage. Its “freshly generated family graphs” wording is insufficient to bypass the source-policy issue because the candidate still depends on CLUTRR's rules/templates and its generator attempts to retrieve the remote archive. Therefore R108 is now **`PARKED_DUPLICATIVE_SOURCE_RIGHTS_AND_ASSET_PROVENANCE`**, not a registered or active experiment. No experiment was run and H1/H2/H3 remain `NOT_RUN`.

Next action: continue on a distinct source/task with explicit shareable rights and human-checkable labels, or separately design a genuinely clean-room synthetic study without CLUTRR-derived assets and with a documented reason it can test representation headroom beyond a competent symbolic parser. Do not treat such a study as CLUTRR evidence.
