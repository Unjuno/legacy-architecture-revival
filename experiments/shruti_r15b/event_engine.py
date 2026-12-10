#!/usr/bin/env python3
"""Project-defined bounded event engine for R15b switch transitions."""
from __future__ import annotations

import argparse
import heapq
import json
from pathlib import Path


def run_case(case: dict) -> dict:
    banks = [{"bank": int(row["bank"]), "binding": list(row["binding"])} for row in case["initial_banks"]]
    enabled = list(case["enabled_ensembles"])
    queue: list[tuple[int, int, str, dict]] = []
    sequence = 0

    def schedule(tick: int, kind: str, payload: dict) -> None:
        nonlocal sequence
        heapq.heappush(queue, (tick, sequence, kind, payload))
        sequence += 1

    schedule(0, "candidate_start", {})
    events = []
    accepted = []
    decision = "pending"

    while queue:
        tick, _, kind, payload = heapq.heappop(queue)
        if kind == "candidate_start":
            events.append({"tick": tick, "event": "candidate_start"})
            schedule(tick, "selector", {"argument": 0})
        elif kind == "selector":
            arg = payload["argument"]
            phase = case["candidate_phases"][arg]
            selected = case["selected_phases"][arg]
            if phase != selected:
                events.append({"tick": tick, "event": "selector_reject", "argument": arg + 1,
                               "phase": phase, "selected_phase": selected})
                decision = f"rejected_argument_{arg + 1}"
                queue.clear()
                continue
            accepted.append(phase)
            events.append({"tick": tick, "event": "selector_accept", "argument": arg + 1, "phase": phase})
            if arg + 1 < len(case["candidate_phases"]):
                schedule(tick + 1, "selector", {"argument": arg + 1})
            else:
                schedule(tick + 1, "latch", {})
        elif kind == "latch":
            binding = list(accepted)
            events.append({"tick": tick, "event": "latch_transfer", "binding": binding})
            schedule(tick, "route", {"binding": binding})
        elif kind == "route":
            binding = payload["binding"]
            prior = next((row for row in banks if row["binding"] == binding), None)
            if prior is not None:
                events.append({"tick": tick, "event": "duplicate_route", "bank": prior["bank"], "binding": binding})
                decision = f"duplicate_routed_to_{prior['bank']}"
            elif len(banks) >= case["capacity"]:
                events.append({"tick": tick, "event": "overflow", "binding": binding})
                decision = "overflow"
            else:
                bank = len(banks) + 1
                banks.append({"bank": bank, "binding": binding})
                events.append({"tick": tick, "event": "bank_allocate", "bank": bank, "binding": binding})
                decision = "allocated"
                schedule(tick + 1, "enable", {"ensemble": bank + 1})
        elif kind == "enable":
            ensemble = payload["ensemble"]
            enabled.append(ensemble)
            events.append({"tick": tick, "event": "enable_ensemble", "ensemble": ensemble})
        else:
            raise ValueError(f"unknown scheduled event: {kind}")

    return {"events": events, "final": {"banks": banks, "enabled_ensembles": enabled, "decision": decision}}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w") as handle:
        for case in manifest["cases"]:
            handle.write(json.dumps({"case_id": case["id"], **run_case(case)}, sort_keys=True) + "\n")
    print(json.dumps({"manifest_version": manifest["version"], "cases": len(manifest["cases"]), "output": str(args.output)}))


if __name__ == "__main__":
    main()
