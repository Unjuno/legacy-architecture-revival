#!/usr/bin/env python3
"""R28 binary SDM and exact Hamming lookup mechanics screen.

All data are generated from fixed public seeds. This is not H1/H2/H3 evidence.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import resource
import statistics
import time
from pathlib import Path

for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_name] = "1"

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
N_BITS = 64
V_BITS = 256
M = 8_192
LOADS = (32, 128, 512)
RADII = (18, 22, 26)
FLIPS = (0, 4, 8, 16)
SEED_SETS = {
    "r1": (tuple(range(2026120501, 2026120506)), (31, 37, 41)),
    "r2": (tuple(range(2026120601, 2026120606)), (53, 59, 61)),
}
EPISODE_SEEDS = SEED_SETS["r1"][0]
ADDRESS_SEEDS = SEED_SETS["r1"][1]
COUNTER_LIMIT = 32767


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def make_pairs(seed: int, load: int) -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    keys = rng.integers(0, 2, size=(load, N_BITS), dtype=np.uint8)
    vals = rng.integers(0, 2, size=(load, V_BITS), dtype=np.uint8)
    return keys, vals


def make_addresses(seed: int) -> np.ndarray:
    return np.random.default_rng(seed).integers(0, 2, size=(M, N_BITS), dtype=np.uint8)


def corrupt(key: np.ndarray, nflip: int, seed: int) -> np.ndarray:
    out = key.copy()
    if nflip:
        ix = np.random.default_rng(seed).choice(N_BITS, size=nflip, replace=False)
        out[ix] ^= 1
    return out


def packed_bytes(array: np.ndarray) -> int:
    return int(np.packbits(array, axis=-1, bitorder="little").nbytes)


def _distances(packed_addr: np.ndarray, query: np.ndarray) -> np.ndarray:
    qpacked = np.packbits(query, bitorder="little")
    return np.unpackbits(np.bitwise_xor(packed_addr, qpacked), axis=1, bitorder="little").sum(axis=1)


def write_sdm(addresses: np.ndarray, keys: np.ndarray, vals: np.ndarray, radius: int) -> tuple[np.ndarray, list[int]]:
    # Signed int16 counters, explicit saturation after each write.
    counts = np.zeros((len(addresses), V_BITS), dtype=np.int16)
    active_sizes = []
    packed_addr = np.packbits(addresses, axis=1, bitorder="little")
    for key, value in zip(keys, vals):
        active = np.flatnonzero(_distances(packed_addr, key) <= radius)
        active_sizes.append(int(len(active)))
        if len(active):
            delta = np.where(value, 1, -1).astype(np.int16)
            counts[active] = np.clip(counts[active].astype(np.int32) + delta, -COUNTER_LIMIT, COUNTER_LIMIT).astype(np.int16)
    return counts, active_sizes


def read_sdm(addresses: np.ndarray, counts: np.ndarray, query: np.ndarray, radius: int) -> tuple[np.ndarray | None, int, int]:
    packed_addr = np.packbits(addresses, axis=1, bitorder="little")
    return read_sdm_packed(packed_addr, counts, query, radius)


def read_sdm_packed(packed_addr: np.ndarray, counts: np.ndarray, query: np.ndarray, radius: int) -> tuple[np.ndarray | None, int, int]:
    active = np.flatnonzero(_distances(packed_addr, query) <= radius)
    if not len(active):
        return None, 0, 0
    score = counts[active].astype(np.int32).sum(axis=0)
    ties = int(np.count_nonzero(score == 0))
    # Frozen tie rule: a zero counter predicts bit 0.
    return (score > 0).astype(np.uint8), int(len(active)), ties


def nearest(keys: np.ndarray, vals: np.ndarray, query: np.ndarray) -> tuple[np.ndarray, int]:
    distances = np.count_nonzero(keys != query, axis=1)
    ix = int(np.argmin(distances))
    return vals[ix], int(distances[ix])


def exact_clean(keys: np.ndarray, vals: np.ndarray, query: np.ndarray) -> np.ndarray:
    match = np.flatnonzero(np.all(keys == query, axis=1))
    if len(match) != 1:
        raise ValueError("clean key did not identify exactly one stored value")
    return vals[int(match[0])]


def _cpu_model() -> str:
    try:
        for line in Path("/proc/cpuinfo").read_text().splitlines():
            if line.lower().startswith("model name"):
                return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor() or "unknown"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--seed-set", choices=tuple(SEED_SETS), default="r1")
    parser.add_argument("--episodes", type=int, default=len(EPISODE_SEEDS))
    parser.add_argument("--address-banks", type=int, default=len(ADDRESS_SEEDS))
    parser.add_argument("--repeats", type=int, default=3)
    args = parser.parse_args()
    if args.episodes != len(EPISODE_SEEDS) or args.address_banks != len(ADDRESS_SEEDS):
        parser.error("R28 frozen seed counts cannot be changed")
    if args.out.exists() and any(args.out.iterdir()):
        raise FileExistsError(args.out)
    args.out.mkdir(parents=True, exist_ok=True)
    input_dir = args.out / "inputs"
    input_dir.mkdir()
    pred_path = args.out / "predictions.jsonl"
    timing_path = args.out / "timings.jsonl"
    resource_rows = []
    episode_seeds, address_seeds = SEED_SETS[args.seed_set]
    with pred_path.open("w") as pf, timing_path.open("w") as tf:
        for ep_i, ep_seed in enumerate(episode_seeds):
            for load in LOADS:
                keys, vals = make_pairs(ep_seed + load, load)
                np.savez_compressed(input_dir / f"episode_{ep_seed}_load{load}.npz", keys=keys, values=vals)
                if len({row.tobytes() for row in keys}) != load:
                    raise RuntimeError("stored keys are not unique")
                for addr_seed in address_seeds:
                    addresses = make_addresses(addr_seed + ep_i * 1000)
                    address_file = input_dir / f"addresses_ep{ep_seed}_load{load}_bank{addr_seed}.npz"
                    np.savez_compressed(address_file, addresses=addresses)
                    packed_addr = np.packbits(addresses, axis=1, bitorder="little")
                    for radius in RADII:
                        t0 = time.perf_counter_ns()
                        counts, write_active = write_sdm(addresses, keys, vals, radius)
                        write_ns = time.perf_counter_ns() - t0
                        for qi, key in enumerate(keys):
                            for nflip in FLIPS:
                                q = corrupt(key, nflip, ep_seed + addr_seed * 100000 + load * 10_000 + qi * 10 + nflip)
                                gold = vals[qi]
                                t0 = time.perf_counter_ns()
                                active = np.flatnonzero(_distances(packed_addr, q) <= radius)
                                if len(active):
                                    score = counts[active].astype(np.int32).sum(axis=0)
                                    sdm = (score > 0).astype(np.uint8)
                                    ties = int(np.count_nonzero(score == 0))
                                else:
                                    sdm = None; ties = 0
                                sdm_ns = time.perf_counter_ns() - t0
                                t0 = time.perf_counter_ns()
                                knn, nn_dist = nearest(keys, vals, q)
                                nn_ns = time.perf_counter_ns() - t0
                                clean = exact_clean(keys, vals, key)
                                row = {
                                    "episode_seed": ep_seed, "address_seed": addr_seed,
                                    "load": load, "radius": radius, "query_index": qi,
                                    "flips": nflip,
                                    "query_sha256": hashlib.sha256(q.tobytes()).hexdigest(),
                                    "gold": np.packbits(gold, bitorder="little").tobytes().hex(),
                                    "sdm": None if sdm is None else np.packbits(sdm, bitorder="little").tobytes().hex(),
                                    "nearest": np.packbits(knn, bitorder="little").tobytes().hex(),
                                    "clean_dict": np.packbits(clean, bitorder="little").tobytes().hex(),
                                    "active_locations": int(len(active)), "write_active_locations": write_active[qi],
                                    "tie_bits": ties, "nearest_distance": nn_dist,
                                    "sdm_ns": sdm_ns, "nearest_ns": nn_ns,
                                }
                                pf.write(json.dumps(row, separators=(",", ":")) + "\n")

                        def full_sdm() -> int:
                            c, _ = write_sdm(addresses, keys, vals, radius)
                            checksum = 0
                            for key in keys:
                                pred, active_n, _ = read_sdm_packed(packed_addr, c, key, radius)
                                if pred is not None:
                                    checksum += int(np.sum(pred)) + active_n
                            return checksum
                        def full_nn() -> int:
                            checksum = 0
                            for key in keys:
                                value, distance = nearest(keys, vals, key)
                                checksum += int(np.sum(value)) + distance
                            return checksum
                        full_sdm(); full_nn()
                        for method, fn in (("sdm", full_sdm), ("nearest", full_nn)):
                            samples = []
                            for _ in range(args.repeats):
                                t0 = time.perf_counter_ns(); fn(); samples.append(time.perf_counter_ns() - t0)
                            tf.write(json.dumps({"episode_seed": ep_seed, "address_seed": addr_seed, "load": load, "radius": radius, "method": method, "repetitions": args.repeats, "times_ns": samples, "median_ns": int(statistics.median(samples)), "write_once_ns": write_ns}, separators=(",", ":")) + "\n")
                        resource_rows.append({"episode_seed": ep_seed, "address_seed": addr_seed, "load": load, "radius": radius, "counter_bytes": int(counts.nbytes), "address_bytes_bitpacked": int(packed_addr.nbytes), "key_value_bytes_bitpacked": int(packed_bytes(keys) + packed_bytes(vals)), "mean_write_active": float(np.mean(write_active))})
    manifest = {
        "status": "RAW_SCREEN_COMPLETE_PENDING_INDEPENDENT_AUDIT", "confirmatory": False, "mechanics_only": True,
        "seed_set": args.seed_set,
        "episode_seeds": list(episode_seeds), "address_seeds": list(address_seeds),
        "loads": list(LOADS), "radii": list(RADII), "flips": list(FLIPS),
        "M": M, "key_bits": N_BITS, "value_bits": V_BITS, "counter_limit": COUNTER_LIMIT,
        "num_predictions": sum(len(episode_seeds) * len(FLIPS) * load * len(RADII) * len(address_seeds) for load in LOADS),
        "resource_rows": resource_rows,
        "environment": {"python": platform.python_version(), "numpy": np.__version__, "platform": platform.platform(), "cpu_model": _cpu_model(), "threads": 1},
        "whole_process_peak_rss_kib": int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss),
        "runner_sha256": sha256(Path(__file__)),
    }
    (args.out / "run_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    files = [f"{sha256(p)}  {p.relative_to(args.out)}" for p in sorted(args.out.rglob("*")) if p.is_file() and p.name != "SHA256SUMS"]
    (args.out / "SHA256SUMS").write_text("\n".join(files) + "\n")
    print(json.dumps({k: manifest[k] for k in ("status", "num_predictions", "environment")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
