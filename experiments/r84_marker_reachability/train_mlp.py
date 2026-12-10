#!/usr/bin/env python3
"""Frozen R84 MLP fit and NumPy weight export; no test/confirmation access."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import torch
from torch import nn
from features import feature


SEEDS = [17, 29, 43]


def collect(path: Path) -> tuple[np.ndarray, np.ndarray]:
    xs, ys = [], []
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            theory = json.loads(line)
            for group in theory["queries_by_stratum"].values():
                for q in group:
                    xs.append(feature(theory["edges"], q["facts"], q["target"]))
                    ys.append(float(q["label"]))
    return np.stack(xs), np.asarray(ys, dtype=np.float32)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def train_one(x: np.ndarray, y: np.ndarray, seed: int, out: Path) -> dict:
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    torch.manual_seed(seed)
    model = nn.Sequential(nn.Linear(288, 128), nn.ReLU(), nn.Linear(128, 128), nn.ReLU(), nn.Linear(128, 1))
    for module in model.modules():
        if isinstance(module, nn.Linear):
            nn.init.xavier_uniform_(module.weight)
            nn.init.zeros_(module.bias)
    optimizer = torch.optim.Adam(model.parameters(), lr=0.001, betas=(0.9, 0.999), eps=1e-8, weight_decay=0.0)
    loss_fn = nn.BCEWithLogitsLoss()
    tx, ty = torch.from_numpy(x), torch.from_numpy(y[:, None])
    for epoch in range(50):
        order = np.random.default_rng(seed * 1000 + epoch).permutation(len(x))
        for start in range(0, len(x), 256):
            idx = torch.from_numpy(order[start:start + 256])
            optimizer.zero_grad(set_to_none=True)
            loss = loss_fn(model(tx[idx]), ty[idx])
            loss.backward()
            optimizer.step()
    with torch.no_grad():
        logits = model(tx).reshape(-1).cpu().numpy()
        train_predictions = (logits >= 0.0).astype(np.int8)
        train_accuracy = float(np.mean(train_predictions == y.astype(np.int8)))
    weights = {}
    for index, layer in enumerate(m for m in model.modules() if isinstance(m, nn.Linear)):
        weights[f"w{index}"] = layer.weight.detach().cpu().numpy().astype(np.float32)
        weights[f"b{index}"] = layer.bias.detach().cpu().numpy().astype(np.float32)
    target = out / f"seed_{seed}.npz"
    np.savez(target, **weights)
    return {"seed": seed, "weights": target.name, "sha256": sha(target), "parameters": sum(a.size for a in weights.values()), "train_accuracy_torch": train_accuracy}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--fit", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    if not args.fit.is_file():
        raise SystemExit(f"missing fit archive member: {args.fit}")
    x, y = collect(args.fit)
    models = [train_one(x, y, seed, args.out) for seed in SEEDS]
    manifest = {"fit_sha256": sha(args.fit), "features": 288, "train_rows": len(x), "epochs": 50, "batch_size": 256, "model_seeds": SEEDS, "deterministic_algorithms": True, "optimizer": "Adam(lr=0.001, betas=(0.9,0.999), eps=1e-8, weight_decay=0)", "models": models}
    (args.out / "training_manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
