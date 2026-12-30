# FAUSTUS agenda singleton View repair guard — 2026-12-06

Status: **IMPLEMENTATION DEFECT FIXED / TARGETED MECHANICS VERIFIER PASS**.

## H / T / D / C / U

- **H:** In the partial Norvig-inspired agenda policy, every `View Application` accepted by the built-in agenda must be marked by the caller as rectifying the initiating violation, whether it is a singleton or competes with alternatives.
- **T:** Correct the singleton path in `evaluate_agenda` and extend the existing hand-authored agenda-wiring fixture with (i) a non-repairing singleton, (ii) a repairing singleton, and (iii) a competition where a more-specific non-repairing view competes with a less-specific repairing view.
- **D:** The non-repairing singleton is `REJECTED`; the repairing singleton is `ACCEPTED`; in the competition, the non-repairing candidate is `REJECTED` and the repairing candidate is `ACCEPTED` despite lower specificity. The existing marker/Table-3 wiring fixtures also pass.
- **C:** This applies the repository's explicit policy contract that repair eligibility precedes specificity selection. The caller supplies `rectifies_violation`; this fixture does not verify whether the label is semantically correct.
- **U:** Hand-authored agenda inputs only. It is not a full KODIAK/FAUSTUS reproduction, does not establish natural-language correctness, and has no H1/H2/H3, cost, or historical-cause result.

## Finding and correction

The PR review found that the competition branch enforced `rectifies_violation=False`, while the singleton `simple()` path accepted any otherwise valid candidate. The code now applies the same precondition in `simple()`. This closes the inconsistent singleton case without changing the existing view-specificity ranking among eligible candidates. The optional stateful callback adapter remains caller-defined by design and is outside this correction.

## Verification

Commands:

```bash
python scripts/verify_faustus_agenda_wiring.py
python scripts/verify_faustus_agenda.py
python scripts/verify_faustus_agenda_state.py
```

All three pass. The focused output is `verification.txt`; the existing policy and callback-adapter regression outputs are `agenda_policy.txt` and `agenda_state.txt`.

Code SHA-256 values:

- `experiments/faustus_minimal/agenda.py`: `9e1c80a237d5bbb2a1428ed0e09914d861da72223f3717aa260e6d9b9a963be5`
- `scripts/verify_faustus_agenda_wiring.py`: `8ea5b988250a4c49790e9395734a2e999954902574aba8f327299701840aa593`

This fixture uses no external data and generates no benchmark rows. The source-conditioned policy is documented in [`experiments/faustus_minimal/AGENDA.md`](../../experiments/faustus_minimal/AGENDA.md).
