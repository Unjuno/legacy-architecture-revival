#!/usr/bin/env python3
"""Independent direct state oracle; no event scheduler or engine imports."""
from __future__ import annotations


def final_state(case: dict) -> dict:
    banks = [{"bank": int(row["bank"]), "binding": list(row["binding"])} for row in case["initial_banks"]]
    enabled = list(case["enabled_ensembles"])

    matched_prefix = 0
    for candidate, selected in zip(case["candidate_phases"], case["selected_phases"]):
        if candidate != selected:
            return {"banks": banks, "enabled_ensembles": enabled,
                    "decision": f"rejected_argument_{matched_prefix + 1}"}
        matched_prefix += 1

    binding = list(case["candidate_phases"])
    existing = [row for row in banks if row["binding"] == binding]
    if existing:
        return {"banks": banks, "enabled_ensembles": enabled, "decision": f"duplicate_routed_to_{existing[0]['bank']}"}
    if len(banks) >= case["capacity"]:
        return {"banks": banks, "enabled_ensembles": enabled, "decision": "overflow"}

    bank_number = max((row["bank"] for row in banks), default=0) + 1
    banks.append({"bank": bank_number, "binding": binding})
    next_ensemble = bank_number + 1
    if next_ensemble not in enabled:
        enabled.append(next_ensemble)
    return {"banks": banks, "enabled_ensembles": enabled, "decision": "allocated"}
