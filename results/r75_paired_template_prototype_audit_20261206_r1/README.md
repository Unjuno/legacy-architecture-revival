# R75 paired wording probes — design audit r1

Status: **DESIGN DIAGNOSTIC ONLY; NOT A TEMPLATE REVIEW PASS**. The eight pairs (four C/F and four I/D) plus two S controls are wording prototypes. No entity substitution, corpus rows, training, predictions, or evaluation data were produced.

The data-free token diagnostic found zero exact old R1 cue substring hits after revising two prototypes. Pairwise word-set Jaccard is 0.27–0.60 for C/F and 0.30–0.57 for I/D. This describes surface overlap only; it is not a classifier score or a measure of semantic difficulty.

Project-author review of truth conditions:

- **C/F:** C uses universal/modal wording for all admissible fillers; F uses a definite recorded/stored value. The definite descriptions presuppose that a value exists. That is consistent with F's actual-value edge, but the synthetic story generator must create those values and verify no extra edges are implied. `cf_04` (“Whatever fills…”) should be checked for naturalness and universal scope.
- **I/D:** I explicitly types `{a}` as an individual; D types it as a class and places it beneath `{b}`. In `id_04`, containment is metaphorical for class inclusion and may need clearer wording.
- **S:** The two controls assert a declared slot and do not state its value or range.

This is one project author's provisional semantic inspection, not independent adjudication. All ten forms remain unapproved. If the full 140-form design cannot be reviewed independently, record that limitation or stop this benchmark before data generation.

Reproduce:

```bash
python scripts/audit_faustus_r75_paired_prototypes.py
```
