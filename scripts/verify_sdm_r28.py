#!/usr/bin/env python3
"""Independent audit for R28 synthetic SDM predictions and mechanics."""
from __future__ import annotations

import argparse
import hashlib
import json
import random
from collections import defaultdict
from pathlib import Path

import numpy as np

# Independently restated configuration and generators; do not import the runner.
N_BITS, V_BITS, M, COUNTER_LIMIT = 64, 256, 8192, 32767
LOADS, RADII, FLIPS = (32, 128, 512), (18, 22, 26), (0, 4, 8, 16)
SEED_SETS = {
    "r1": (tuple(range(2026120501, 2026120506)), (31, 37, 41)),
    "r2": (tuple(range(2026120601, 2026120606)), (53, 59, 61)),
}


def regen_pairs(seed: int, load: int):
    rng = np.random.default_rng(seed)
    return (rng.integers(0, 2, size=(load, N_BITS), dtype=np.uint8),
            rng.integers(0, 2, size=(load, V_BITS), dtype=np.uint8))


def regen_addresses(seed: int):
    return np.random.default_rng(seed).integers(0, 2, size=(M, N_BITS), dtype=np.uint8)


def regen_corrupt(key: np.ndarray, nflip: int, seed: int):
    query = key.copy()
    if nflip:
        query[np.random.default_rng(seed).choice(N_BITS, size=nflip, replace=False)] ^= 1
    return query


def oracle_nearest(keys: np.ndarray, vals: np.ndarray, query: np.ndarray):
    distances = np.count_nonzero(keys != query, axis=1)
    index = int(np.argmin(distances))
    return vals[index], int(distances[index])


