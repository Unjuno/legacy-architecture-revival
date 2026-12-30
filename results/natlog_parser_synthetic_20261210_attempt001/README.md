# Pinned parser synthetic adapter probe — attempt001

**Status: `FAIL_PARSER_ADAPTER_PREFLIGHT`; no corpus evaluation or H1 result.** This was the first exploratory run of spaCy `en_core_web_sm` 3.8.0 through the current dependency-to-polarity adapter, using eight hand-authored sentences and no dataset or external lexical resource.

## H / T / D / C / U

- **H:** On eight authored polarity probes, the pinned parser output can be consumed by the current narrow adapter and reproduce the prespecified polarity expectations, including scope boundaries around `if` antecedents.
- **T:** Run `PYTHONPATH=. /tmp/legacy-natlog-spacy38/bin/python results/natlog_parser_synthetic_20261210_attempt001/runner.py`; the portable reconstruction should first install the pinned versions in `requirements.lock` and download the model wheel from the URL in `environment.json`, verifying `model_wheel.sha256`.
- **D:** The exploratory probe is `FAIL`: only 6/8 raw polarity comparisons match. On review, one nominally matching case (`Dogs bark loudly`) was not a valid parse for the intended construction: spaCy attached `Dogs` as `compound` and tagged `bark` as a root NOUN, so the UP match is coincidental. Another failure is a fixture selector mismatch (`stock` requested but the surface token is `stocks`), not parser behavior. The last is a scope-contract mismatch: the case expected a polarity for two negations even though the adapter deliberately rejects multiple `not` tokens. Thus only five outcomes are both matching and structurally plausible; this does not pass the parser gate.
- **C:** An independent linguist may disagree with some expected dependency structures or lexical assumptions. The model can also parse these terse synthetic constructions differently from realistic corpus cases. The target-selection error is in the probe implementation, not the parser.
- **U:** Eight sentences are far too few to estimate linguistic coverage or accuracy. No independent annotator reviewed them. No FraCaS/WHiC rows, WordNet data, model API, or paid resource was used. Single-process timing includes model loading and parsing but is not a throughput benchmark.

## Observed results

The parser and adapter returned the expected polarity for six of the eight rows, but strict review downgrades the simple-positive row because the main predicate was tagged as a noun, and identifies two invalid comparison contracts described above. The remaining five plausible matches include simple predicate negation, an unnegated `if` antecedent, antecedent-local negation, matrix negation kept out of the antecedent, and the consequent control. Full token-level dependency trees are in `audit.json`.

The attempt is preserved unchanged as an exploratory failure. Do not edit its output or describe it as a successful validation. The exact runner snapshot, environment lock, model-wheel digest, timing and platform inventory are included here.

## Access and resource record

Only the 12,806,118-byte MIT-licensed model wheel was downloaded, after comparing it to the upstream SHA-256 `1932429db727d4bff3deed6b34cfc05df17794f4a52eeb26cf8928f7c1a0fb85`. spaCy was installed in an isolated `/tmp` virtual environment; one CLI dependency issue was corrected with pinned `typer==0.9.4`, `click==8.1.8`, and `weasel==0.4.0`. `pip check` passed. The isolated route took about 1.21 seconds wall and peaked at about 148 MiB RSS for one process handling all eight sentences; this includes process startup and model load. It is only a coarse synthetic micro-run, not the full tokenization→parse→scope→alignment→composition→answer pipeline. Five CPUs were visible. No system package was installed.

## Next step

Preserve this failed attempt. A distinct follow-up may correct the exact-token selector and use an unambiguous finite grammar, with expected target POS and dependency roles frozen before rerun. The current one-negation limit should be retained unless a separate scoped-composition change is independently audited. Before any real payload, profile the complete route and address the 2007 phrase-structure vs. spaCy dependency-parse deviation. Overall research remains **ACTIVE / NOT COMPLETE**.
