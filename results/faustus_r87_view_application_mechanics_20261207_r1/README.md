# R87 data-free View Application mechanics audit

Status: **PASS for the enumerated finite fixtures only; no H1/H2/H3 result.**

The runner was compared with a separately coded direct regex-path oracle and recursive type-ancestor evaluator on 11 typed-graph cases, plus verifier integrity diagnostics. All path candidate sets and final statuses matched. Coverage includes no violation, a single repair, a path-valid nonrepair, a repair plus nonrepair, strict specificity, incomparable tie/defer, `D*` depths 0–3, inverse `C`, wrong-direction `V`, a dead end, a cycle, same-origin collision exclusion, and rejection of a deliberately corrupted decision.

A diagnostic comparing the pre-existing partial DFA helper found it returns one candidate for the two-view specificity fixture where exhaustive regex enumeration finds two. R87's new runner preserves the traversed `V` edge in its visited key and returns both. This is a finite implementation-coverage observation, not evidence about Norvig's complete FAUSTUS/KODIAK implementation or historical performance. The pre-existing helper was left unchanged to preserve all earlier result reproduction.

Reproduce from the repository root:

```bash
python scripts/verify_r87_view_application_mechanics.py
```

The exact output and environment inventory are saved beside this report. SHA-256 values cover these outputs and the source files used. No benchmark rows, language templates, model outputs, or data-generation code were created or run. No model was loaded, no network was used, and no paid service or external compute was used.
