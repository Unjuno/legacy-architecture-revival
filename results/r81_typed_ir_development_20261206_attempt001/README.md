# R81 typed-IR development screen — attempt 001

## Status

**Development adequacy FAIL; H1 confirmation NOT_RUN; H2/H3 NOT_TESTED.** This is a synthetic pipeline result, not evidence about FAUSTUS, natural-language semantics, historical failure causes, or architecture-wide limits. The preregistered B-route requirement is at least 95% solver validity for every seed. B seed 17 achieved 0/800 valid queries; the conjunctive gate therefore cannot pass. Confirmation was not generated or accessed.

## Frozen setup and audit

The run used registered source commit `4e10f99d0381d1d88371cc90149ea6322c280a6e`, FLAN-T5-small revision `0fc9ddf78a1e988dac52e2dac162b0ede4fd74ab`, model weight SHA-256 `495fa51e204676f1a857a9fc13c4c89f3f5ba9f480b898cebca02add25e6d749`, Python 3.12.14, PyTorch 2.6.0+cpu, Transformers 4.46.3, Tokenizers 0.20.3, ProbLog 2.3.0, local CPU, two training threads and one serving thread. Both completed routes used the same 2,483 training examples and 827 development rows (27 CPT records plus 800 QEs). There were four novelty cells of 200 QEs each. Data and independent gold-oracle replay passed before fitting: 0 oracle mismatches. No confirmation data or paid/remote inference were used.

The full fit/development data, audit, row-level outputs, logs, independent replay reports, and a token-ID-level brace diagnostic are preserved in this directory. The tokenizer diagnostic records that both literal braces map to token ID 2 (`<unk>`) and that decoding the gold JSON target drops them. Model checkpoints (about 882 MiB each) are intentionally excluded from Git; each final model-state digest is retained in its run manifest. The initially failed A17 launch, which stopped before training because `flush=True` was mistakenly passed to `json.dumps`, is preserved under `prior_failed_attempt/`. The runner correction is in the source history.

## Observed development results

| Route / seed | Numeric correct / 800 | Accuracy | Solver valid / 800 | Validity | End-to-end serving time | Throughput |
|---|---:|---:|---:|---:|---:|---:|
| A direct / 17 | 18 | 2.25% | 125 | 15.625% | 707.28 s | 1.131 Q/s |
| B typed IR / 17 | 0 | 0% | 0 | 0% | 927.20 s | 0.863 Q/s |

A17's accuracy varied sharply by network: 0/200 on three networks and 18/200 on one. All four cells had only 28–35 valid answers out of 200. B17 had 0/200 valid and correct in every network and every novelty cell. These are one-seed development observations; no confidence interval or seed-aggregated H1 estimate is claimed. O's independent oracle was exact. H2 and H3 were not tested. The measured serving path includes tokenization, generation, compilation/assembly, ProbLog inference and answer handling; it is not an efficiency comparison against a capable teacher and includes no serving-isolated peak-memory claim.

## Failure analysis

All 827 B targets failed IR compilation. Inspection of exact targets found that decoded JSON lacked its outer `{}`. A tokenizer audit confirmed the cause: the pinned SentencePiece vocabulary maps both braces to `<unk>`. Encoding and decoding the gold target `{"evidence":[],"query":["summit","true"],"type":"qe"}` yielded the text without either brace. The B runner used standard `json.loads`, so every predicted target was rejected. Thus B17 measures a broken serialization/tokenizer interface. It does not show that typed IR or the ProbLog engine is intrinsically inadequate. The A route also performed poorly, but this single seed cannot identify why.

Because the preregistered adequacy condition is conjunctive and B17 already violates its per-seed validity threshold (0% vs ≥95%), the screen is `FAIL_ADEQUACY`; remaining confirmation is prohibited. The observed 0% B answer accuracy also fails the 50% development floor. The seed-17 A/B pair is not a confirmatory H1 test. Do not patch this opened split and relabel it as preregistered success. A corrected representation needs a newly frozen protocol and newly generated data before another model fit.

## H / T / D / C / U

- **H:** Typed IR plus deterministic compilation improves validity and posterior accuracy over direct ProbLog generation under the fixed executor. This attempt cannot test that claim because B's serializer emits characters missing from the pinned tokenizer vocabulary.
- **T:** Compare both routes on the independently audited 4-network synthetic development split. Completed for seed 17 only; the six-run screen is not complete.
- **D:** Frozen B adequacy threshold ≥95% valid per seed, B accuracy ≥50%, and ≥5 percentage-point lift over A. B17 fails validity and accuracy; overall development adequacy is FAIL. Confirmation is NOT_RUN.
- **C:** tokenizer vocabulary excludes JSON braces; direct-source generation and both routes may also fail to generalize to held-out aliases/templates; the synthetic generator may be too narrow.
- **U:** Only one paired seed has completed. Bootstrap uncertainty and seed variability are unavailable. The main observed B failure is mechanically explained by a deterministic tokenization mismatch; it says nothing about the underlying typed-IR idea after a corrected encoding.

## Reproduction

Use the committed `experiments/r81_typed_ir/` pipeline, local pinned snapshot and `requirements-lock.txt`. The archived `independent_verification.json` files were produced with `verify_route.py` and include per-network and novelty-cell breakdowns. Data hashes and source/environment details are in `fit_dev_data/data_manifest.json`, its independent audit, and each route manifest. To reproduce a valid follow-up, first preregister a tokenizer-compatible IR grammar and freeze fresh data; do not reuse this development set for model selection.

Overall research objective remains **ACTIVE**. Next: preregister a new tokenizer-compatible typed representation diagnostic (e.g. a line-delimited typed record with no brace characters), then independently audit fresh fit/development data before running multiple seeds. Continue the separate FAUSTUS source/review track; R81 does not resolve its priority or potential.
