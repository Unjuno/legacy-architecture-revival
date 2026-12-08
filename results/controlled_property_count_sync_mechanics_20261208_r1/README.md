# Controlled property-inheritance registered-count sync r1

**Status: `PASS_MECHANICS_ONLY`.** The machine-readable generator configuration now matches the already frozen Amendments 003/005: 2,000 train, 200 development and 500 confirmation worlds per seed, split evenly across two graph scales. Five registered seeds remain unchanged.

Reproduce the config-only check:

```sh
python scripts/mechanics_controlled_property_registered_counts.py
```

The independent generator/auditor mechanics verifier was also rerun after the spec edit using tiny temporary count overrides. No registered-seed worlds were generated, no labels were evaluated, and confirmation generation remains explicitly disabled.

See [Amendment 014](../../../research/CONTROLLED_PROPERTY_INHERITANCE_AMENDMENT_014.md). This corrects configuration drift; it is not an experiment or architecture result.
