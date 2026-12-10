"""Two-stage WiC H1/H3 study: fit on train/dev, score only after freeze gate."""
from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import asdict, dataclass
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import resource
import subprocess
import sys
import time
import zipfile

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
SOURCE_DIR = ROOT / "experiments/wic_sense_context"
PLAN = ROOT / "research/WIC_SENSE_CONTEXT_H1_H3_PREREGISTRATION_20261210.md"
ARCHIVE_DEFAULT = Path("/tmp/legacy-wic-v1/WiC_dataset.zip")
MODEL_DEFAULT = Path("/tmp/legacy-minilm-1110a243")
OUT_DEFAULT = Path("/tmp/legacy-wic-v1/study")
SEEDS = (17, 29, 43, 71, 101)
DIM = 10_000
RADIUS = 5
HIDDEN = 32
BATCH = 64
MAX_EPOCHS = 30
PATIENCE = 5
LR = 1e-3
WEIGHT_DECAY = 1e-4
MAX_LENGTH = 256
BOOTSTRAP_DRAWS = 10_000
BOOTSTRAP_SEED = 9171
LATENCY_ROWS = 200
LATENCY_REPEATS = 3
MODEL_REVISION = "1110a243fdf4706b3f48f1d95db1a4f5529b4d41"
MODEL_SHA = "53aa51172d142c89d9012cce15ae4d6cc0ca6895895114379cacb4fab128d9db"
ARCHIVE_URL = "https://pilehvar.github.io/wic/package/WiC_dataset.zip"


@dataclass(frozen=True)
class Row:
    split: str
    line: int
    target: str
    pos: str
    i1: int
    i2: int
    c1: str
    c2: str
    label: int  # F=0, T=1


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def model_bundle_bytes(model_dir: Path) -> int:
    return sum(p.stat().st_size for p in model_dir.iterdir() if p.is_file() and not p.name.startswith("."))


def source_hashes() -> dict[str, str]:
    return {str(p.relative_to(ROOT)): sha256(p) for p in sorted(SOURCE_DIR.glob("*.py"))}


def git_head() -> str:
    return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()


