# R75 paired wording probes — design audit r2

Status: **DESIGN DIAGNOSTIC ONLY; NOT A TEMPLATE REVIEW PASS**. This audit follows two wording edits prompted by the project-author semantic review. It covers eight C/F and I/D pairs plus two S controls. No entity substitution, corpus rows, training, predictions, or evaluation data were produced.

The data-free token diagnostic found zero exact prior R1 cue-string hits. Pairwise word-set Jaccard is 0.25–0.60 for C/F and 0.23–0.57 for I/D. The changed wording affected `cf_04` (made the actual recorded filler explicit) and `id_01` (replaced awkward “included beneath” with class-hierarchy wording). The metric describes surface overlap only; it is not a classifier score or semantic measure.

The project-author sentence-by-sentence review and remaining concerns are in [R75 prototype semantic review](../../research/R75_PROTOTYPE_SEMANTIC_REVIEW.md). Independent native-speaker review is outstanding. These probes are not accepted templates and do not authorize corpus generation.

Reproduce:

```bash
python scripts/audit_faustus_r75_paired_prototypes.py
```
