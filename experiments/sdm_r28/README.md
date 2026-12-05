# R28 original SDM mechanics screen

See [`research/R28_SDM_CANDIDATE_AUDIT.md`](../../research/R28_SDM_CANDIDATE_AUDIT.md). This folder contains the frozen synthetic data generator, literal binary SDM baseline, matched exact Hamming nearest-neighbor comparator, runner, and independent verifier. This is a mechanism diagnostic only, not H1/H2/H3.

## Frozen configuration

- Key width 64 bits; value width 256 bits.
- Loads 32, 128, or 512 unique random key/value pairs per episode.
- 5 episode seeds and 3 independent address-bank seeds per episode.
- 8,192 random hard locations; Hamming radii 18, 22, or 26.
- Query key corruption flips exactly 0, 4, 8, or 16 bits.
- SDM hard-location addresses and values are held as bit-packed bytes; counters use signed int16, saturating at ±32767. (The audit describes this fixed implementation choice; it does not claim this matches every historical counter design.)
- Each stored key is queried once per corruption level. Same input key/value instances are paired across radii/methods.

## Commands

The original r1 was exploratory and is documented in [`results/sdm_mechanics_20261205_r1/README.md`](../../results/sdm_mechanics_20261205_r1/README.md). For the corrected fresh-seed replication after the protocol/code commit:

```bash
python -m experiments.sdm_r28.run --seed-set r2 --out results/sdm_mechanics_20261205_r2 --repeats 3
python scripts/verify_sdm_r28.py --run results/sdm_mechanics_20261205_r2
python scripts/analyze_sdm_r28_archive.py --run results/sdm_mechanics_20261205_r2
```

The runner refuses to overwrite an existing nonempty output directory. Raw synthetic inputs, address banks, predictions, timing samples, environment and SHA-256 checksums are stored in the result folder. The independent verifier regenerates and checks saved inputs and independently recomputes mechanics and outputs. Full-path timings start from already loaded in-memory key/value pairs and include SDM counter construction, complete vector read/threshold decode, and the matched nearest-Hamming route; they exclude any natural-language or learned input encoder.

The archive analyzer reports descriptive bit accuracy and logical-operation estimates from the audited raw predictions; these are not hardware instruction counts.