def require_clean_preregistered_code():
    paths = [str(p.relative_to(ROOT)) for p in sorted(SOURCE_DIR.glob("*.py"))]
    paths.append(str(PLAN.relative_to(ROOT)))
    status = subprocess.check_output(["git", "status", "--porcelain", "--", *paths], cwd=ROOT, text=True)
    if status.strip():
        raise RuntimeError("protocol/code must be committed and clean before dataset rows are read")
    for path in paths:
        subprocess.check_call(["git", "ls-files", "--error-unmatch", path], cwd=ROOT,
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def verify_resource_lock(lock_path: Path, archive: Path):
    relative = str(lock_path.resolve().relative_to(ROOT))
    tracked = subprocess.check_output(["git", "show", f"HEAD:{relative}"], cwd=ROOT)
    if hashlib.sha256(tracked).hexdigest() != sha256(lock_path):
        raise RuntimeError("resource lock must be committed and match the working copy")
    lock = json.loads(lock_path.read_text())
    if lock.get("source_url") != ARCHIVE_URL or lock.get("archive_sha256") != sha256(archive):
        raise RuntimeError("WiC archive does not match committed resource lock")
    if lock.get("archive_bytes") != archive.stat().st_size:
        raise RuntimeError("WiC archive size differs from committed resource lock")
    if lock.get("license") != "CC BY-NC 4.0":
        raise RuntimeError("resource lock does not record the official CC BY-NC 4.0 license")
    return lock


def parse_split(zf: zipfile.ZipFile, split: str) -> tuple[list[Row], dict[str, str]]:
    # Only the explicitly requested split's data and label members are opened.
    data_member, gold_member = f"{split}/{split}.data.txt", f"{split}/{split}.gold.txt"
    raw_data = zf.read(data_member)
    raw_gold = zf.read(gold_member)
    data_lines = raw_data.decode("utf-8").splitlines()
    gold_lines = raw_gold.decode("utf-8").splitlines()
    if len(data_lines) != len(gold_lines):
        raise RuntimeError(f"{split} data/gold line count mismatch")
    rows = []
    for line_no, (line, gold) in enumerate(zip(data_lines, gold_lines), 1):
        fields = line.split("\t")
        if len(fields) != 5:
            raise RuntimeError(f"{split}:{line_no}: expected 5 tab fields, got {len(fields)}")
        target, pos, indices, c1, c2 = fields
        if pos not in {"N", "V"} or gold not in {"T", "F"}:
            raise RuntimeError(f"{split}:{line_no}: unexpected POS/label")
        try:
            i1_s, i2_s = indices.split("-")
            i1, i2 = int(i1_s), int(i2_s)
        except Exception as exc:
            raise RuntimeError(f"{split}:{line_no}: invalid target index pair") from exc
        row = Row(split, line_no, target, pos, i1, i2, c1, c2, 1 if gold == "T" else 0)
        validate_target(row)
        rows.append(row)
    return rows, {data_member: hashlib.sha256(raw_data).hexdigest(),
                  gold_member: hashlib.sha256(raw_gold).hexdigest()}


def validate_target(row: Row):
    for text, index in ((row.c1, row.i1), (row.c2, row.i2)):
        tokens = text.split()
        if not (0 <= index < len(tokens)):
            raise RuntimeError(f"{row.split}:{row.line}: zero-based target index out of bounds")
        if tokens[index].casefold() != row.target.casefold():
            raise RuntimeError(f"{row.split}:{row.line}: indexed token does not exactly match target")


def norm_text(text: str) -> str:
    return " ".join(text.casefold().split())


def pair_key(row: Row):
    return (row.target.casefold(), row.pos, tuple(sorted((norm_text(row.c1), norm_text(row.c2)))))


def context_keys(row: Row):
    return {(row.target.casefold(), row.pos, norm_text(row.c1)),
            (row.target.casefold(), row.pos, norm_text(row.c2))}


def deduplicate(rows: list[Row]):
    groups: dict[tuple, list[Row]] = {}
    for row in rows:
        groups.setdefault(pair_key(row), []).append(row)
    kept, duplicate_count, conflict_count = [], 0, 0
    for group in groups.values():
        labels = {r.label for r in group}
        if len(labels) > 1:
            conflict_count += len(group)
            continue
        kept.append(group[0])
        duplicate_count += len(group) - 1
    return sorted(kept, key=lambda r: r.line), {"duplicate_rows_removed": duplicate_count,
                                                  "conflicting_duplicate_rows_removed": conflict_count}


def filter_overlap(higher: list[Row], lower: list[Row]):
    seen = set().union(*(context_keys(r) for r in higher)) if higher else set()
    kept, removed = [], 0
    for row in lower:
        if context_keys(row) & seen:
            removed += 1
        else:
            kept.append(row)
    return kept, removed


def filter_splits(train: list[Row], dev: list[Row], test: list[Row] | None = None):
    train_clean, train_dups = deduplicate(train)
    dev_unique, dev_dups = deduplicate(dev)
    dev_clean, dev_train_overlap = filter_overlap(train_clean, dev_unique)
    counts = {"train": {"input": len(train), "kept": len(train_clean), **train_dups},
              "dev": {"input": len(dev), "after_internal_dedup": len(dev_unique), **dev_dups,
                      "train_context_overlap_removed": dev_train_overlap,
                      "kept": len(dev_clean)}}
    test_clean = None
    if test is not None:
        test_unique, test_dups = deduplicate(test)
        test_against_train, test_train_overlap = filter_overlap(train_clean, test_unique)
        test_clean, test_dev_overlap = filter_overlap(dev_clean, test_against_train)
        counts["test"] = {"input": len(test), "after_internal_dedup": len(test_unique), **test_dups,
                          "train_context_overlap_removed": test_train_overlap,
                          "dev_context_overlap_removed": test_dev_overlap,
                          "kept": len(test_clean)}
    return train_clean, dev_clean, test_clean, counts


def target_span(text: str, index: int) -> tuple[str, int, int]:
    tokens = text.split()
    joined = " ".join(tokens)
    start = sum(len(t) + 1 for t in tokens[:index])
    end = start + len(tokens[index])
    return joined, start, end


def context_records(rows: list[Row]):
    records = []
    for row in rows:
        for text, index in ((row.c1, row.i1), (row.c2, row.i2)):
            joined, start, end = target_span(text, index)
            records.append((joined, start, end))
    return records


def encode_minilm(records: list[tuple[str, int, int]], model_dir: Path, batch_size: int = 64):
    import torch
    from transformers import AutoModel, AutoTokenizer

    torch.set_num_threads(5)
    weight = model_dir / "model.safetensors"
    if sha256(weight) != MODEL_SHA:
        raise RuntimeError("MiniLM model.safetensors hash mismatch")
    start_load = time.perf_counter()
    tokenizer = AutoTokenizer.from_pretrained(model_dir, local_files_only=True, use_fast=True)
    model = AutoModel.from_pretrained(model_dir, local_files_only=True).to("cpu").eval()
    load_seconds = time.perf_counter() - start_load
    if not tokenizer.is_fast:
        raise RuntimeError("fast tokenizer with offset mapping is required")
    vectors, extraction = encode_with_loaded_minilm(records, tokenizer, model, batch_size)
    extraction["model_load_seconds"] = load_seconds
    return vectors, extraction


def encode_with_loaded_minilm(records, tokenizer, model, batch_size=64):
    import torch

    vectors = np.empty((len(records), 384), dtype=np.float32)
    started = time.perf_counter()
    with torch.inference_mode():
        for base in range(0, len(records), batch_size):
            batch = records[base:base + batch_size]
            texts = [x[0] for x in batch]
            enc = tokenizer(texts, return_offsets_mapping=True, padding=True, truncation=True,
                            max_length=MAX_LENGTH, return_tensors="pt")
            offsets = enc.pop("offset_mapping").numpy()
            output = model(**enc).last_hidden_state.cpu().numpy()
            for i, (_, char_start, char_end) in enumerate(batch):
                mask = ((offsets[i, :, 0] < char_end) & (offsets[i, :, 1] > char_start))
                if not mask.any():
                    raise RuntimeError("target subword span not found in tokenizer offsets")
                vectors[base + i] = output[i, mask].mean(axis=0)
    extraction_seconds = time.perf_counter() - started
    norms = np.linalg.norm(vectors, axis=1)
    if np.any(norms == 0) or not np.isfinite(vectors).all():
        raise RuntimeError("invalid target-context vectors")
    vectors /= norms[:, None]
    return vectors, {"target_context_count": len(records),
                     "feature_extraction_seconds": extraction_seconds,
                     "target_contexts_per_second": len(records) / extraction_seconds,
                     "max_length": MAX_LENGTH, "batch_size_contexts": batch_size,
                     "feature_shape": list(vectors.shape)}


def local_context_hv(text: str, target_index: int, seed: int, dim: int = DIM):
    tokens = text.split()
    start, stop = max(0, target_index - RADIUS), min(len(tokens), target_index + RADIUS + 1)
    total = np.zeros(dim, dtype=np.int16)
    count = 0
    for position in range(start, stop):
        if position == target_index:
            continue
        token = tokens[position].casefold().encode("utf-8")
        seed_bytes = int(seed).to_bytes(8, "big", signed=False)
        digest = hashlib.shake_256(seed_bytes + b"\0" + token).digest((dim + 7) // 8)
        bits = np.unpackbits(np.frombuffer(digest, dtype=np.uint8), bitorder="little")[:dim]
        signed = bits.astype(np.int16) * 2 - 1
        total += np.roll(signed, position - target_index)
        count += 1
    if count == 0:
        return np.zeros(dim, dtype=np.uint8)
    return (total > 0).astype(np.uint8)  # ties are fixed to 0


def local_pair_features(rows: list[Row], seed: int):
    x = np.empty((len(rows), DIM), dtype=np.uint8)
    for i, row in enumerate(rows):
        a = local_context_hv(row.c1, row.i1, seed)
        b = local_context_hv(row.c2, row.i2, seed)
        x[i] = np.bitwise_xor(a, b)
    return x


def mini_pair_embeddings(rows: list[Row], vectors: np.ndarray):
    paired = vectors.reshape(len(rows), 2, 384)
    return paired


def mini_hdc_features(pair_embeddings: np.ndarray, seed: int):
    rng = np.random.default_rng(seed)
    projection = (rng.integers(0, 2, size=(384, DIM), dtype=np.int8).astype(np.float32) * 2.0) - 1.0
    flat = pair_embeddings.reshape(-1, 384)
    bits = (flat @ projection > 0).astype(np.uint8)
    result = np.bitwise_xor(bits[0::2], bits[1::2])
    return result, projection.nbytes


def mini_mlp_features(pair_embeddings: np.ndarray):
    left, right = pair_embeddings[:, 0, :], pair_embeddings[:, 1, :]
    return np.concatenate((np.abs(left - right), left * right), axis=1).astype(np.float32)


def fit_mlp(x_train: np.ndarray, y_train: np.ndarray, x_dev: np.ndarray, y_dev: np.ndarray,
            seed: int, out_path: Path):
    import copy
    import torch

    torch.set_num_threads(5)
    torch.manual_seed(seed)
    model = torch.nn.Sequential(torch.nn.Linear(x_train.shape[1], HIDDEN), torch.nn.ReLU(),
                                 torch.nn.Linear(HIDDEN, 2)).cpu()
    optimizer = torch.optim.AdamW(model.parameters(), lr=LR, weight_decay=WEIGHT_DECAY)
    tx = torch.from_numpy(np.ascontiguousarray(x_train, dtype=np.float32))
    ty = torch.from_numpy(np.asarray(y_train, dtype=np.int64))
    dx = torch.from_numpy(np.ascontiguousarray(x_dev, dtype=np.float32))
    dy = np.asarray(y_dev, dtype=np.int64)
    best_acc, best_epoch, best_state, stale = -1.0, 0, None, 0
    started = time.perf_counter()
    for epoch in range(1, MAX_EPOCHS + 1):
        model.train()
        order = np.random.default_rng(seed + epoch * 1009).permutation(len(tx))
        for start in range(0, len(order), BATCH):
            ix = torch.from_numpy(order[start:start + BATCH].astype(np.int64))
            logits = model(tx[ix])
            loss = torch.nn.functional.cross_entropy(logits, ty[ix])
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            optimizer.step()
        model.eval()
        with torch.inference_mode():
            pred = model(dx).argmax(dim=1).cpu().numpy()
        acc = float(np.mean(pred == dy))
        if acc > best_acc:
            best_acc, best_epoch, best_state, stale = acc, epoch, copy.deepcopy(model.state_dict()), 0
        else:
            stale += 1
            if stale >= PATIENCE:
                break
    elapsed = time.perf_counter() - started
    if best_state is None:
        raise RuntimeError("MLP did not produce a checkpoint")
    model.load_state_dict(best_state)
    torch.save({k: v.detach().cpu() for k, v in best_state.items()}, out_path)
    with torch.inference_mode():
        dev_pred = model(dx).argmax(dim=1).cpu().numpy()
    return model, dev_pred, {"best_dev_accuracy": best_acc, "best_epoch": best_epoch,
                             "epochs_run": epoch, "fit_seconds": elapsed,
                             "parameter_count": sum(p.numel() for p in model.parameters())}


def hdc_prototypes(x: np.ndarray, y: np.ndarray):
    prototypes = []
    for label in (0, 1):
        members = x[y == label]
        if len(members) == 0:
            raise RuntimeError("training split lacks a binary class")
        prototypes.append((members.astype(np.uint32).sum(axis=0) * 2 > len(members)).astype(np.uint8))
    return np.packbits(np.stack(prototypes), axis=1, bitorder="little")


def predict_hdc(x: np.ndarray, prototypes: np.ndarray):
    prototypes = np.unpackbits(prototypes, axis=1, count=DIM, bitorder="little")
    d0 = np.count_nonzero(np.bitwise_xor(x, prototypes[0]), axis=1)
    d1 = np.count_nonzero(np.bitwise_xor(x, prototypes[1]), axis=1)
    return (d1 < d0).astype(np.int64)  # ties resolve to F=0


def predict_mlp(model, x: np.ndarray):
    import torch
    model.eval()
    with torch.inference_mode():
        return model(torch.from_numpy(np.ascontiguousarray(x, dtype=np.float32))).argmax(dim=1).cpu().numpy()


def accuracy(y, pred):
    y, pred = np.asarray(y), np.asarray(pred)
    return float(np.mean(y == pred)) if len(y) else math.nan


def read_committed_gate(gate_path: Path):
    relative = str(gate_path.resolve().relative_to(ROOT))
    subprocess.check_call(["git", "cat-file", "-e", f"HEAD:{relative}"], cwd=ROOT)
    tracked = subprocess.check_output(["git", "show", f"HEAD:{relative}"], cwd=ROOT)
    if hashlib.sha256(tracked).hexdigest() != sha256(gate_path):
        raise RuntimeError("freeze gate file is not identical to its committed version")
    gate = json.loads(tracked)
    if gate.get("authorized_to_open_test") is not True:
        raise RuntimeError("freeze gate does not authorize test access")
    return gate


def load_fit(out_dir: Path, expected_manifest_sha: str):
    manifest_path = out_dir / "fit_manifest.json"
    if sha256(manifest_path) != expected_manifest_sha:
        raise RuntimeError("fit manifest hash differs from committed freeze gate")
    manifest = json.loads(manifest_path.read_text())
    current_code = source_hashes()
    if current_code != manifest["code_sha256"]:
        raise RuntimeError("experiment code changed after model freeze")
    model_dir = Path(manifest.get("model_dir", MODEL_DEFAULT))
    current_model_files = {p.name: sha256(p) for p in sorted(model_dir.iterdir())
                           if p.is_file() and not p.name.startswith(".")}
    if current_model_files != manifest["model_bundle_file_sha256"]:
        raise RuntimeError("frozen MiniLM bundle files changed after fit")
    for rel, digest in manifest["artifacts_sha256"].items():
        path = out_dir / rel
        if sha256(path) != digest:
            raise RuntimeError(f"frozen artifact hash mismatch: {rel}")
    return manifest


def score_metrics(y, preds: dict[str, np.ndarray]):
    return {arm: {"accuracy": accuracy(y, arr),
                  "balanced_accuracy": float(np.mean([
                      np.mean(arr[np.asarray(y) == label] == label) for label in (0, 1)])),
                  "recall_F": float(np.mean(arr[np.asarray(y) == 0] == 0)),
                  "recall_T": float(np.mean(arr[np.asarray(y) == 1] == 1))}
            for arm, arr in preds.items()}


def hierarchical_bootstrap(y, preds_by_seed, targets, arms, draws=BOOTSTRAP_DRAWS):
    y = np.asarray(y, dtype=np.int64)
    targets = np.asarray(targets)
    unique_targets = np.unique(targets)
    groups = {word: np.flatnonzero(targets == word) for word in unique_targets}
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    stats = {arm: [] for arm in arms}
    delta_h1, delta_h3, delta_bd = [], [], []
    seed_keys = list(preds_by_seed)
    for _ in range(draws):
        sampled_seeds = rng.choice(seed_keys, size=len(seed_keys), replace=True)
        sampled_words = rng.choice(unique_targets, size=len(unique_targets), replace=True)
        indices = np.concatenate([groups[w] for w in sampled_words])
        vals = {}
        for arm in arms:
            accs = [accuracy(y[indices], preds_by_seed[s][arm][indices]) for s in sampled_seeds]
            vals[arm] = float(np.mean(accs))
            stats[arm].append(vals[arm])
        if "A" in vals and "B" in vals:
            delta_h1.append(vals["B"] - vals["A"])
        if "A" in vals and "F" in vals:
            delta_h3.append(vals["A"] - vals["F"])
        if "B" in vals and "D" in vals:
            delta_bd.append(vals["B"] - vals["D"])

    def ci(values):
        return {"mean_bootstrap": float(np.mean(values)),
                "ci95_percentile": [float(np.quantile(values, .025)), float(np.quantile(values, .975))]}
    return {"per_arm_accuracy": {arm: ci(stats[arm]) for arm in arms},
            "delta_B_minus_A_H1": ci(delta_h1),
            "delta_A_minus_F_H3": ci(delta_h3),
            "delta_B_minus_D_diagnostic": ci(delta_bd),
            "draws": draws, "seed": BOOTSTRAP_SEED,
            "resampling_unit": "hierarchical seeds and target-word clusters"}


def run_fit(args):
    require_clean_preregistered_code()
    if not args.archive.resolve().is_relative_to(Path("/tmp")):
        raise RuntimeError("dataset archive must remain outside the repository")
    if not args.out_dir.resolve().is_relative_to(Path("/tmp")):
        raise RuntimeError("fit artifacts must remain outside the repository")
    lock = verify_resource_lock(args.resource_lock, args.archive)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(args.archive) as zf:
        train_rows, train_hashes = parse_split(zf, "train")
        dev_rows, dev_hashes = parse_split(zf, "dev")
    train, dev, _, filter_counts = filter_splits(train_rows, dev_rows)
    if not train or not dev:
        raise RuntimeError("train/dev empty after registered overlap policy")
    y_train = np.asarray([r.label for r in train], dtype=np.int64)
    y_dev = np.asarray([r.label for r in dev], dtype=np.int64)

    mini_records = context_records(train) + context_records(dev)
    mini_vectors, extraction = encode_minilm(mini_records, args.model_dir)
    n_train, n_dev = len(train), len(dev)
    train_pair = mini_pair_embeddings(train, mini_vectors[:2 * n_train])
    dev_pair = mini_pair_embeddings(dev, mini_vectors[2 * n_train:2 * (n_train + n_dev)])
    xD_train, xD_dev = mini_mlp_features(train_pair), mini_mlp_features(dev_pair)

    predictions_dev: dict[int, dict[str, np.ndarray]] = {seed: {} for seed in SEEDS}
    model_descriptions = {}
    start_all = time.perf_counter()
    artifacts = {}
    hdc_proto = {}

    for seed in SEEDS:
        a_train = local_pair_features(train, seed)
        a_dev = local_pair_features(dev, seed)
        proto_a = hdc_prototypes(a_train, y_train)
        hdc_proto[f"A_{seed}"] = proto_a
        predictions_dev[seed]["A"] = predict_hdc(a_dev, proto_a)

        f_path = args.out_dir / f"F_seed{seed}.pt"
        f_model, f_dev, f_fit = fit_mlp(a_train, y_train, a_dev, y_dev, seed, f_path)
        predictions_dev[seed]["F"] = f_dev
        artifacts[f_path.name] = sha256(f_path)

        b_train, proj_bytes = mini_hdc_features(train_pair, seed)
        b_dev, _ = mini_hdc_features(dev_pair, seed)
        proto_b = hdc_prototypes(b_train, y_train)
        hdc_proto[f"B_{seed}"] = proto_b
        predictions_dev[seed]["B"] = predict_hdc(b_dev, proto_b)

        d_path = args.out_dir / f"D_seed{seed}.pt"
        d_model, d_dev, d_fit = fit_mlp(xD_train, y_train, xD_dev, y_dev, seed, d_path)
        predictions_dev[seed]["D"] = d_dev
        artifacts[d_path.name] = sha256(d_path)
        model_descriptions[str(seed)] = {"F": f_fit, "D": d_fit,
                                         "A_dev_accuracy": accuracy(y_dev, predictions_dev[seed]["A"]),
                                         "B_dev_accuracy": accuracy(y_dev, predictions_dev[seed]["B"]),
                                         "B_projection_bytes": proj_bytes}

    proto_path = args.out_dir / "hdc_prototypes.npz"
    np.savez_compressed(proto_path, **hdc_proto)
    artifacts[proto_path.name] = sha256(proto_path)
    dev_summary = {arm: {"per_seed_accuracy": {str(s): accuracy(y_dev, predictions_dev[s][arm]) for s in SEEDS},
                         "mean_accuracy": float(np.mean([accuracy(y_dev, predictions_dev[s][arm]) for s in SEEDS]))}
                   for arm in ("A", "B", "F", "D")}
    manifest = {
        "status": "MODELS_FROZEN_TEST_UNOPENED",
        "protocol": str(PLAN.relative_to(ROOT)),
        "git_head": git_head(),
        "code_sha256": source_hashes(),
        "archive_sha256": lock["archive_sha256"],
        "train_member_sha256": train_hashes,
        "dev_member_sha256": dev_hashes,
        "train_dev_filter_counts": filter_counts,
        "train_rows_after_filter": len(train), "dev_rows_after_filter": len(dev),
        "train_class_counts": dict(Counter("T" if y else "F" for y in y_train)),
        "dev_class_counts": dict(Counter("T" if y else "F" for y in y_dev)),
        "model_revision": MODEL_REVISION, "model_weights_sha256": MODEL_SHA,
        "model_dir": str(args.model_dir.resolve()),
        "model_bundle_file_sha256": {p.name: sha256(p) for p in sorted(args.model_dir.iterdir())
                                      if p.is_file() and not p.name.startswith(".")},
        "seeds": list(SEEDS), "hdc_dimension": DIM,
        "miniLM_extraction": extraction,
        "model_descriptions": model_descriptions,
        "dev_summary": dev_summary,
        "dev_fit_total_seconds": time.perf_counter() - start_all,
        "artifacts_sha256": artifacts,
        "artifacts_outside_git": True,
        "test_members_opened": False,
        "test_labels_used": False,
    }
    manifest_path = args.out_dir / "fit_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": manifest["status"],
                      "fit_manifest_path": str(manifest_path),
                      "fit_manifest_sha256": sha256(manifest_path),
                      "archive_sha256": lock["archive_sha256"],
                      "train_rows": len(train), "dev_rows": len(dev),
                      "filter_counts": filter_counts,
                      "dev_summary": dev_summary,
                      "model_descriptions": model_descriptions,
                      "miniLM_extraction": extraction,
                      "artifacts_sha256": artifacts,
                      "test_members_opened": False}, indent=2, sort_keys=True))