def oracle_clean(keys: np.ndarray, vals: np.ndarray, query: np.ndarray):
    matches = np.flatnonzero(np.all(keys == query, axis=1))
    if len(matches) != 1:
        raise AssertionError("clean key was not unique")
    return vals[int(matches[0])]


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def bits(hex_value: str | None) -> np.ndarray | None:
    if hex_value is None:
        return None
    return np.unpackbits(np.frombuffer(bytes.fromhex(hex_value), dtype=np.uint8), bitorder="little")[:V_BITS]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", type=Path, required=True)
    args = ap.parse_args()
    run = args.run
    manifest = json.loads((run / "run_manifest.json").read_text())
    if manifest["seed_set"] not in SEED_SETS:
        raise ValueError("unknown frozen seed set")
    episode_seeds, address_seeds = SEED_SETS[manifest["seed_set"]]
    assert manifest["status"] == "RAW_SCREEN_COMPLETE_PENDING_INDEPENDENT_AUDIT"
    assert manifest["M"] == M and manifest["key_bits"] == N_BITS and manifest["value_bits"] == V_BITS
    assert manifest["counter_limit"] == COUNTER_LIMIT
    assert manifest["episode_seeds"] == list(episode_seeds)
    assert manifest["address_seeds"] == list(address_seeds)
    # Verify immutable archive hashes before replay.
    hash_rows = (run / "SHA256SUMS").read_text().splitlines()
    for line in hash_rows:
        expected, rel = line.split("  ", 1)
        assert digest(run / rel) == expected, rel
    for ep_i, ep_seed in enumerate(episode_seeds):
        for load in LOADS:
            with np.load(run / "inputs" / f"episode_{ep_seed}_load{load}.npz") as saved:
                expected_keys, expected_values = regen_pairs(ep_seed + load, load)
                assert np.array_equal(saved["keys"], expected_keys)
                assert np.array_equal(saved["values"], expected_values)
            for addr_seed in address_seeds:
                with np.load(run / "inputs" / f"addresses_ep{ep_seed}_load{load}_bank{addr_seed}.npz") as saved:
                    assert np.array_equal(saved["addresses"], regen_addresses(addr_seed + ep_i * 1000))
    seen = set()
    episode_cache = {}
    address_cache = {}
    counter_cache = {}
    grouped = defaultdict(lambda: {"n": 0, "sdm_ok": 0, "nn_ok": 0, "empty": 0, "query_bits": 0, "tie_bits": 0, "active": []})
    clusters = defaultdict(lambda: {"n": 0, "sdm_ok": 0, "nn_ok": 0})
    total = 0
    with (run / "predictions.jsonl").open() as f:
        for line in f:
            row = json.loads(line)
            ident = (row["episode_seed"], row["address_seed"], row["load"], row["radius"], row["query_index"], row["flips"])
            assert ident not in seen, ident
            seen.add(ident)
            ep_seed, addr_seed, load, radius, qi, nflip = ident
            ekey = (ep_seed, load)
            if ekey not in episode_cache:
                episode_cache[ekey] = regen_pairs(ep_seed + load, load)
            keys, vals = episode_cache[ekey]
            assert len({x.tobytes() for x in keys}) == load
            q = regen_corrupt(keys[qi], nflip, ep_seed + addr_seed * 100000 + load * 10_000 + qi * 10 + nflip)
            assert hashlib.sha256(q.tobytes()).hexdigest() == row["query_sha256"]
            gold = vals[qi]
            assert np.array_equal(bits(row["gold"]), gold)
            assert np.array_equal(bits(row["clean_dict"]), oracle_clean(keys, vals, keys[qi]))
            pred_nn, dist = oracle_nearest(keys, vals, q)
            assert np.array_equal(bits(row["nearest"]), pred_nn)
            assert row["nearest_distance"] == dist

            akey = (ep_seed, addr_seed)
            if akey not in address_cache:
                address_cache[akey] = regen_addresses(addr_seed + (episode_seeds.index(ep_seed)) * 1000)
            addresses = address_cache[akey]
            packed = np.packbits(addresses, axis=1, bitorder="little")
            distances = np.unpackbits(np.bitwise_xor(packed, np.packbits(q, bitorder="little")), axis=1, bitorder="little").sum(axis=1)
            active = np.flatnonzero(distances <= radius)
            assert row["active_locations"] == len(active)
            key_dist = np.unpackbits(np.bitwise_xor(packed, np.packbits(keys[qi], bitorder="little")), axis=1, bitorder="little").sum(axis=1)
            assert row["write_active_locations"] == int(np.count_nonzero(key_dist <= radius))
            # Rebuild counters independently once per episode/bank/load/radius.
            ckey = (ep_seed, addr_seed, load, radius)
            if ckey not in counter_cache:
                counts = np.zeros((M, V_BITS), dtype=np.int16)
                for key, value in zip(keys, vals):
                    d = np.unpackbits(np.bitwise_xor(packed, np.packbits(key, bitorder="little")), axis=1, bitorder="little").sum(axis=1)
                    ix = np.flatnonzero(d <= radius)
                    if len(ix):
                        counts[ix] = np.clip(counts[ix].astype(np.int32) + np.where(value, 1, -1), -COUNTER_LIMIT, COUNTER_LIMIT).astype(np.int16)
                counter_cache[ckey] = counts
            counts = counter_cache[ckey]
            if not len(active):
                assert row["sdm"] is None and row["tie_bits"] == 0
                pred = None
            else:
                score = counts[active].astype(np.int32).sum(axis=0)
                pred = (score > 0).astype(np.uint8)
                assert row["tie_bits"] == int(np.count_nonzero(score == 0))
                assert np.array_equal(bits(row["sdm"]), pred)
            key = (load, radius, nflip)
            g = grouped[key]
            s_ok = int(pred is not None and np.array_equal(pred, gold))
            n_ok = int(np.array_equal(pred_nn, gold))
            g["n"] += 1; g["sdm_ok"] += s_ok; g["nn_ok"] += n_ok; g["empty"] += int(pred is None); g["tie_bits"] += row["tie_bits"]; g["active"].append(row["active_locations"])
            cl = clusters[(load, radius, nflip, ep_seed, addr_seed)]
            cl["n"] += 1; cl["sdm_ok"] += s_ok; cl["nn_ok"] += n_ok
            total += 1
    expected = len(episode_seeds) * len(address_seeds) * sum(LOADS) * len(RADII) * len(FLIPS)
    assert total == expected == manifest["num_predictions"]
    assert len(seen) == total
    summary = []
    rng = random.Random(20261206)
    for (load, radius, flips), g in sorted(grouped.items()):
        ep_ids = sorted(episode_seeds)
        bank_ids = sorted(address_seeds)
        boot_sdm = []
        boot_nearest = []
        boot_delta = []
        for _ in range(10000):
            es = [ep_ids[rng.randrange(len(ep_ids))] for _ in ep_ids]
            bs = [bank_ids[rng.randrange(len(bank_ids))] for _ in bank_ids]
            cs = [clusters[(load, radius, flips, e, b)] for e in es for b in bs]
            boot_sdm.append(float(np.mean([c["sdm_ok"] / c["n"] for c in cs])))
            boot_nearest.append(float(np.mean([c["nn_ok"] / c["n"] for c in cs])))
            boot_delta.append(float(np.mean([(c["sdm_ok"] - c["nn_ok"]) / c["n"] for c in cs])))
        def ci(vals):
            return [float(np.quantile(vals, .025)), float(np.quantile(vals, .975))]
        summary.append({"load": load, "radius": radius, "flips": flips, "n": g["n"], "sdm_exact_accuracy": g["sdm_ok"] / g["n"], "nearest_exact_accuracy": g["nn_ok"] / g["n"], "paired_sdm_minus_nearest": (g["sdm_ok"] - g["nn_ok"]) / g["n"], "seed_cluster_bootstrap_95": {"sdm": ci(boot_sdm), "nearest": ci(boot_nearest), "paired_difference": ci(boot_delta), "resamples": 10000, "seed": 20261206, "cluster_unit": "crossed episode-seed × address-bank resampling; query rows nested"}, "empty_reads": g["empty"], "mean_active_locations": float(np.mean(g["active"])), "mean_tie_bits": g["tie_bits"] / g["n"]})
    # Pilot-informed replication gate at radius 22, using crossed episode/bank resampling.
    r22 = {(r["load"], r["flips"]): r for r in summary if r["radius"] == 22}
    thresholds = {0: ("lower", .95), 4: ("upper", .70), 8: ("upper", .10), 16: ("upper", .01)}
    primary_gate = {}
    for flips, (side, threshold) in thresholds.items():
        row = r22[(128, flips)]
        ci = row["seed_cluster_bootstrap_95"]["sdm"]
        observed = row["sdm_exact_accuracy"]
        primary_gate[str(flips)] = {"observed": observed, "ci95": ci, "threshold_side": side, "threshold": threshold,
                                    "pass": (ci[0] >= threshold if side == "lower" else ci[1] <= threshold),
                                    "fail": (ci[1] < threshold if side == "lower" else ci[0] > threshold)}
    nearest_gate = all(r22[(128, f)]["seed_cluster_bootstrap_95"]["nearest"][0] >= .95 for f in FLIPS)
    ep_ids = sorted(episode_seeds); bank_ids = sorted(address_seeds); rng2 = random.Random(20261206)
    deltas = []
    for _ in range(10000):
        es = [ep_ids[rng2.randrange(len(ep_ids))] for _ in ep_ids]
        bs = [bank_ids[rng2.randrange(len(bank_ids))] for _ in bank_ids]
        diffs = []
        for e in es:
            for b in bs:
                a = clusters[(128, 22, 0, e, b)]; c = clusters[(512, 22, 0, e, b)]
                diffs.append(a["sdm_ok"] / a["n"] - c["sdm_ok"] / c["n"])
        deltas.append(float(np.mean(diffs)))
    delta_ci = [float(np.quantile(deltas, .025)), float(np.quantile(deltas, .975))]
    gate_components = [v["pass"] for v in primary_gate.values()] + [nearest_gate, delta_ci[0] >= .20]
    clear_fail = any(v["fail"] for v in primary_gate.values()) or any(r22[(128, f)]["seed_cluster_bootstrap_95"]["nearest"][1] < .95 for f in FLIPS) or delta_ci[1] < .20
    replication_decision = "PASS_PILOT_PATTERN_REPLICATION" if all(gate_components) else ("FAIL_PILOT_PATTERN_REPLICATION" if clear_fail else "UNCERTAIN_PILOT_PATTERN_REPLICATION")
    out = {"status": "PASS_INDEPENDENT_MECHANICS_AUDIT", "predictions_replayed": total, "unique_prediction_ids": len(seen), "condition_summaries": summary,
           "pilot_pattern_replication": {"decision": replication_decision, "primary_load128_radius22": primary_gate, "nearest_lower_ci_all_noise_levels_at_least_0.95": nearest_gate,
                                         "clean_load128_minus_load512": {"mean": float(np.mean([clusters[(128,22,0,e,b)]["sdm_ok"]/clusters[(128,22,0,e,b)]["n"] - clusters[(512,22,0,e,b)]["sdm_ok"]/clusters[(512,22,0,e,b)]["n"] for e in ep_ids for b in bank_ids])), "ci95": delta_ci, "threshold": .20}},
           "timing_rows": sum(1 for _ in (run / "timings.jsonl").open()), "runner_sha256": manifest["runner_sha256"], "verifier_sha256": digest(Path(__file__)), "claims": "synthetic mechanics only; not H1/H2/H3 or historical causation"}
    (run / "independent_audit.json").write_text(json.dumps(out, indent=2) + "\n")
    # Add a separate audit checksum after verifying original manifest hashes.
    (run / "independent_audit.sha256").write_text(digest(run / "independent_audit.json") + "  independent_audit.json\n")
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
