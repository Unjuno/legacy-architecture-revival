# WiC sense-context H1/H3 study

The preregistered CPU experiment is staged in two gates: train/dev fit, then a committed freeze gate before any test member is opened. See [the protocol](../../research/WIC_SENSE_CONTEXT_H1_H3_PREREGISTRATION_20261210.md).

- `inspect_wic_package.py` downloads the official archive and reads only ZIP central-directory metadata.
- `run_wic_study.py --self-check` runs synthetic mechanics only.
- `run_wic_study.py --stage fit --resource-lock experiments/wic_sense_context/resource_lock.json` fits A/B/F/D on train/dev and writes checkpoints outside Git under `/tmp/legacy-wic-v1/study/fit`.
- Test scoring requires an explicit committed freeze JSON authorization. Test rows, predictions, checkpoints and raw text remain outside Git.

The checked-in resource lock records the official CC BY-NC 4.0 package checksum and member inventory. No WiC rows have been published.