def load_mlp(path: Path, input_size: int):
    import torch
    torch.set_num_threads(5)
    model = torch.nn.Sequential(torch.nn.Linear(input_size, HIDDEN), torch.nn.ReLU(),
                                torch.nn.Linear(HIDDEN, 2)).cpu()
    state = torch.load(path, map_location="cpu", weights_only=True)
    model.load_state_dict(state)
    model.eval()
    return model


def profile_one_arm(arm: str, rows: list[Row], model_dir: Path, out_dir: Path,
                    prototypes, seed: int, pair_embeddings: np.ndarray | None):
    values = []
    # Primary latency profile uses first rows in original file order; entire score set is used for batch throughput.
    subset = rows[:LATENCY_ROWS]
    if arm in {"A", "F"}:
        model = load_mlp(out_dir / f"F_seed{seed}.pt", DIM) if arm == "F" else None
        fn = lambda row: local_pair_features([row], seed)
        for _ in range(10):
            x = fn(subset[_ % len(subset)])
            if arm == "A":
                predict_hdc(x, prototypes)
            else:
                predict_mlp(model, x)
        started = time.perf_counter()
        for _ in range(LATENCY_REPEATS):
            for row in subset:
                tic = time.perf_counter()
                x = fn(row)
                if arm == "A":
                    predict_hdc(x, prototypes)
                else:
                    predict_mlp(model, x)
                values.append(time.perf_counter() - tic)
        wall = time.perf_counter() - started
        full_started = time.perf_counter()
        full_x = local_pair_features(rows, seed)
        if arm == "A":
            predict_hdc(full_x, prototypes)
        else:
            predict_mlp(model, full_x)
        full_wall = time.perf_counter() - full_started
        model_bytes = int(prototypes.nbytes) if arm == "A" else sum(p.numel() * 4 for p in model.parameters())
        return {"arm": arm, "profile_seed": seed, "latency_rows": len(subset),
                "latency_repeats": LATENCY_REPEATS, "warmed_batch1_p50_ms": float(np.median(values) * 1000),
                "warmed_batch1_p95_ms": float(np.quantile(values, .95) * 1000),
                "batch1_profile_wall_seconds": wall,
                "full_score_set_feature_plus_readout_seconds": full_wall,
                "batch1_instances_per_second_full_set": len(rows) / full_wall,
                "serialized_model_bytes": model_bytes,
                "random_projection_working_bytes": 0,
                "process_peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}

    # Contextual arms include two fresh MiniLM contexts, projection/readout or pair MLP.
    model = None
    mini_model = None
    model_load_seconds = 0.0
    proj_bytes = 0
    if arm == "D":
        model = load_mlp(out_dir / f"D_seed{seed}.pt", 768)
    if arm in {"B", "D"}:
        import torch
        from transformers import AutoModel, AutoTokenizer
        torch.set_num_threads(5)
        model_load_started = time.perf_counter()
        tokenizer = AutoTokenizer.from_pretrained(model_dir, local_files_only=True, use_fast=True)
        mini_model = AutoModel.from_pretrained(model_dir, local_files_only=True).to("cpu").eval()
        model_load_seconds = time.perf_counter() - model_load_started
        rng = np.random.default_rng(seed)
        projection = (rng.integers(0, 2, size=(384, DIM), dtype=np.int8).astype(np.float32) * 2.0) - 1.0

    def encode_one(row):
        records = context_records([row])
        vectors, _ = encode_with_loaded_minilm(records, tokenizer, mini_model, batch_size=2)
        return vectors.reshape(1, 2, 384)

    for row in subset[:min(5, len(subset))]:
        pair = encode_one(row)
        if arm == "B":
            bits = (pair.reshape(2, 384) @ projection > 0).astype(np.uint8)
            predict_hdc(np.bitwise_xor(bits[0:1], bits[1:2]), prototypes)
        else:
            predict_mlp(model, mini_mlp_features(pair))
    started = time.perf_counter()
    for _ in range(LATENCY_REPEATS):
        for row in subset:
            tic = time.perf_counter()
            pair = encode_one(row)
            if arm == "B":
                bits = (pair.reshape(2, 384) @ projection > 0).astype(np.uint8)
                predict_hdc(np.bitwise_xor(bits[0:1], bits[1:2]), prototypes)
            else:
                predict_mlp(model, mini_mlp_features(pair))
            values.append(time.perf_counter() - tic)
    latency_wall = time.perf_counter() - started
    # Batch-32 means 32 WiC pairs = up to 64 context strings per encoder batch.
    all_contexts = context_records(rows)
    batch_started = time.perf_counter()
    all_vectors, extract = encode_with_loaded_minilm(all_contexts, tokenizer, mini_model, batch_size=64)
    extract["model_load_seconds"] = model_load_seconds
    pair_emb = mini_pair_embeddings(rows, all_vectors)
    # Batch-32 means 32 pairs; include the fixed projection/readout or MLP in the route timer.
    if arm == "B":
        hdc_features, proj_bytes = mini_hdc_features(pair_emb, seed)
        predict_hdc(hdc_features, prototypes)
        model_bytes = prototypes.nbytes + 8 + model_bundle_bytes(model_dir)
    else:
        predict_mlp(model, mini_mlp_features(pair_emb))
        model_bytes = sum(p.numel() * 4 for p in model.parameters()) + model_bundle_bytes(model_dir)
    batch_path_seconds = time.perf_counter() - batch_started
    return {"arm": arm, "profile_seed": seed, "latency_rows": len(subset),
            "latency_repeats": LATENCY_REPEATS, "warmed_batch1_p50_ms": float(np.median(values) * 1000),
            "warmed_batch1_p95_ms": float(np.quantile(values, .95) * 1000),
            "batch1_profile_wall_seconds": latency_wall,
            "batch32_pair_throughput_per_second": len(rows) / batch_path_seconds,
            "batch32_feature_plus_readout_seconds": batch_path_seconds,
            "serialized_model_bytes": int(model_bytes),
            "random_projection_working_bytes": int(proj_bytes) if arm == "B" else 0,
            "miniLM_extraction_profile": extract,
            "process_peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}


def verify_fit_for_score(args, gate):
    fit_path = Path(gate["fit_manifest_path"])
    if not fit_path.exists():
        raise RuntimeError("frozen fit manifest is missing")
    manifest = load_fit(fit_path.parent, gate["fit_manifest_sha256"])
    if gate.get("archive_sha256") != manifest["archive_sha256"]:
        raise RuntimeError("freeze gate archive hash mismatch")
    if gate.get("model_artifacts_sha256") != manifest["artifacts_sha256"]:
        raise RuntimeError("freeze gate artifact hashes mismatch")
    return manifest


def run_score(args):
    require_clean_preregistered_code()
    if not args.score_dir.resolve().is_relative_to(Path("/tmp")):
        raise RuntimeError("score artifacts and row-level material must remain outside the repository")
    lock = verify_resource_lock(args.resource_lock, args.archive)
    gate = read_committed_gate(args.freeze_gate)
    manifest = verify_fit_for_score(args, gate)
    if manifest["archive_sha256"] != lock["archive_sha256"]:
        raise RuntimeError("fit and resource-lock archive hashes differ")
    args.score_dir.mkdir(parents=True, exist_ok=True)
    # TEST MEMBERS ARE OPENED ONLY AFTER THE COMMITTED FIT GATE ABOVE.
    with zipfile.ZipFile(args.archive) as zf:
        test_rows_raw, test_hashes = parse_split(zf, "test")
        train_rows, _ = parse_split(zf, "train")
        dev_rows, _ = parse_split(zf, "dev")
    train, dev, test, filter_counts = filter_splits(train_rows, dev_rows, test_rows_raw)
    if test is None or not test:
        raise RuntimeError("test split empty after preregistered leakage filter")
    y = np.asarray([r.label for r in test], dtype=np.int64)

    loaded = np.load(Path(gate["fit_manifest_path"]).parent / "hdc_prototypes.npz", allow_pickle=False)
    hdc_protos = {seed: loaded[f"A_{seed}"] for seed in SEEDS}
    hdc_protos.update({seed + 1000: loaded[f"B_{seed}"] for seed in SEEDS})
    predictions: dict[int, dict[str, np.ndarray]] = {seed: {} for seed in SEEDS}
    raw_pred_records = []
    for seed in SEEDS:
        ax = local_pair_features(test, seed)
        predictions[seed]["A"] = predict_hdc(ax, hdc_protos[seed])
        f_model = load_mlp(Path(gate["fit_manifest_path"]).parent / f"F_seed{seed}.pt", DIM)
        predictions[seed]["F"] = predict_mlp(f_model, ax)

    # MiniLM inference over the test set is deferred to this post-freeze score phase.
    test_vectors, extraction = encode_minilm(context_records(test), args.model_dir, batch_size=64)
    test_pair = mini_pair_embeddings(test, test_vectors)
    test_mini_features = mini_mlp_features(test_pair)
    for seed in SEEDS:
        bx, _ = mini_hdc_features(test_pair, seed)
        predictions[seed]["B"] = predict_hdc(bx, hdc_protos[seed + 1000])
        d_model = load_mlp(Path(gate["fit_manifest_path"]).parent / f"D_seed{seed}.pt", 768)
        predictions[seed]["D"] = predict_mlp(d_model, test_mini_features)

    arms = ("A", "B", "F", "D")
    per_seed = {str(s): {arm: accuracy(y, predictions[s][arm]) for arm in arms} for s in SEEDS}
    aggregate = {arm: {"mean_seed_accuracy": float(np.mean([per_seed[str(s)][arm] for s in SEEDS])),
                       "std_seed_accuracy": float(np.std([per_seed[str(s)][arm] for s in SEEDS], ddof=1)),
                       "mean_seed_balanced_accuracy": float(np.mean([
                           score_metrics(y, predictions[s])[arm]["balanced_accuracy"] for s in SEEDS]))}
                 for arm in arms}
    intervals = hierarchical_bootstrap(y, predictions, [r.target.casefold() for r in test], arms)
    h1_ci = intervals["delta_B_minus_A_H1"]["ci95_percentile"]
    h1_mean = float(np.mean([per_seed[str(s)]["B"] - per_seed[str(s)]["A"] for s in SEEDS]))
    h3_ci = intervals["delta_A_minus_F_H3"]["ci95_percentile"]
    h1_status = ("PASS_H1_REPRESENTATION_GAIN" if h1_mean >= .03 and h1_ci[0] > 0 else
                 "UNCERTAIN" if h1_ci[0] <= 0 < h1_ci[1] else "FAIL")

    # Timing/memory measurements run in fresh worker processes after labels/models are frozen.
    profiles = {}
    profile_path = args.score_dir / "profile_contexts.json"
    profile_path.write_text(json.dumps([{"line": r.line, "target": r.target, "pos": r.pos,
                                        "i1": r.i1, "i2": r.i2, "c1": r.c1, "c2": r.c2}
                                       for r in test], ensure_ascii=False))
    for arm in arms:
        cmd = [sys.executable, str(Path(__file__).resolve()), "--stage", "arm-profile",
               "--arm", arm, "--resource-lock", str(args.resource_lock),
               "--archive", str(args.archive), "--model-dir", str(args.model_dir),
               "--out-dir", str(Path(gate["fit_manifest_path"]).parent),
               "--score-dir", str(args.score_dir), "--profile-seed", str(SEEDS[0]),
               "--freeze-gate", str(args.freeze_gate), "--profile-rows", str(profile_path)]
        output = subprocess.check_output(cmd, cwd=ROOT, text=True)
        profiles[arm] = json.loads(output)
    ratio = profiles["F"]["warmed_batch1_p50_ms"] / profiles["A"]["warmed_batch1_p50_ms"]
    delta_lower = h3_ci[0]
    efficiency_gates = (ratio >= 2.0
                        and profiles["A"]["serialized_model_bytes"] <= profiles["F"]["serialized_model_bytes"]
                        and profiles["A"]["process_peak_rss_kib"] <= profiles["F"]["process_peak_rss_kib"])
    h3_status = ("PASS_H3_LOCAL_HDC_ADVANTAGE" if delta_lower > -.01 and efficiency_gates else
                 "UNCERTAIN" if delta_lower <= -.01 < h3_ci[1] and efficiency_gates else "FAIL")
    metrics = {
        "status": "SCORED_AFTER_FREEZE",
        "dataset": "official WiC v1.0; CC BY-NC 4.0",
        "archive_sha256": lock["archive_sha256"],
        "test_member_sha256": test_hashes,
        "fit_manifest_sha256": gate["fit_manifest_sha256"],
        "test_rows_after_filter": len(test), "test_filter_counts": filter_counts.get("test"),
        "test_class_counts": dict(Counter("T" if yv else "F" for yv in y)),
        "accuracy": aggregate, "per_seed_accuracy": per_seed,
        "bootstrap": intervals,
        "H1": {"status": h1_status, "mean_B_minus_A": h1_mean,
               "criterion": "mean >= 3 pp and 95% paired hierarchical CI lower > 0"},
        "H3": {"status": h3_status, "accuracy_delta_A_minus_F_ci95": h3_ci,
               "full_route_speed_ratio_F_over_A": ratio,
               "A_profile": profiles["A"], "F_profile": profiles["F"],
               "criterion": "lower CI > -1 pp, full route >=2x, A bytes/RSS <= F"},
        "contextual_profiles": {"B": profiles["B"], "D": profiles["D"],
                                "score_test_minilm_feature_extraction": extraction},
        "interpretation": ["WiC same/different sense only; not NatLog sentence entailment",
                           "B and D run MiniLM attention at inference and are not lightweight serving",
                           "H2 not tested; test set used once after committed model freeze"],
        "test_labels_used_for_training_or_selection": False,
        "raw_predictions_path_outside_git": str(args.score_dir / "raw_predictions.jsonl"),
    }
    with (args.score_dir / "raw_predictions.jsonl").open("w") as f:
        for i, row in enumerate(test):
            row_hash = hashlib.sha256((row.target + "\0" + row.c1 + "\0" + row.c2).encode()).hexdigest()
            f.write(json.dumps({"row_hash": row_hash, "gold": int(y[i]),
                                "predictions": {str(s): {arm: int(predictions[s][arm][i]) for arm in arms}
                                                for s in SEEDS}}) + "\n")
    (args.score_dir / "aggregate_results.json").write_text(json.dumps(metrics, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": metrics["status"], "aggregate_results_path": str(args.score_dir / "aggregate_results.json"),
                      "H1": metrics["H1"], "H3": metrics["H3"], "accuracy": aggregate,
                      "per_seed_accuracy": per_seed, "bootstrap": intervals,
                      "test_rows_after_filter": len(test), "test_class_counts": metrics["test_class_counts"],
                      "test_labels_used_for_training_or_selection": False}, indent=2, sort_keys=True))


def run_arm_profile(args):
    gate = read_committed_gate(args.freeze_gate)
    manifest = verify_fit_for_score(args, gate)
    profile_payload = json.loads(args.profile_rows.read_text())
    test = [Row("test", r["line"], r["target"], r["pos"], r["i1"], r["i2"],
                r["c1"], r["c2"], 0) for r in profile_payload]
    loaded = np.load(args.out_dir / "hdc_prototypes.npz", allow_pickle=False)
    key = f"{args.arm}_{args.profile_seed}"
    proto_key = f"B_{args.profile_seed}" if args.arm == "B" else f"A_{args.profile_seed}"
    proto = loaded[proto_key] if args.arm in {"A", "B", "F"} else None
    result = profile_one_arm(args.arm, test, args.model_dir, args.out_dir, proto,
                             args.profile_seed, None)
    print(json.dumps(result, sort_keys=True))


def run_self_check():
    row = Row("synthetic", 1, "bank", "N", 1, 1,
              "the bank river", "a bank account", 0)
    validate_target(row)
    a = local_context_hv(row.c1, row.i1, SEEDS[0])
    b = local_context_hv(row.c2, row.i2, SEEDS[0])
    assert a.shape == b.shape == (DIM,)
    assert np.array_equal(a, local_context_hv(row.c1, row.i1, SEEDS[0]))
    pair = np.bitwise_xor(a, b)[None, :]
    protos = hdc_prototypes(np.vstack([pair, np.zeros_like(pair)]), np.array([0, 1]))
    assert predict_hdc(pair, protos).shape == (1,)
    text, start, end = target_span(row.c1, row.i1)
    assert text[start:end].casefold() == row.target
    print(json.dumps({"status": "PASS_SELF_CHECK_ONLY_NO_DATA", "dimension": DIM,
                      "target_offset": [start, end]}))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", choices=("fit", "score", "arm-profile"), default="fit")
    parser.add_argument("--arm", choices=("A", "B", "F", "D"))
    parser.add_argument("--profile-seed", type=int, default=SEEDS[0])
    parser.add_argument("--archive", type=Path, default=ARCHIVE_DEFAULT)
    parser.add_argument("--model-dir", type=Path, default=MODEL_DEFAULT)
    parser.add_argument("--resource-lock", type=Path, required=False)
    parser.add_argument("--out-dir", type=Path, default=OUT_DEFAULT / "fit")
    parser.add_argument("--score-dir", type=Path, default=OUT_DEFAULT / "score")
    parser.add_argument("--freeze-gate", type=Path)
    parser.add_argument("--profile-rows", type=Path)
    parser.add_argument("--self-check", action="store_true")
    args = parser.parse_args()
    if args.self_check:
        run_self_check()
    elif args.stage == "fit":
        if args.resource_lock is None:
            parser.error("--resource-lock is required")
        run_fit(args)
    elif args.stage == "score":
        if args.resource_lock is None or args.freeze_gate is None:
            parser.error("--resource-lock and committed --freeze-gate are required")
        run_score(args)
    elif args.stage == "arm-profile":
        if args.freeze_gate is None or args.arm is None or args.profile_rows is None:
            parser.error("committed --freeze-gate, --arm and --profile-rows are required")
        run_arm_profile(args)


if __name__ == "__main__":
    main()
