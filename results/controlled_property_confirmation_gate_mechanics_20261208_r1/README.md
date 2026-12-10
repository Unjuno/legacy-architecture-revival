# Lane-specific confirmation gate mechanics, r1

Date: 2026-12-08. Status: **PASS_MECHANICS_ONLY**.

This checks a pure gate policy using synthetic inputs. H1 B adequacy failure leaves H2/H3 eligible; H2 D teacher failure leaves H1/H3 eligible; H3's deliberately poor development accuracy does not trigger an unregistered outcome-based stop; global audit/replay/source failure blocks every lane; and failed H3 timing coverage blocks H3 alone. H1/H2 preserve the frozen ≥95% mean and ≥90% per-seed thresholds.

This is policy mechanics only. No data or model outcomes were read; confirmation data remain ungenerated. The policy must be consumed by the independent finalizer after production development replay and before confirmation generation.

Reproduce:

```bash
python -m py_compile experiments/controlled_property_inheritance/confirmation_eligibility.py scripts/mechanics_controlled_property_confirmation_gates.py
python scripts/mechanics_controlled_property_confirmation_gates.py
```
