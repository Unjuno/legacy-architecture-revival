# HDC digits pilot

A fixed binary HDC classifier (random sign projection, majority-vote class prototypes, Hamming nearest prototype) is evaluated with raw pixels, teacher features and MLP features. A two-layer Transformer and directly trained/distilled two-layer MLP classifiers serve as controls. Data: sklearn's bundled handwritten digits, 1,797 examples, historical stratified split with 1,347 training and 450 test examples. This is a supervised pilot, not a language model or a large-scale pretrained-model study.

## Reproduce

Python 3.13.5 was used in the original run. CPU only; the script sets one compute thread. The original source is preserved unchanged, including its default output path, so pass an explicit fresh directory. Install a compatible CPU PyTorch build (historical 2.10.0+cpu) using the official PyTorch installation instructions, then install the remaining dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
# Install compatible CPU PyTorch 2.10.0 before running.
mkdir -p runs/hdc-digits-reproduction
python experiments/hdc_digits/hdc_revival.py --out runs/hdc-digits-reproduction --seeds 11 22 33
python scripts/verify_hdc.py runs/hdc-digits-reproduction
```

See https://pytorch.org/get-started/locally/ and https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_digits.html.

The original JSON and CSV are archived under results/hdc_digits_pilot/. Do not rerun into that directory. Results on the same historical split are a reproduction rather than fresh confirmatory evidence. Runtime depends on hardware and software; the original timing used a PyTorch teacher and NumPy student, so the reported speed difference is not a controlled architecture-only comparison.
