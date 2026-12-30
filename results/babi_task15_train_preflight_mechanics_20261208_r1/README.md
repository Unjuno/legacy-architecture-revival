# bAbI Task 15 train preflight mechanics check

Status: **MECHANICS_SMOKE_PASS; NO DATA ACCESSED.** The frozen audit parser accepts one paper-style synthetic world with four two-support queries. It emits aggregate status only and writes no raw fixture. The registered English train member, every test member, and all 10k/Hindi/shuffled variants remain unopened at this stage.

Reproduce after the source-alignment plan and parser are committed:

```bash
python -m py_compile scripts/audit_babi_task15_train.py
python scripts/audit_babi_task15_train.py --smoke
```

This check tests fixed-grammar parsing and support-path composition mechanics only. It does not validate the source archive, reproduce paper scores, establish data identity, or measure H1/H2/H3, quality, runtime, memory, or efficiency. The actual train-only audit remains a separate preregistered step.
