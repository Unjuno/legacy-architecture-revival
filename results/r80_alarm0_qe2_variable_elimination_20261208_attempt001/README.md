# R80 ALARM/alarm0 QE2 independent inference check — attempt 001

**Status:** `EXPLORATORY_REPLAY_CONFIRMED`; the candidate-source posterior and stored fit ProbLog execution agree, but the official gold answer remains unexplained. This does not resolve BNMA-to-QUITE source identity.

## Question and method

QE index 2 asks `P(PRESS=LOW | VENTMACH=NORMAL)`. The archived official answer is `0.2486338`. The BNMA record-79 candidate and the archived fit ProbLog target both previously yielded about `0.246688832`. This attempt independently checks the candidate using float64 factor multiplication, evidence restriction, and variable elimination, rather than full-joint enumeration.

The exact source asset is identified by SHA-256 `20fee777c7679b74ee77e37bafd677d2da621b0bae476296e4e5b15f338b6f94`; the script fails closed on any other asset. It uses the same DNE parser as the candidate audit, but a separate inference implementation. Evidence mass is `0.8380000000000001`; posterior is `0.24668883199999997`; candidate minus archived gold is `-0.001944968000000013`. This agrees with the prior full enumeration and fit ProbLog execution to floating-point precision.

## H/T/D/C/U

- **H:** Independent factor elimination over the candidate DNE reproduces the candidate posterior previously obtained by full enumeration and the fit ProbLog target execution.
- **T:** Restrict `VENTMACH=NORMAL`, eliminate all non-query nodes, and normalize the remaining `PRESS` factor.
- **D:** PASS if posterior agrees with both prior methods within absolute tolerance `1e-12`; otherwise FAIL.
- **C:** A shared parser or mistaken source mapping could still affect both candidate-source routes; this check cannot establish the gold label's provenance or correctness.
- **U:** Source identity is unconfirmed; reason for the remaining official-label difference is unknown. No fit/test partition changes or target edits were made.

## Reproduction

```bash
python scripts/verify_alarm0_qe2_by_variable_elimination.py \
  --dne-file /path/to/bnma_alarm79.dne \
  --output /tmp/alarm0_qe2_ve.json
```

The raw DNE is not redistributed. Its hash, source, and license are recorded in [candidate structural audit attempt 001](../r80_alarm0_bnma_candidate_20261208_attempt001/README.md). Python 3.12.14, NumPy float64; CPU only. This is an integrity diagnostic, not an architecture benchmark, H1/H2/H3 result, or explanation of a historical failure.
