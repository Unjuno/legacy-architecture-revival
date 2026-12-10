# NatLog provider adapter amendment 004

Date: 2026-12-10. Filed after the amendment003 adapter attempt failed in the synthetic B-provider call because the runner intentionally did not load the frozen MiniLM encoder/tokenizer. Attempt003's runner error is preserved; no WHiC/FraCaS data or model weights were accessed.

## Registered harness correction

Keep MiniLM head fitting on the already generated finite 12×768 synthetic feature matrix. For the adapter direction-query check only, monkeypatch the module-level `miniLM_pair_features` function to return a fixed, finite 1×768 synthetic vector derived from the registered first synthetic row, and attach inert non-null tokenizer/encoder sentinels to pass the explicit loaded-resource guard. The patched function must record calls and assert exactly two calls per query: original direction and swapped direction. This tests feature/head adapter wiring, not the Transformer encoder. Do not load MiniLM weights, change feature values/labels, add corpus text, or use new lexical inputs. Preserve prior failed runs and exact statuses.

## H / T / D / C / U

- **H:** With the explicit feature-extraction stub, the MiniLM head's forward/reverse interface and evidence conversion complete without loading a model.
- **T:** Re-run the existing data-free adapter check with only that stubbed feature extractor; retain the nine registered WordNet pairs and schema checks.
- **D:** All nine WordNet pairs, synthetic head shape/finite checks, exact two-call MiniLM adapter contract, TF-IDF fit, and nine schema mechanics checks pass.
- **C:** The stub cannot validate tokenization, target offsets, hidden states, model quality, real runtime or resource costs. Those remain separate gates.
- **U:** No real WHiC data, MiniLM encoder run, H1/H2/H3, full coverage or efficiency evidence.

Overall research objective remains **ACTIVE / NOT COMPLETE**.
