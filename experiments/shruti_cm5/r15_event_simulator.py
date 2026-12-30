#!/usr/bin/env python3
"""Project-defined discrete operationalization of registered R15 SHRUTI assertions."""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def overlap(a: list[int], b: list[int]) -> bool:
    return max(a[0], b[0]) < min(a[1], b[1])


def simulate(case: dict, params: dict) -> dict:
    cid = case["id"]
    if cid.startswith("SA01"):
        return {"period": params["pi_ticks"], "width": params["omega_ticks"]}
    if cid.startswith("SA02"):
        needed = params["pi_ticks"]
        longest = 0
        for start, end in case["joint_intervals"]:
            longest = max(longest, end - start)
        return {"emit": longest >= needed}
    if cid.startswith("SA03"):
        return {"emit": bool(case["active_input_offsets"])}
    if cid.startswith("SA04"):
        return {"blocked": overlap(case["target_interval"], case["inhibitor_interval"])}
    if cid == "SA05-disabled":
        return {"select": case["target_ensemble"] in case["enabled_ensembles"]}
    if cid.startswith("SA06"):
        return {"survivors": [p for p in case["candidate_phases"] if p == case["selected_phase"]]}
    if cid.startswith("SA07"):
        rows = case["input_bindings"]
        active = []
        if rows and any(row and row[0] is not None for row in rows):
            active.append(1)
            if len(rows[0]) > 1 and any(row[0] is not None and row[1] is not None for row in rows):
                active.append(2)
        return {"selector_indices": active}
    if cid == "SA08-next-ensemble":
        return {"enabled_ensemble": case["completed_ensemble"] + 1}
    if cid in {"SA09-duplicate", "SA11-duplicate-after-allocation"}:
        incoming = tuple(case["incoming"])
        route = next((i for i, item in enumerate(case["allocated"], 1) if tuple(item) == incoming), None)
        return {"route": route}
    if cid == "SA10-priority":
        k = case["k"]
        allocated = []
        overflow = []
        for item in case["incoming"]:
            current = tuple(item)
            existing = next((i for i, prior in enumerate(allocated, 1) if tuple(prior) == current), None)
            if existing is not None:
                continue
            if len(allocated) < k:
                allocated.append(item)
            else:
                overflow.append(item)
        return {
            "allocations": [[i, item] for i, item in enumerate(allocated, 1)],
            "overflow": overflow,
        }
    raise ValueError(f"unregistered case: {cid}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text())
    rows = []
    for case in manifest["cases"]:
        observed = simulate(case, manifest["parameters"])
        rows.append({"case_id": case["id"], "assertion": case["assertion"], "observed": observed})
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in rows))
    print(json.dumps({"manifest_version": manifest["manifest_version"], "cases": len(rows), "output": str(args.output)}))


if __name__ == "__main__":
    main()
