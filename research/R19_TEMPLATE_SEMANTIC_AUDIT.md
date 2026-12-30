# R19 template semantic review

Reviewed before R19 input generation on 2026-12-05. The exact 64 project-authored examples are registered in [`R19_FAUSTUS_MINILM_H1_PLAN.md`](R19_FAUSTUS_MINILM_H1_PLAN.md) and machine-extracted into [`template_manifest_v1.json`](../experiments/faustus_r19/template_manifest_v1.json). They are synthetic prompts, not source quotations or human-authored corpus text.

## Intended typed-edge interpretation

The fixed contract is source/ARG1 → target/ARG2. In this task, the eight labels mean:

| Link | Intended statement meaning | Direction reviewed |
|---|---|---|
| I | ARG1 is an instance/member/example of class ARG2 | individual → class |
| D | ARG1 is narrower/subordinate/specialized relative to ARG2 | subclass → superclass |
| S | ARG1 declares or carries a named slot/property ARG2 | concept → slot |
| C | ARG1 restricts admissible values/fillers to type ARG2 | slot → allowed type |
| F | ARG1 contains or takes filler/value ARG2 | slot → filler |
| V | ARG1 is interpreted/viewed under viewpoint ARG2 | object/concept → view |
| = | ARG1 and ARG2 denote the same referent | symmetric identity, serialized in supplied order |
| # | ARG1 and ARG2 denote distinct referents | symmetric non-identity, serialized in supplied order |

Every sentence is intended to state only its registered primitive relation. Slots, types, views, and filler objects are abstract unique identifiers; no external ontology or natural-language data is used. Subject and object detection are deliberately supplied to isolate relation-label representation. These conventions operationalize Table 1 for the experiment and do not claim that every phrase is an example from Norvig (1989).

## Ambiguity review

The highest confusion risk is **C versus F**: both discuss slot values. C templates explicitly name an admissible type, restriction, domain, or condition; F templates state a current/actual content object or stored value. A mistaken C/F distinction can alter the Figure-8 path and therefore query output. The second risk is **I versus D**: I describes an individual as an instance, while D describes a type's taxonomic relation to a broader type. `=` and `#` use explicit identity versus separation language. The validation and test results must include per-label matrices and graph-level consequences; no sentence should be relabeled after viewing validation.

## Mechanical audit boundary

`python scripts/audit_r19_templates.py` extracts the table, checks each label has eight unique full-sentence forms, checks one source and one target placeholder with source first, and checks exact phrase/sentence overlap against the R1 cue bank and R18 templates. This is a consistency audit, not independent human annotation or proof that a pretrained model cannot recognize a semantic relation from prior knowledge. If a template is found directionally or semantically defective after data generation, preserve the resulting attempt; do not patch labels or rerun on its test split.
