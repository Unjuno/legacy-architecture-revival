# R23 position-bound HDC

Protocol: [`research/R23_FEWREL_POSITIONAL_HDC_PLAN.md`](../../research/R23_FEWREL_POSITIONAL_HDC_PLAN.md). It tests a fresh position/role-bound VSA sentence representation with fixed prototype memory on FewRel training examples only. R22's 885 episode source IDs are excluded. Validation and hidden test remain closed.

The R22 training file has already been pinned and hash-verified at `/tmp/fewrel_train_wiki.json`; R23 reads only this file. Never download or open FewRel validation/test for this cycle. Exclude all R22 source instance IDs. The original FewRel data are CC BY-SA 4.0; do not commit sentence payloads. The runner and independent verifier must be committed before execution.


Reproduction commands after all R23 sources are committed:

```bash
python experiments/r23_fewrel_position_hdc/runner.py --data /tmp/fewrel_train_wiki.json --output results/fewrel_positional_hdc_20261205_r1/train_only.json
python scripts/verify_r23_fewrel_position_hdc.py --data /tmp/fewrel_train_wiki.json --archive results/fewrel_positional_hdc_20261205_r1/train_only.json --report results/fewrel_positional_hdc_20261205_r1/independent_audit.json
```
